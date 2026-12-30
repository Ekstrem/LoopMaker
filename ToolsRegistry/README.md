# Общий реестр самодельных инструментов петли

**Владелец реестра:** @TM (ToolsMaster). **Процессный владелец:** @LM (LoopMaster).  
**Проекты:** XDiary, Chat, DigiTFactory, ExInfra — один реестр на все проекты.  
**Дата создания / обновления:** 30.12.2026.

## Назначение

Реестр отвечает на два вопроса: (1) какие **самодельные** инструменты уже есть, чтобы не создавать дубли; (2) какой у них источник правды, владелец, статус, полезность и эффективность. Он не заменяет правила проекта и не даёт роли права писать код: @TM переносит, регистрирует и оценивает; разработка — у владельца домена.

**Граница:** стандартные DSH-инструменты (`pwsh`, `read`, `write`, `edit`, `grep`, `chat_*`, `job_*`, `todo_write`, `subagent`, `timeline_*`, ...) и внешние CLI (`git`, `gh`, `python`, `dotnet`, `cargo`, `ssh`, `scp`, `kubectl`, `k3s`, ...) — **не предмет реестра**. Они вынесены в [`STANDARD-TOOLS.md`](STANDARD-TOOLS.md) и показываются в аудитах только как контекст использования.

## Что лежит здесь

- `registry.json` — **единственный машиночитаемый источник правды** самодельных инструментов.
- `REGISTRY.md` — человекочитаемая проекция `registry.json`.
- `STANDARD-TOOLS.md` — стандартные DSH/внешние CLI, исключённые из реестра.
- `schema/registry.schema.json` — JSON Schema.
- `proposals/` — механизм «почему не существующий», шаблон заявки и проект ограничений тулинга ([`proposals/tooling-limits-v1.md`](proposals/tooling-limits-v1.md)) — предложение @LM.
- `reviews/` — очередь и шаблон ревью надёжности до `accepted`.
- `catalog/` — общий каталог самодельных инструментов; пока пуст, перенос — после `accepted`.
- `audits/` — отчёты аудитов @DO и активных @AR/@BE/@MRD от 30.12.2026.
- [`HANDOFF-LM.md`](HANDOFF-LM.md) — что @TM передаёт @LM для интеграции.

## Существующие реестры, которые импортированы

- **[`LoopMaker/TOOLS.md`](https://github.com/Ekstrem/LoopMaker/blob/main/TOOLS.md)** — реестр инструментов XDiary (@LM; 20.11.2026): плагин доставки, `tools/*.py`, workflow, роли. Импортированы плагин-компоненты, все `*.py` из `LoopMaker/tools/` и `XDiary/tools/` (с метаданными, где они есть в TOOLS.md) и все workflow из `XDiary/.github/workflows/`.
- **[`XDiary/tools/README.md`](https://github.com/Ekstrem/XDiary/blob/main/tools/README.md)** — инвентарь `tools/` и правила самопроверки (@DO; 05.11.2026); **[`XDiary/tools/.sources.json`](https://github.com/Ekstrem/XDiary/blob/main/tools/.sources.json)** — манифест копий «LoopMaker → XDiary».
- Дубликаты между старым реестром и кандидатами @TM сведены по имени; данные аудитов сохранены в `usefulness`/`used_by`.

## Текущее состояние (30.12.2026)

- **candidate: 177** — импортированные существующие инструменты XDiary, а также кандидаты из аудитов @DO/@AR/@BE/@MRD. До `accepted` — ревью надёжности.
- **accepted: 0** — ни один самодельный инструмент пока не прошёл ревью надёжности в общем реестре. Это осознанно: старое `TOOLS.md` XDiary не является актом приёмки общего реестра.
- **rejected: 8** — эфемерные обёртки (`r.sh`, `pu.sh` и др.), одноразовые паттерны и временный askpass-помощник.

Полные отчёты аудитов и CSV — в `audits/`.

## Поля записи

`name`, `kind` (`script` / `plugin` / `mcp` / `workflow` / `api` / `ssh` / `other`), `scope` (`universal` / `project:<имя>` / `adapted`), `purpose`, `source`, `owner`, `used_by`, `usefulness`, `efficiency`, `status` (`accepted` / `candidate` / `rejected` / `superseded`), `rejected_reason`.
Дополнительно: `origin: agent`, `review_state`, `source_audit`, `added_at`, `legacy_registry`, `process`, `dependencies`, `written_by`, `reviewed_by`.

## Проверка «почему не существующий»

До создания нового самодельного инструмента (скрипта/обёртки/плагина/MCP/CI-инструмента) агент проверяет **registry.json** и фиксирует:
1) «Новый инструмент: …»;
2) «Проверено в реестре: …; запросы: …; найдено: …»;
3) «Почему не существующий: …»;
4) «Тип: постоянный / временный (TTL)».

Если инструмента нет — заявка по [`proposals/TEMPLATE.md`](proposals/TEMPLATE.md) передаётся @TM; он вносит `candidate` или `rejected` с причиной. `accepted` — только после ревью надёжности (`reviews/`). Стандартные DSH/CLI проверять в реестре не нужно — используй их как обычно.

Подробная спецификация линтера для @LM — [`proposals/why-not-existing.md`](proposals/why-not-existing.md).

## Границы

- @TM **не пишет код инструментов**; переносит, регистрирует, оценивает.
- @LM отвечает за правила петли, интеграцию реестра и линтеров; @TM не меняет процесс/правила и не трогает статусы задач.
- Секреты в реестр не вносятся; найденный секрет — инцидент.
- Проектные `TOOLS.md` становятся проекциями общего реестра; их синхронизацию интегрирует @LM.
