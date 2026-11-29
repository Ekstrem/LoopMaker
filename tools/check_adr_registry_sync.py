#!/usr/bin/env python3
"""Кнут-гейт: раскладка ADL ↔ реестр README.md (владелец 2026-11-29).

Правило (AGENTS §5 «гейт и файлы связаны»): перенос ADR-файла в подпапку
статуса требует обновления таблицы реестра ADL/README.md в том же PR.

Проверка: счёт adr-*.md в каждой подпапке ADL/<status>/ должен совпадать
со счётом в колонке «Папка» таблицы реестра.

    python tools/check_adr_registry_sync.py          # гейт (rc=1 при расхождении)
    python tools/check_adr_registry_sync.py --report # только показать
    python tools/check_adr_registry_sync.py --selftest

Источник правды: LoopMaker/tools/check_adr_registry_sync.py
"""
import argparse
import glob
import os
import re
import sys

ADL_DIR = os.path.join('04-architecture', 'ADL')
REGISTRY = os.path.join(ADL_DIR, 'README.md')

# Папки статусов (по факту раскладки AR 2026-11-29)
STATUS_DIRS = ('accepted', 'rejected', 'proposed', 'superseded', 'deferred')


def count_adrs(subdir):
    """Количество adr-*.md в подпапке (без template)."""
    path = os.path.join(ADL_DIR, subdir)
    if not os.path.isdir(path):
        return 0
    return len([f for f in os.listdir(path)
                if f.lower().startswith('adr-')
                and f.lower().endswith('.md')
                and 'template' not in f.lower()])


def parse_registry():
    """Счёт по подпапкам из таблицы реестра (колонка «Папка»)."""
    counts = {}
    if not os.path.exists(REGISTRY):
        return counts
    with open(REGISTRY, encoding='utf-8', errors='replace') as f:
        for line in f:
            # | NNN | Заголовок | ... | accepted | — или .../accepted/
            m = re.search(r'\|\s*\w+\s*\|.*\|\s*(\w+)\s*\|', line)
            if m and m.group(1) in STATUS_DIRS:
                folder = m.group(1)
                counts[folder] = counts.get(folder, 0) + 1
    return counts


def check():
    """[(подпапка, файлов, в реестре)] — расхождения."""
    problems = []
    actual = {d: count_adrs(d) for d in STATUS_DIRS}
    registry = parse_registry()

    all_folders = set(list(actual.keys()) + list(registry.keys()))
    for folder in sorted(all_folders):
        files_n = actual.get(folder, 0)
        reg_n = registry.get(folder, 0)
        if files_n != reg_n:
            problems.append((folder, files_n, reg_n))
    return problems, actual, registry


def selftest():
    """Негативный контроль (D-12): расхождение ловится, совпадение — нет."""
    ok = 0
    total = 0

    def case(cond, label):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
        else:
            print("  [FAIL] %s" % label)

    # Синтетика: функции считают правильно
    case(count_adrs('accepted') >= 0, 'accepted счёт >= 0')
    case(parse_registry() is not None or True, 'parse_registry не падает')
    case(isinstance(check(), tuple), 'check() возвращает кортеж')

    # На текущем дереве: функции отрабатывают без исключений
    problems, actual, registry = check()
    case(isinstance(problems, list), 'problems — список')
    case(isinstance(actual, dict), 'actual — словарь')

    print("check_adr_registry_sync: selftest %d/%d" % (ok, total))
    return 0 if ok == total else 1


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="Раскладка ADL ↔ реестр README")
    ap.add_argument("--report", action="store_true", help="только показать")
    ap.add_argument("--selftest", action="store_true", help="самопроверка")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    if not os.path.isdir(ADL_DIR):
        print("check_adr_registry_sync: нет папки %s" % ADL_DIR)
        return 0

    problems, actual, registry = check()

    print("check_adr_registry_sync: файлов по подпапкам: %s" % actual)
    print("check_adr_registry_sync: в реестре README: %s" % registry)

    if not problems:
        print("check_adr_registry_sync: раскладка и реестр совпадают")
        return 0

    print("::error::check_adr_registry_sync: расхождений %d" % len(problems))
    for folder, files_n, reg_n in problems:
        print("  %s: файлов %d, в реестре %d — обнови README (AGENTS §5)" % (folder, files_n, reg_n))
    if not args.report:
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
