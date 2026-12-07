#!/usr/bin/env python3
# КОПИЯ из LoopMaker/status_lint.py (источник правды там; правка — в обоих местах).
"""Линтер статусов задачи: значение из списка + обязательные поля под статус.

PDR-053 (владелец 2026-12-07): цепочка Идея → Планирование → Ревью плана → ToDo → В работе → Закрыта.

Что проверяет:
  1. статус входит в список из `loop.config.json` (`statuses`);
  2. синонимы ловятся отдельно и с подсказкой;
  3. обязательные поля: Планирование → ## План, Ревью плана → Проверяет план,
     В паузе → Пауза + Разблокирует, Закрыта → ## Результат (с артефактом);
  4. саморевью (Проверяет план не может быть автором);
  5. формат Проверяет план: один доменный ревьюер из списка.

Запуск:
    python tools/status_lint.py --config loop.config.json
    python tools/status_lint.py --report
    python tools/status_lint.py --json
"""
import argparse, json, os, subprocess, datetime, re, sys

CONFIG = "loop.config.json"
TASK_ID = re.compile(r"^(?:[A-Z]{2,3})-\d{2,4}\.md$")
STATUS_RE = re.compile(r"Статус:\*\*\s*(.+)")
STATUS_LINE = re.compile(r"^(\s*-\s*\*\*Статус:\*\*\s*)(.+?)(\s*)$")

SYNONYMS = {
    "открыта": "ToDo", "выполнена": "Закрыта", "выполнено": "Закрыта",
    "готово": "Закрыта", "done": "Закрыта", "сделана": "Закрыта",
    "пауза": "В паузе", "идеи": "Идея",
    "на проработке": "Планирование", "прорабатывается": "Планирование",
    "проработана": "Планирование", "на ревью": "Ревью плана",
    "todo": "ToDo", "на проверке": "Ревью плана",
}

DEFAULT_RULES = {
    "Планирование": ["План"],
    "Ревью плана": ["Проверяет план"],
    "ToDo": ["Приоритет", "Зависимости"],
    "В работе": ["В работе с", "Зависимости"],
    "В паузе": ["Пауза", "Разблокирует"],
    "Закрыта": ["Результат"],
    "Отклонена": ["Причина"],
}

ERROR_FIELDS = {
    "Закрыта:Результат",
    "Планирование:План",
    "Ревью плана:Проверяет план",
    "В паузе:Пауза",
    "В паузе:Разблокирует",
}

VALID_REVIEWERS = {"ar", "do", "po", "tl", "lm", "dr"}
AUTHOR_BY_FOLDER = {"arch": "ar", "devops": "do", "back-end": "be", "front-end": "fe", "tester": "te"}


def repo_root(arg=None):
    if arg: return os.path.abspath(arg)
    return os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def load_config(root, path=None):
    path = path or os.path.join(root, CONFIG)
    if not os.path.exists(path):
        sys.exit("status_lint: нет %s" % CONFIG)
    return json.load(open(path, encoding="utf-8-sig"))


def field_value(text, name):
    m = re.search(r"\*\*" + re.escape(name) + r":\*\*\s*(.+)", text)
    if m: return m.group(1).strip()
    m = re.search(r"^##\s+" + re.escape(name) + r"\s*$(.*?)(?=^##\s|\Z)", text, re.M | re.S)
    if m: return m.group(1).strip()
    return ""


def self_review(rel, text):
    parts = rel.split("/")
    folder = parts[1] if len(parts) > 1 else ""
    author = AUTHOR_BY_FOLDER.get(folder)
    if not author: return None
    value = field_value(text, "Проверяет план").strip().lower()
    got = ""
    for token in value.replace(",", " ").split():
        if token.startswith("@"):
            got = token.lstrip("@"); break
    if got and got == author:
        return (author, got)
    return None


def reviewer_format(text):
    value = field_value(text, "Проверяет план").strip()
    if not value: return None
    tags = [x.lstrip("@").lower() for x in re.findall(r"@[A-Za-z]+", value)]
    if len(tags) != 1:
        return "`Проверяет план:` — несколько тегов «%s», канон: один доменный ревьюер" % value[:40]
    if tags[0] not in VALID_REVIEWERS:
        return "`Проверяет план:` @%s — не доменный ревьюер (@AR/@DO/@PO/@TL/@DR)" % tags[0].upper()
    leftover = re.sub(r"@[A-Za-z]+", "", value).strip(" :—–()[]")
    if leftover:
        return "в `Проверяет план:` лишний текст «%s» — канон: один тег" % value[:40]
    return None


def task_files(root, cfg):
    backlog = cfg.get("backlog") or "5-backlog"
    folders = [f.get("folder") for f in (cfg.get("task_folders") or []) if f.get("folder")]
    if not folders and os.path.isdir(os.path.join(root, backlog)):
        folders = [d for d in sorted(os.listdir(os.path.join(root, backlog)))
                   if os.path.isdir(os.path.join(root, backlog, d))]
    out = []
    for folder in folders:
        base = os.path.join(root, backlog, folder)
        if not os.path.isdir(base): continue
        for fn in sorted(os.listdir(base)):
            if TASK_ID.match(fn):
                out.append(os.path.join(base, fn))
    return out


def last_commit_ts(root, rel):
    try:
        out = subprocess.run(["git", "log", "-1", "--format=%ct", "--", rel],
                             cwd=root, capture_output=True, text=True, encoding="utf-8",
                             errors="replace", timeout=20)
        if out.returncode == 0 and out.stdout.strip():
            return int(out.stdout.strip())
    except Exception: pass
    return None


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description="Линтер статусов и обязательных полей")
    ap.add_argument("--root", default=None)
    ap.add_argument("--config", default=None)
    ap.add_argument("--statuses", default=None)
    ap.add_argument("--report", action="store_true")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--since", default="2026-11-10T00:00")
    args = ap.parse_args()

    root = repo_root(args.root)
    cfg = load_config(root, args.config)
    statuses = [s.strip() for s in args.statuses.split(",")] if args.statuses \
        else (cfg.get("statuses") or [])
    rules = dict(DEFAULT_RULES)
    rules.update(cfg.get("status_rules") or {})

    try: since_ts = datetime.datetime.strptime(args.since, "%Y-%m-%dT%H:%M").timestamp()
    except ValueError: since_ts = datetime.datetime(2026, 11, 10, 0, 0).timestamp()

    problems, grandfathered = [], []
    for path in task_files(root, cfg):
        rel = os.path.relpath(path, root).replace("\\", "/")
        text = open(path, encoding="utf-8-sig").read()
        m = STATUS_RE.search(text)
        if not m:
            problems.append({"file": rel, "status": "", "level": "error", "problem": "нет поля Статус"})
            continue
        raw = m.group(1).strip()
        value = raw.split("(")[0].strip()
        if value not in statuses:
            hint = SYNONYMS.get(value.lower())
            problems.append({"file": rel, "status": value, "level": "error",
                             "problem": "статус вне списка" + (" → %s" % hint if hint else "")})
            continue
        if "(" in raw or ")" in raw:
            item = {"file": rel, "status": value, "level": "warn",
                    "problem": "статус с пояснением «%s»" % raw[raw.find("("):]}
            ts = last_commit_ts(root, rel)
            if ts is not None and ts < since_ts: grandfathered.append(item)
            else: problems.append(item)
        for field in rules.get(value, []):
            got = field_value(text, field)
            if not got.strip():
                level = "error" if ("%s:%s" % (value, field)) in ERROR_FIELDS else "warn"
                problems.append({"file": rel, "status": value, "level": level,
                                 "problem": "нет/пусто поле «%s»" % field})
        bad = self_review(rel, text)
        if bad:
            author, got = bad
            problems.append({"file": rel, "status": value, "level": "warn",
                             "problem": "саморевью: автор @%s и `Проверяет план: @%s`" % (author.upper(), got.upper())})
        if value == "Ревью плана":
            fmt = reviewer_format(text)
            if fmt:
                problems.append({"file": rel, "status": value, "level": "warn", "problem": fmt})

    if grandfathered and not args.json:
        print("[grandfathered] %d предупреждений ДО порога" % len(grandfathered))
        for p in grandfathered[:5]:
            print("  [grandfathered] %s: %s" % (p["file"], p["problem"][:90]))

    errors = [p for p in problems if p["level"] == "error"]
    warns = [p for p in problems if p["level"] == "warn"]

    if args.json:
        print(json.dumps({"total": len(problems), "errors": len(errors), "warnings": len(warns),
                          "statuses": statuses, "problems": problems}, ensure_ascii=False, indent=2))
    else:
        if problems:
            print("нарушений: %d (ошибок %d, предупреждений %d)" % (len(problems), len(errors), len(warns)), file=sys.stderr)
            for p in problems[:60]:
                mark = "!" if p["level"] == "error" else "~"
                print("  %s %s: [%s] %s" % (mark, p["file"], p["status"] or "—", p["problem"]), file=sys.stderr)
        else:
            print("статусы в порядке (файлов: %d, статусов: %d)" % (len(task_files(root, cfg)), len(statuses)))

    if args.report: return 0
    if args.strict: return 1 if problems else 0
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())