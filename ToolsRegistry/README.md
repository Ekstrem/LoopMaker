# Общий реестр инструментов и сценариев петли

**Владелец реестра:** @TM (ToolsMaster). **Процессный владелец:** @LM (LoopMaster).  
**Проекты:** XDiary, Chat, DigiTFactory, ExInfra — один реестр на все проекты.  
**Дата создания / обновления:** 30.12.2026.

## Назначение

**Хочу выполнить операцию** → [сценарии PowerShell](SCENARIOS.md). **Ищу существующий инструмент** → [инструменты и их статусы](REGISTRY.md). **Предлагаю уточнение к правилам** → [вопрос @LM про §26](proposals/powershell-scenarios-v1.md).

Сценарий показывает, как применить уже доступные средства. Это не новая утилита, не выдача прав и не исключение из [§26](../RULES.md). Стандартные DSH и CLI не регистрируются как инструменты; они могут встречаться в примерах.

## Что лежит здесь

- [`registry.json`](registry.json) — **единственный источник**: `entries` — самодельные инструменты, `scenarios` — карточки по идентификатору.
- [`REGISTRY.md`](REGISTRY.md) и [`SCENARIOS.md`](SCENARIOS.md) — две проекции, не самостоятельные списки.
- [`STANDARD-TOOLS.md`](STANDARD-TOOLS.md) — справка по стандартным DSH и внешним CLI.
- [`schema/registry.schema.json`](schema/registry.schema.json) — JSON Schema v1; раздел `scenarios` необязателен для старых снимков.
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

## Сценарии PowerShell

На 30.12.2026: **8 карточек отдельно от 185 инструментов**. `audience` показывает, кому пригодится приём, а не права на запуск и не `scope` инструмента:

- `common` — общие задачи нескольких ролей в нескольких проектах (5);
- `role:<тег>` — профильная работа одной роли в разных проектах (2);
- `project:<имя>` — зависимость от структуры или условий одного проекта (1).

Поиск из корня LoopMaker по цели, без исполнения найденного текста:

```powershell
$db = Get-Content -Raw -Encoding UTF8 ToolsRegistry/registry.json | ConvertFrom-Json
$db.scenarios.PSObject.Properties | Where-Object { $_.Value.purpose -match 'прогон' } | Select-Object Name, @{n='Цель'; e={$_.Value.purpose}}
$db.scenarios.'ps.ci.watch' | Format-List
```

Ключ и `revision` задают версию, например `ps.ci.watch@1`. `reference` — справка о штатном применении; `candidate` — пример для проверки с владельцем домена. Это поле `maturity` карточки, а не приёмка инструмента. За карточки отвечает @TM. Новая цель — новый ID; изменение шагов, условий, параметров или смысла результата — следующая ревизия. Прежняя версия остаётся в Git.

При обновлении правьте `scenarios`, затем синхронизируйте `SCENARIOS.md` в том же изменении. Сверяйте уникальность ключей, переменные `steps` с `parameters`, источники и ссылки `tool_refs` с именами в `entries`. Схема проверяет структуру, но не права, безопасность команд и не связи между записями. Не добавляйте секреты, личные пути или содержимое сессий.

## Поля записи инструмента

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
