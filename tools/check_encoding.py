#!/usr/bin/env python3
"""Гейт: mojibake (cp1251→UTF-8 double-encoding) в исходниках.

Ловит паттерн «кириллица закодирована в cp1251, прочитана как UTF-8»:
«РєР»Р°СЃСЃ» вместо «класс», «в†'» вместо «→».

    python tools/check_encoding.py            # гейт (rc=1 при mojibake)
    python tools/check_encoding.py --report   # только показать
    python tools/check_encoding.py --selftest

Источник правды: LoopMaker/tools/check_encoding.py (копия в XDiary/tools/).
"""
import argparse
import os
import re
import sys

# cp1251→UTF-8 double-encoding: Р/С + Latin-1 continuation bytes
# «Рє» (к), «Р°» (а), «Р»» (л), «СЃ» (с) и т.д.
# Только ЗАГЛАВНЫЕ Р/С/Рћ/Рќ/Рў + Latin-1 — строчная кириллица + пунктуация (напр. «н«») даёт ложные срабатывания
MOJIBAKE_RE = re.compile(
    r'[\u0420\u0421\u041E\u041D\u0422\u041A\u041C\u0418\u041F\u041B\u0413\u0414\u0417\u0412\u0411\u0413\u0416][\u0080-\u00FF]'
)

# Специфичные для cp1251→UTF-8 маркеры
MARKERS = (
    '\u0410\u00bb',  # Р» (эл)
    '\u0441\u0081',  # сЃ (с + continuing)
    '\u00e2\u20ac\u02c6',  # в†' (→)
    '\u00d0\u00b5',  # Рµ (е)
)

# Расширения для сканирования
SCAN_EXTS = {'.cs', '.csproj', '.props', '.targets', '.md', '.py', '.js', '.ts', '.yml', '.yaml'}

SKIP_DIRS = {'bin', 'obj', 'node_modules', '.git', 'graphify-out', '.tmp'}


def has_mojibake(text):
    """True если текст содержит cp1251→UTF-8 double-encoding артефакты."""
    # Быстрый путь: чистый ASCII не может иметь mojibake
    if text.isascii():
        return False
    # Медленный путь: regex
    if MOJIBAKE_RE.search(text):
        return True
    for marker in MARKERS:
        if marker in text:
            return True
    return False


def scan_files(root):
    """[(путь, строка_N)] — файлы с mojibake."""
    problems = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in SKIP_DIRS]
        for name in filenames:
            ext = os.path.splitext(name)[1].lower()
            if ext not in SCAN_EXTS:
                continue
            path = os.path.join(dirpath, name)
            try:
                content = open(path, encoding='utf-8', errors='replace').read()
            except OSError:
                continue
            if has_mojibake(content):
                # Находим первую строку с mojibake
                for i, line in enumerate(content.splitlines(), 1):
                    if has_mojibake(line):
                        rel = os.path.relpath(path, root).replace(os.sep, '/')
                        problems.append((rel, i))
                        break
    return problems


def selftest():
    """Негативный контроль: mojibake ловится, чистый UTF-8 — нет."""
    ok = 0
    total = 0

    def case(cond, label):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
        else:
            print("  [FAIL] %s" % label)

    # Mojibake паттерны (unicode escapes для надёжности парсера)
    _mojibake_class = '\u0420\u0453\u0420\u00bb\u0420\u00b0\u0421\u0081\u0421\u0081'  # РєР»Р°СЃСЃ
    _mojibake_arrow = '\u00e2\u20ac\u02c6'  # в†' (→)
    _mojibake_prior = '\u0420\u045f\u0420\u00b9\u0430\u00b5\u0420\u00be\u0420\u00b9\u0442\u00b5\u0442'  # РџСЂРёРѕСЂРёС‚РµС‚
    case(has_mojibake(_mojibake_class), 'mojibake klass ловится')
    case(has_mojibake(_mojibake_arrow), 'mojibake arrow ловится')
    case(has_mojibake(_mojibake_prior), 'mojibake prioritet ловится')

    # Чистый UTF-8 (не должен ловиться)
    _clean_cyrillic = '\u043d\u0435 \u0434\u043e\u043b\u0436\u0435\u043d \u00ab\u043c\u043e\u043b\u0447\u0430\u0442\u044c\u00bb'  # не должен «молчать»
    case(not has_mojibake(_clean_cyrillic), 'чистая кириллица с пунктуацией не матчится')
    case(not has_mojibake('\u043a\u043b\u0430\u0441\u0441 BE-137'), 'чистый класс не матчится')
    case(not has_mojibake('\u2192 @DO: \u0442\u0435\u043a\u0441\u0442'), 'чистый → не матчится')
    case(not has_mojibake('hello world'), 'ASCII не матчится')
    case(not has_mojibake(''), 'пустая строка не матчится')

    # Ложные срабатывания
    case(not has_mojibake('значение = 0xFF'), 'hex-значение не матчится')
    case(not has_mojibake('© 2026 Company'), 'copyright не матчится')

    print("check_encoding: selftest %d/%d" % (ok, total))
    return 0 if ok == total else 1


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="Mojibake (cp1251→UTF-8) в исходниках")
    ap.add_argument("--root", default=None, help="корень для сканирования")
    ap.add_argument("--report", action="store_true", help="только показать")
    ap.add_argument("--selftest", action="store_true", help="самопроверка")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    root = args.root or os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    problems = scan_files(root)

    if not problems:
        print("check_encoding: mojibake не найдено")
        return 0

    print("::error::check_encoding: файлов с mojibake: %d" % len(problems))
    for path, line in problems[:20]:
        print("  %s:%d — cp1251→UTF-8 double-encoding (AGENTS §4)" % (path, line))
    if len(problems) > 20:
        print("  ... ещё %d" % (len(problems) - 20))
    if not args.report:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
