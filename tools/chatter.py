#!/usr/bin/env python3
"""Кнут-гейт: chatter — счёт сообщений роли за окно (владелец 2026-11-29).

Правило (AGENTS §4, 2026-11-29): чат — только когда есть проблема.
Порог: > N сообщений от одной роли за окно = кнут за пинг-понг.

Метрика №5 из METRICS.md (PDR-042), сейчас подключается как гейт.

    python tools/chatter.py --role ar --window 1        # за последний час
    python tools/chatter.py --role ar --window 24       # за сутки
    python tools/chatter.py --all --window 1            # все роли за час
    python tools/chatter.py --selftest

Источник правды: LoopMaker/tools/chatter.py
"""
import argparse
import datetime
import glob
import json
import os
import re
import sys

CONFIG = "loop.config.json"
MSG_RE = re.compile(r'^\s*-\s*\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2})\]\s*(?:→|->)\s*@\w+')


def load_config():
    path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), CONFIG)
    with open(path, encoding='utf-8-sig') as f:
        return json.load(f)


def parse_stamp(ts):
    try:
        return datetime.datetime.strptime(ts, "%Y-%m-%d %H:%M")
    except ValueError:
        return None


def count_messages(chat_dir, roles, window_hours=1, now=None):
    """{роль: N} — сообщений за последние window_hours."""
    if now is None:
        now = datetime.datetime.now()
    cutoff = now - datetime.timedelta(hours=window_hours)
    counts = {}
    for role in roles:
        path = os.path.join(chat_dir, role + '.md')
        if not os.path.exists(path):
            counts[role] = 0
            continue
        n = 0
        with open(path, encoding='utf-8', errors='replace') as f:
            for line in f:
                m = MSG_RE.match(line.strip())
                if not m:
                    continue
                ts = parse_stamp(m.group(1))
                if ts and ts >= cutoff:
                    n += 1
        counts[role] = n
    return counts


def selftest():
    """Негативный контроль (D-12)."""
    ok = 0
    total = 0

    def case(cond, label):
        nonlocal ok, total
        total += 1
        if cond:
            ok += 1
        else:
            print("  [FAIL] %s" % label)

    case(parse_stamp("2026-11-29 12:00") is not None, "штамп парсится")
    case(parse_stamp("мусор") is None, "мусор не парсится")
    case(MSG_RE.match("- [2026-11-29 12:00] → @AR: текст") is not None,
         "строка чата матчится")
    case(MSG_RE.match("- [2026-11-29 12:00] → ar: текст") is None,
         "адресат без @ не матчится")
    case(MSG_RE.match("просто текст") is None, "не-сообщение не матчится")

    # Синтетика: count_messages на фикстуре
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        with open(os.path.join(tmp, 'ar.md'), 'w', encoding='utf-8') as f:
            f.write("- [2026-11-29 12:00] → @LM: msg1\n"
                    "- [2026-11-29 12:30] → @LM: msg2\n"
                    "- [2026-11-28 12:00] → @LM: old\n")
        fake_now = datetime.datetime(2026, 11, 29, 13, 0)
        counts = count_messages(tmp, ['ar'], 1, fake_now)
        case(counts.get('ar') == 2, "2 сообщения за час (не 3)")

    print("chatter: selftest %d/%d" % (ok, total))
    return 0 if ok == total else 1


def main():
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass

    ap = argparse.ArgumentParser(description="Chatter: сообщения роли за окно")
    ap.add_argument("--role", default=None, help="роль (ar/be/do/fe/te/tl/po/lm/dr)")
    ap.add_argument("--all", action="store_true", help="все роли")
    ap.add_argument("--window", type=int, default=1, help="окно в часах (по умолчанию 1)")
    ap.add_argument("--threshold", type=int, default=5, help="порог кнута (по умолчанию 5)")
    ap.add_argument("--config", default=None)
    ap.add_argument("--selftest", action="store_true", help="самопроверка")
    args = ap.parse_args()

    if args.selftest:
        return selftest()

    cfg = load_config()
    chat_dir = os.path.join(cfg.get('backlog', '5-backlog'), 'chat')
    all_roles = list(cfg.get('role_titles', {}).keys())

    if args.all:
        roles = all_roles
    elif args.role:
        roles = [args.role.lower()]
    else:
        ap.error("--role XX или --all")

    counts = count_messages(chat_dir, roles, args.window)

    print("chatter: окно %d ч, порог %d" % (args.window, args.threshold))
    violations = []
    for role in roles:
        n = counts.get(role, 0)
        marker = " 🔴" if n > args.threshold else ""
        print("  %s: %d%s" % (role, n, marker))
        if n > args.threshold:
            violations.append(role)

    if violations:
        print("::error::chatter: превышение порога: %s" % ", ".join(violations))
        return 1

    print("chatter: в пределах порога")
    return 0


if __name__ == "__main__":
    sys.exit(main())
