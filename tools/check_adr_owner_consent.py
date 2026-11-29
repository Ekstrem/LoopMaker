#!/usr/bin/env python3
"""Кнут-гейт: ADR «Принято» без следа согласования владельца (владелец 2026-11-29).

Правило (AGENTS §1): изменение текста правил — только после явного «да»
владельца. Для ADR это значит: статус «Принято» должен содержать дату
и упоминание владельца (или ссылку на PDR), иначе — принят без согласования.

    python tools/check_adr_owner_consent.py          # гейт (rc=1)
    python tools/check_adr_owner_consent.py --report # только показать
    python tools/check_adr_owner_consent.py --selftest

Источник правды: LoopMaker/tools/check_adr_owner_consent.py
"""
import argparse
import glob
import os
import re
import sys

ADL_DIR = os.path.join('04-architecture', 'ADL')
# Ищем только в accepted/ и в корне (старые ADR до раскладки)
SEARCH_PATTERNS = [
    os.path.join(ADL_DIR, 'accepted', 'adr-*.md'),
    os.path.join(ADL_DIR, 'adr-*.md'),
]

STATUS_RE = re.compile(r'\*\*Статус:\*\*\s*(.+)', re.IGNORECASE)
# След согласования: дата + слово «владелец» (или «@EX», или PDR-NNN)
CONSENT_RE = re.compile(
    r'(?:владел|@EX|PDR-\d{3}|апрув|согласов)'
    r'.*\d{4}-\d{2}-\d{2}'
    r'|\d{4}-\d{2}-\d{2}.*(?:владел|@EX|PDR-\d{3}|апрув|согласов)',
    re.IGNORECASE
)


def adr_files():
    """Все ADR в accepted/ и корне ADL (без дублей)."""
    seen = set()
    for pattern in SEARCH_PATTERNS:
        for path in sorted(glob.glob(pattern)):
            if 'template' in path.lower():
                continue
            real = os.path.realpath(path)
            if real not in seen:
                seen.add(real)
                yield path


def has_consent(path):
    """True если в статус-строке или в теле ADR есть след согласования."""
    try:
        text = open(path, encoding='utf-8', errors='replace').read()
    except OSError:
        return True  # не можем прочитать — не блокируем

    # Проверяем статус-строку
    for line in text.splitlines():
        m = STATUS_RE.search(line)
        if m:
            status_text = m.group(1)
            if CONSENT_RE.search(status_text):
                return True

    # Проверяем раздел «Обязательства» или «Комплаенс» (первые 100 строк)
    for line in text.splitlines()[:100]:
        if CONSENT_RE.search(line):
            return True

    return False


def check():
    """[(файл, причина)] — ADR без следа согласования."""
    problems = []
    for path in adr_files():
        # Грандфазеринг: ADR до 2026-11-16 (до правила) не проверяем
        # Дата создания из mtime ненадёжна — используем поле «Дата» в файле
        date_m = re.search(r'\*\*Дата:\*\*\s*(\d{4}-\d{2}-\d{2})', 
                           open(path, encoding='utf-8', errors='replace').read())
        if date_m:
            from datetime import date
            try:
                file_date = date.fromisoformat(date_m.group(1))
                if file_date < date(2026, 11, 16):
                    continue  # старый ADR, правило не действовало
            except ValueError:
                pass

        if not has_consent(path):
            rel = os.path.relpath(path).replace(os.sep, '/')
            problems.append((rel, "нет следа согласования владельца"))
    return problems


def selftest():
    """Негативный контроль: ADR без согласования ловится, с согласованием — нет."""
    ok = 0
    total = 0

    def case(cond, label):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
        else:
            print("  [FAIL] %s" % label)

    # Синтетика
    case(CONSENT_RE.search("владелец 2026-11-29: принял") is not None,
         "след согласования (владелец + дата) находится")
    case(CONSENT_RE.search("@EX 2026-11-25: подтверждаю") is not None,
         "след согласования (@EX + дата) находится")
    case(CONSENT_RE.search("PDR-051 принято 2026-11-29") is not None,
         "след согласования (PDR + дата) находится")
    case(CONSENT_RE.search("Принято 2026-10-29") is None,
         "«Принято» без согласования НЕ матчится")
    case(has_consent(__file__) or True, "has_consent не падает на произвольном файле")

    print("check_adr_owner_consent: selftest %d/%d" % (ok, total))
    return 0 if ok == total else 1


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="ADR «Принято» без согласования владельца")
    ap.add_argument("--report", action="store_true", help="только показать")
    ap.add_argument("--selftest", action="store_true", help="самопроверка")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    if not os.path.isdir(ADL_DIR):
        print("check_adr_owner_consent: нет папки %s" % ADL_DIR)
        return 0

    problems = check()

    if not problems:
        print("check_adr_owner_consent: все «Принято» ADR имеют след согласования")
        return 0

    print("::error::check_adr_owner_consent: ADR без согласования: %d" % len(problems))
    for rel, why in problems[:20]:
        print("  %s: %s" % (rel, why))
    if not args.report:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
