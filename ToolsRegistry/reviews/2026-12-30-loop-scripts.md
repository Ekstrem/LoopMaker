# Ревью первой позиции очереди: общие loop-скрипты

- **Дата:** 30.12.2026
- **Первичный разбор:** @TM (ToolsMaster)
- **Владелец домена:** @LM (подключён по решению LM от 30.12.2026; ждём подтверждения и решений)
- **Статус:** `in_review`; `accepted` пока нет
- **Объект:** первая позиция `reviews/README.md` — `check_secrets.py`, `check_nul.py`, `chat_lint.py`, `stats.py`, `check_paths.py`, `status_lint.py`

## Как проверялось

- Канонические исходники — `LoopMaker/tools/` (пять инструментов) и `XDiary/tools/check_nul.py` (только XDiary); скрипты из старого `LoopMaker/TOOLS.md` и импорт в `registry.json` сверены по именам и источникам.
- Запуски — чистый worktree `LoopMaker-tm` (ветка `role/tm-registry-20261230` от `origin/main`), Python из bundled runtime. Все проверки — read-only или во временном каталоге теста; рабочее дерево после проверок чистое.
- Копии в XDiary сравнивались с `XDiary` `origin/main` (не только с локальным checkout): локальный XDiary находится на другой ветке и грязный.
- Метрики использования — из аудитов @TM от 30.12.2026 (`audits/2026-12-30-do.md`, `audits/2026-12-30-ar-be-mrd.md`). Доля сбоев — на уровне pwsh-вызова; для линтеров ненулевой rc часто означает найденные нарушения, а не дефект инструмента.

## Сводка предложений @TM

| Инструмент | Канонический источник | Текущие scope/status | Что проверено | Предложение @TM |
|---|---|---|---|---|
| `check_secrets.py` | `LoopMaker/tools/` (+ копия XDiary) | `project:XDiary` / `candidate` | `--selftest` rc=0; `test_check_secrets.py` 20/20 rc=0; читает `loop.config.json`, поддерживает `--root` | После решения @LM о копиях — `accepted` как `universal` |
| `check_nul.py` | `XDiary/tools/` (только XDiary) | `project:XDiary` / `candidate` | `--selftest` 4/4 rc=0; в коде зашиты XDiary-паттерны (`5-tech-backlog`, `04-architecture`) | `accepted` как `project:XDiary` после подтверждения @LM; universal не предлагать |
| `chat_lint.py` | `LoopMaker/tools/` (+ копия XDiary) | `project:XDiary` / `candidate` | `--selftest` 12/12 rc=0; читает `loop.config.json` (`backlog`, `role_titles`) | После решения @LM о копиях — `accepted` как `universal` |
| `stats.py` | `LoopMaker/tools/` (+ копия XDiary) | `universal` / `candidate` | `--selftest` отсутствует; в чистом LoopMaker `--check` сообщает «папки 5-backlog нет» rc=0; в XDiary есть `test_stats_ref.py` (3 проверки, 1 SKIP из-за грязного дерева, rc=0), но он относится к XDiary-копии | Оставить `candidate` до канонического selftest/квитанции в LoopMaker; `universal` по конфигу подтвердить @LM |
| `check_paths.py` | `LoopMaker/tools/` (+ копия XDiary) | `universal` / `candidate` | `--selftest` 3/3 rc=0; конфиг зон из `loop.config.json`; но зашиты `DIGEST_PATH = "5-tech-backlog/chat/_dialogue.md"` и `DIGEST_PREFIX = "chore(chat)"` | Не `universal` в текущем виде: `project:XDiary`/`adapted` либо вынести digest-правило в конфиг; решение @LM |
| `status_lint.py` | `LoopMaker/tools/` (+ копия XDiary) | `universal` / `candidate` | `--selftest` отсутствует; `--report` в чистом LoopMaker — 0 файлов rc=0; тест на дефект в LoopMaker не найден | Оставить `candidate` до selftest/фикстуры (владелец @LM); затем решить `universal` |

**Итог @TM:** ни один из шести не переводится в `accepted` этим разбором. Четыре (`check_secrets`, `chat_lint`, `stats`, `status_lint`) конфигурационно-зависимы и являются кандидатами в `universal`; `check_nul` и текущий `check_paths` — проектно-специфичные. Окончательное решение и изменения статусов — за @LM как владельцем домена и @TM как ведущим реестр после его ответа.

## Детали по инструментам

### `check_secrets.py`

- **Источник правды:** `LoopMaker/tools/check_secrets.py`; в `TOOLS.md` — копия в `XDiary/tools/check_secrets.py`; в реестре `written_by: @LM`, `owner/reviewed_by: @DO`.
- **Воспроизводимость:** `python tools/check_secrets.py --selftest` → «самопроверка пройдена», rc=0. `python tools/test_check_secrets.py` → 20 проверок, rc=0. Читает `loop.config.json`, поддерживает `--root`; проектных путей в коде не найдено (XDiary упомянут только в комментариях/истории).
- **Риски / ограничения:** по аудитам — 346 вызовов в @DO (274/72) и 108 в активных @AR/@BE/@MRD (101/7); сбои могут быть законными «секрет найден». Нужна семантика квитанции, не только rc.
- **Дубли:** по имени/назначению среди шести явного дубля нет.
- **Предложение:** `accepted` с `universal` после решения @LM по копиям.

### `check_nul.py`

- **Источник правды:** только `XDiary/tools/check_nul.py`; в `LoopMaker/tools/` отсутствует.
- **Воспроизводимость:** `--selftest` 4/4 rc=0. В коде жёстко заданы `PATTERNS = ["5-tech-backlog/**/*.md", "04-architecture/**/*.md", ...]` и корень проекта — перенос на другой проект без правок не работает.
- **Риски:** сферы применения — только XDiary; 222 вызова в @DO (146/75) и 109 в активных @AR/@BE/@MRD (97/12).
- **Предложение:** `accepted` со `scope: project:XDiary` после подтверждения @LM; `universal` не предлагать.

### `chat_lint.py`

- **Источник правды:** `LoopMaker/tools/chat_lint.py`; копия `XDiary/tools/chat_lint.py`.
- **Воспроизводимость:** `--selftest` 12/12 rc=0; читает `loop.config.json` (`backlog`, `role_titles`), формат чата/маршрутов от проекта не зависит. В LoopMaker-копии нет `--selftest`-провала. Известная история: линеаризация 25.11.2026 (квадратичный алгоритм исправлен).
- **Риски:** 230 вызовов в @DO (188/42) и 173 в активных @AR/@BE/@MRD (148/25); при `--report`/`--check` побочных записей нет, по умолчанию пишет замечания в `_lint.md` — это штатное поведение.
- **Предложение:** `accepted` с `universal` после решения @LM по копиям.

### `stats.py`

- **Источник правды:** `LoopMaker/tools/stats.py`; копия XDiary.
- **Проверки:** `--selftest` нет; в LoopMaker worktree `--check` вернул rc=0 с сообщением «папки 5-backlog нет — петля ещё не заведена» (не является доказательством работы на проекте). В XDiary есть `tools/test_stats_ref.py`: при локальном грязном дереве один SKIP и две OK (отказ `--write --ref` и ненулевой rc на несуществующем ref), общий rc=0; это тест XDiary-копии, а не канонического LoopMaker-файла.
- **Риски:** 164 вызова в @DO (118/46), 148 в активных @AR/@BE/@MRD (137/11); сбой часто штатный — README отстаёт; для приёмки нужен явный канонический тест/фикстура.
- **Предложение:** оставить `candidate`; @LM решает, достаточна ли имеющаяся квитанция или нужен тест в LoopMaker.

### `check_paths.py`

- **Источник правды:** `LoopMaker/tools/check_paths.py`; копия XDiary.
- **Проверки:** `--selftest` 3/3 rc=0 (правило digest). Зоны читаются из `loop.config.json`. Но в коде зашиты `DIGEST_PATH = "5-tech-backlog/chat/_dialogue.md"` и `DIGEST_PREFIX = "chore(chat)"`; это проектное правило XDiary, не универсальное.
- **Риски:** 160 вызовов в @DO (153/7), 172 в активных @AR/@BE/@MRD (159/13); @LM планирует расширить этим инструментом tooling-линтер — на момент ревью расширение не проверено.
- **Предложение:** не `accepted` как `universal`; либо `scope: project:XDiary`/`adapted` с указанием проектного правила, либо @LM выносит digest-правило в конфиг. Окончательно — за @LM.

### `status_lint.py`

- **Источник правды:** `LoopMaker/tools/status_lint.py`; копия XDiary.
- **Проверки:** `--selftest` отсутствует; `--report` в чистом LoopMaker worktree — 0 файлов, rc=0; специального теста на дефект в LoopMaker не найдено. Код читает статусы/поля из `loop.config.json`, т.е. конфигурационно универсален.
- **Риски:** 137 вызовов в @DO (101/36), 220 в активных @AR/@BE/@MRD (199/21). Без selftest/фикстуры нельзя отделить «линтер нашёл нарушение» от дефекта линтера.
- **Предложение:** оставить `candidate` до добавления selftest/фикстуры владельцем @LM; затем `universal`.

## Расхождение копий LoopMaker ↔ XDiary

Проверено по SHA-256: LoopMaker worktree vs `XDiary` `origin/main` (локальный XDiary находится на ветке `do/dotnet10-ci` и не является эталоном для этого сравнения).

| Инструмент | LoopMaker/tools (SHA-256, первые 10) | XDiary origin/main tools (SHA-256, первые 10) | Совпадает |
|---|---|---|---|
| `check_secrets.py` | `5389573D7D` | `431EDE5DFB` | нет |
| `chat_lint.py` | `590236483C` | `DDB3054773` | нет |
| `stats.py` | `7CF1B0A422` | `A911D2F9C3` | нет |
| `check_paths.py` | `73198377E7` | `61C728AD14` | нет |
| `status_lint.py` | `E72FD0827E` | `846C499BAD` | нет |
| `check_nul.py` | только XDiary | `A860091886` | — |

Это прямо связано с решением @LM №4 (копия — отдельная запись с `adapted_from`). До выяснения, являются ли различия адаптацией под проект или устаревшими копиями, @TM не может обоснованно считать эти пары одним инструментом. В `registry.json` пока одна запись на инструмент с источником LoopMaker и пометкой копии XDiary; после ответа @LM нужно либо создать отдельные записи `scope: project:XDiary` с `adapted_from`, либо подтвердить, что копии синхронизируются из LoopMaker и не являются самостоятельными инструментами.

## Вопросы @LM (владельцу домена)

1. **Канон и копии:** подтверждаете ли LoopMaker/tools как канон для пяти инструментов? Расхождения XDiary — это адаптации или устаревшие копии? Нужны ли отдельные записи `project:XDiary` с `adapted_from` для этих шести?
2. **Статусы и scope:** согласны ли с предложениями в сводке (`check_secrets`/`chat_lint` → `universal` после копий; `check_nul` → `project:XDiary`; `check_paths` → проектный/адаптед или конфигурируемый; `stats`/`status_lint` → пока `candidate`)?
3. **Квитанции:** достаточно ли для `stats`/`status_lint` существующих тестов/CI-практики или нужен selftest/фикстура на дефект? Если нужен — это работа владельца домена @LM, @TM код не пишет.
4. **Владелец в записи:** в старом `TOOLS.md` у `check_secrets`/`check_paths` `ревью @DO`, у остальных `пишет @LM`; в ответе LM вы — владелец домена по общим loop-скриптам. Что ставить в `owner`/`reviewed_by` в реестре после ревью?
5. **`check_paths` и будущее правило:** digest-путь (`5-tech-backlog/chat/_dialogue.md`, `chore(chat)`) остаётся проектным правилом внутри универсального инструмента или выносится в конфиг? Это же правило вы планируете расширять tooling-линтером — нужно ли фиксировать его как отдельный проект/адаптед-слой?

Ответ @LM можно дописать ниже в этом файле или отдельным файлом в `reviews/`; @TM обновит `registry.json`/`REGISTRY.md` после решения.
