#!/usr/bin/env python
"""check_eventstore_registration.py — канон регистрации `EventStoreDbContext`.

PDR-051 / @DR 2026-12-07: DTF 1.0.x — `AddEventStorePostgres` сам вызывает
`AddDbContext<EventStoreDbContext>` (CommandRepository.Postgres 1.0.1, строка 40).
Ручной `AddDbContext<EventStoreDbContext>` в Program.cs **запрещён** — это дублирование,
а не обход. Старый канон (требовал одну типизированную регистрацию ДО DF) отменён.

    python tools/check_eventstore_registration.py
    python tools/check_eventstore_registration.py --selftest

rc: 0 — канон соблюдён (ручного AddDbContext<EventStoreDbContext> нет);
1 — нарушение (ручной AddDbContext найден — дублирование); 2 — проверять нечего.
"""
import argparse, glob, hashlib, os, re, sys

DF_CALL = re.compile(r'AddEventStorePostgres\s*<')
TYPED = re.compile(r'AddDbContext\s*<\s*[A-Za-z0-9_.]*EventStoreDbContext\s*>')
STORE = re.compile(r'Add(?:Event|Read)StorePostgres\s*<([^;]*?)>\s*\(')
MANUAL_CTX = re.compile(r'AddDbContext\s*<\s*([A-Za-z0-9_.]+)\s*>\s*\(')


def analyze(text):
    line_df = None
    typed = []
    for i, line in enumerate(text.splitlines(), 1):
        if line_df is None and DF_CALL.search(line):
            line_df = i
        if TYPED.search(line) and not line.strip().startswith('//'):
            typed.append(i)
    return line_df, typed


# ---- NEW verdict (DTF 1.0.x canon) ----
# no-typed = OK (library handles it). typed lines = VIOLATION (duplication).
def verdict(line_df, typed):
    if line_df is None:
        return 'no-df', ''
    if not typed:
        return 'ok', 'AddEventStorePostgres on line %d — OK (DTF 1.0.x handles it)' % line_df
    if len(typed) > 1:
        return 'extra-typed', 'строки %s — ручной AddDbContext<EventStoreDbContext> запрещён (канон DTF 1.0.x)' % typed
    return 'extra-typed', 'строка %d — ручной AddDbContext<EventStoreDbContext> запрещён (канон DTF 1.0.x)' % typed[0]


def analyze_read_contexts(text):
    owned = {}
    for i, line in enumerate(text.splitlines(), 1):
        m = STORE.search(line)
        if not m: continue
        args = [a.strip() for a in m.group(1).split(',')]
        if len(args) >= 3:
            owned.setdefault(args[2].split('.')[-1], []).append(i)
    manual = {}
    for i, line in enumerate(text.splitlines(), 1):
        for m in MANUAL_CTX.finditer(line):
            manual.setdefault(m.group(1).split('.')[-1], []).append(i)
    return [(ctx, lines[0], manual[ctx]) for ctx, lines in owned.items() if ctx in manual]


def manual_after_library(text, owned_contexts):
    library = {}
    for i, line in enumerate(text.splitlines(), 1):
        m = STORE.search(line)
        if not m: continue
        args = [a.strip() for a in m.group(1).split(',')]
        if len(args) >= 3:
            library.setdefault(args[2].split('.')[-1], []).append(i)
    manual = {}
    for i, line in enumerate(text.splitlines(), 1):
        for m in MANUAL_CTX.finditer(line):
            manual.setdefault(m.group(1).split('.')[-1], []).append(i)
    out = []
    for ctx, df_lines in library.items():
        # NEW: EventStoreDbContext manual registration IS a defect now (DR 2026-12-07)
        for line_no in manual.get(ctx, []):
            if line_no > df_lines[0]:
                out.append((ctx, df_lines[0], line_no))
    return out


def selftest():
    ok = total = 0
    def case(text, want, label):
        nonlocal ok, total; total += 1
        got, _ = verdict(*analyze(text))
        if got == want: ok += 1
        else: print('  [FAIL] %s: got %s, want %s' % (label, got, want))

    df = 'builder.Services.AddEventStorePostgres<IA, IAM>(cs, null);\n'
    typed = ('builder.Services.AddDbContext<DigiTFactory.Libraries.CommandRepository.Postgres.'
             'EventStoreDbContext>(o => o.UseNpgsql(cs));\n')
    case(df, 'ok', 'только DF — OK (DTF 1.0.x)')
    case(df + typed, 'extra-typed', 'DF + typed — дефект (дублирование)')
    case(typed + df, 'extra-typed', 'typed + DF — дефект (дублирование)')
    case(df + typed + typed, 'extra-typed', 'DF + две типизированные — дефект')
    case('// нет DF вовсе\n' + typed, 'no-df', 'нет DF')
    case('// ' + typed.strip() + '\n' + df, 'ok', 'закомментированная не считается')

    # read-store registration (unchanged)
    read_ok = 'builder.Services.AddReadStorePostgres<IA, IRM, ReadDbContext>(cs, null);\n'
    read_bad = read_ok + 'builder.Services.AddDbContext<ReadDbContext>(o => o.UseNpgsql(cs));\n'
    total += 2
    if not analyze_read_contexts(read_ok): ok += 1
    else: print('  [FAIL] clean read-registration')
    if analyze_read_contexts(read_bad): ok += 1
    else: print('  [FAIL] manual AddDbContext after AddReadStorePostgres')

    # manual_after_library — EventStoreDbContext NOW included as potential defect
    total += 4
    df_read = 'builder.Services.AddReadStorePostgres<IJournal, JournalReadModel, ReadDbContext>(cs, null);\n'
    manual_read = 'builder.Services.AddDbContext<ReadDbContext>(o => o.UseNpgsql(cs));\n'
    if manual_after_library(df_read + manual_read, None): ok += 1
    else: print('  [FAIL] manual after read-library')
    if not manual_after_library(manual_read + df_read, None): ok += 1
    else: print('  [FAIL] manual BEFORE library — not a defect')
    # NEW: EventStoreDbContext manual after DF IS a defect now
    df_es = ('builder.Services.AddEventStorePostgres<IA, IAM, '
             'DigiTFactory.Libraries.CommandRepository.Postgres.EventStoreDbContext>(cs, null);\n')
    if manual_after_library(df_es +
            'builder.Services.AddDbContext<EventStoreDbContext>(o => o.UseNpgsql(cs));\n', None):
        ok += 1
    else:
        print('  [FAIL] AddDbContext<EventStoreDbContext> after DF — MUST be flagged (DTF 1.0.x)')
    # but BEFORE is still OK
    if not manual_after_library(
            'builder.Services.AddDbContext<EventStoreDbContext>(o => o.UseNpgsql(cs));\n' + df_es, None):
        ok += 1
    else:
        print('  [FAIL] typed BEFORE DF — library TryAdd wins, not a defect')

    print('check_eventstore_registration --selftest: %d/%d' % (ok, total))
    return 0 if ok == total else 1


def main():
    if hasattr(sys.stdout, 'reconfigure'):
        sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    ap = argparse.ArgumentParser(description='Канон регистрации EventStoreDbContext (DTF 1.0.x)')
    ap.add_argument('--root', default='6-msa')
    ap.add_argument('--selftest', action='store_true')
    ap.add_argument('--warn-only', action='store_true')
    a = ap.parse_args()
    if a.selftest:
        return selftest()

    files = sorted(glob.glob(os.path.join(a.root, '**', '*.Api', 'Program.cs'), recursive=True))
    if not files:
        files = sorted(glob.glob(os.path.join(a.root, '**', 'Program.cs'), recursive=True))
        files = [f for f in files if 'Tests' not in f and 'SmokeTest' not in f]
    checked = bad = 0
    for path in files:
        text = open(path, encoding='utf-8', errors='replace').read()
        line_df, typed = analyze(text)
        if line_df is None: continue
        checked += 1
        for ctx, df_line, manual_line in manual_after_library(text, None):
            print('  %-64s DBCTX %s: DF on %d, manual on %d — duplicate (DTF 1.0.x)'
                  % (path.replace(os.sep, '/'), ctx, df_line, manual_line))
            bad += 1
        for ctx, df_line, manual_lines in analyze_read_contexts(text):
            print('  %-64s READ-CTX %s: DF on %d, manual on %s — model without read-mappings'
                  % (path.replace(os.sep, '/'), ctx, df_line, manual_lines))
            bad += 1
        state, detail = verdict(line_df, typed)
        print('  %-64s %s %s' % (path.replace(os.sep, '/'), state, ('(%s)' % detail) if detail else ''))
        if state not in ('ok', 'no-df'):
            bad += 1
    if checked == 0:
        print('::error::check_eventstore_registration: no files with AddEventStorePostgres in %s' % a.root)
        return 2
    digest = hashlib.sha256(''.join(open(p, 'rb').read().decode('utf-8', 'replace')
                                    for p in files).encode()).hexdigest()[:12]
    print('checked: %d files | violations: %d | tool=check_eventstore_registration.py@%s'
          % (checked, bad, digest))
    if bad:
        if a.warn_only:
            print('::warning::check_eventstore_registration: %d violations (warn-only)' % bad)
            return 0
        print('::error::check_eventstore_registration: %d violations — manual AddDbContext<EventStoreDbContext> forbidden (DTF 1.0.x)' % bad)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())