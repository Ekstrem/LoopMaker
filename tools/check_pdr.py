#!/usr/bin/env python3
"""Линтер PDR: решение о процессе — файл по шаблону v2 + актуальный индекс.

Обязательный минимум (шаблон `templates/pdr.md`): варианты (>=2), владелец, согласования,
критерий/метрика; **v2 добавляет** протокол по ролям, обязательства с ответственным и комплаенс.

Правило переходного периода: файлы **старше --since** проверяются по старому минимуму,
файлы от --since — по новому (иначе 20 старых PDR сразу станут «правильно красными» —
тот же класс, что ADR-гейт и фолбэк по дате в docs-budget #49).

КОПИЯ в проекте: источник правды — LoopMaker/tools/check_pdr.py.
"""
import argparse
import datetime
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

REQUIRED = ["Владелец", "Согласования"]  # Статус проверяется отдельно вместе с путём.
OPTIONS_HEAD = "## Варианты"
CRITERIA = ("## Критерий", "## Критерий приёмки", "## Метрика")
STATUS_DIRS = ("черновик", "предложено", "обсуждается", "принято", "отклонено", "заменено")
# Ранние записи: «- **Статус:** Предложено (владельцу)» вместо строки таблицы.
STATUS_RE = re.compile(
    r"^[ \t]*(?:\|[ \t]*\*\*Статус\*\*[ \t]*\||(?:-[ \t]+)?\*\*Статус:\*\*)[ \t]*([^|\r\n]*)",
    re.MULTILINE | re.IGNORECASE,
)
APPENDICES = {
    "PDR-034-issues.md", "PDR-047-CHECKLIST.md", "PDR-047-FALLBACK.md", "PDR-047-MIGRATION-PLAN.md",
}
LINK_RE = re.compile(r"\]\(\s*<?([^\s<>()]+)>?\s*\)")
# v2: что добавлено к обязательному минимуму
V2_SECTIONS = (
    ("## Решение", "раздел «Решение» (или «Рекомендация»)"),
    ("Протокол", "протокол по ролям (принял/возразил/воздержался)"),
    ("## Обязательства", "раздел «Обязательства» (что / ответственный / как проверяется)"),
    ("## Комплаенс", "раздел «Комплаенс» (источник правды, пересмотр, кто проверяет)"),
)
DATE_RE = re.compile(r"\*\*Дата\*\*\s*\|\s*(\d{4}-\d{2}-\d{2})")


def file_date(body):
    m = DATE_RE.search(body)
    if not m:
        return None
    try:
        return datetime.date.fromisoformat(m.group(1))
    except ValueError:
        return None


def index_targets(index):
    for link in LINK_RE.findall(index):
        url = urlsplit(link)
        if url.scheme or url.netloc:
            continue  # В индексе есть и ссылки на журнал другого проекта.
        target = unquote(url.path).removeprefix("./")
        if re.search(r"(?:^|/)PDR-[^/]+\.(?:md|svg)$", target):
            yield target


def check_layout(directory, records, attachments):
    problems = []
    if not records:
        problems.append("в docs/pdl нет записей PDR")
    index = directory / "README.md"
    if not index.is_file():
        problems.append("нет индекса docs/pdl/README.md")
    else:
        linked = set(index_targets(index.read_text(encoding="utf-8-sig")))
        actual = set(records) | attachments
        for rel in sorted(actual - linked):
            problems.append("%s: нет ссылки в индексе docs/pdl/README.md" % rel)
        for rel in sorted(linked - actual):
            problems.append("индекс ссылается на отсутствующий %s" % rel)

    parents = set()
    for rel, body in records.items():
        path = Path(rel)
        folder = path.parent.as_posix()
        parents.add((folder, path.stem.split("-", 2)[1]))
        if folder not in STATUS_DIRS:
            problems.append("%s: вне папок статусов docs/pdl" % rel)
        match = STATUS_RE.search(body)
        value = match[1].strip() if match else ""
        if not value:
            problems.append("%s: нет поля «Статус» или оно пусто" % rel)
            continue
        stated = value.split()[0].casefold()
        if stated not in STATUS_DIRS:
            problems.append("%s: неизвестный статус «%s»" % (rel, value))
        elif folder in STATUS_DIRS and stated != folder:
            problems.append("%s: статус «%s» не совпадает с папкой «%s»" % (rel, stated, folder))
    for rel in sorted(attachments):
        path = Path(rel)
        if (path.parent.as_posix(), path.stem.split("-", 2)[1]) not in parents:
            problems.append("%s: рядом нет основной записи PDR с этим номером" % rel)
    return problems


def check_format(name, body, since):
    problems = []
    for field in REQUIRED:
        if "| **%s** |" % field not in body:
            problems.append("%s: нет поля «%s»" % (name, field))
    if OPTIONS_HEAD not in body:
        problems.append("%s: нет раздела «Варианты»" % name)
    if not any(c in body for c in CRITERIA):
        problems.append("%s: нет раздела «Критерий»/«Метрика»" % name)
    d = file_date(body)
    is_new = d is not None and d >= since
    if is_new:
        for marker, human in V2_SECTIONS:
            markers = (marker,) if isinstance(marker, str) else marker
            if not any(m in body for m in markers):
                problems.append("%s: v2 — нет %s" % (name, human))
    return problems, is_new


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Формат PDR (v2) и актуальность индекса")
    ap.add_argument("--root", default=None)
    ap.add_argument("--since", default="2026-11-09",
                    help="с этой даты действует шаблон v2 (старые — старый минимум)")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    root = Path(args.root) if args.root else Path(__file__).resolve().parents[1]
    directory = root / "docs" / "pdl"
    if not directory.is_dir():
        print("check_pdr: нет папки docs/pdl")
        return 1
    since = datetime.date.fromisoformat(args.since)

    records, attachments = {}, set()
    for path in sorted(directory.rglob("PDR-*")):
        if not path.is_file() or path.suffix not in (".md", ".svg"):
            continue
        rel = path.relative_to(directory).as_posix()
        if path.name in APPENDICES or path.suffix == ".svg":
            attachments.add(rel)
        else:
            records[rel] = path.read_text(encoding="utf-8-sig")

    layout = check_layout(directory, records, attachments)
    problems, new_count = [], 0
    for name, body in records.items():
        found, is_new = check_format(name, body, since)
        problems.extend(found)
        new_count += int(is_new)
    print("check_pdr: записей %d (v2: %d, старый минимум: %d), приложений и схем %d"
          % (len(records), new_count, len(records) - new_count, len(attachments)))
    print("check_pdr: раскладка и индекс — ошибок %d; формат — замечаний %d"
          % (len(layout), len(problems)))
    for item in (layout + problems)[:30]:
        print("  ", item)
    if layout or problems:
        print("Индекс: docs/pdl/README.md; формат: templates/pdr.md")
        return 0 if args.report else 1
    print("check_pdr: формат и индекс в порядке")
    return 0


if __name__ == "__main__":
    sys.exit(main())
