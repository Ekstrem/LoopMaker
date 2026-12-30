# HANDOFF для @LM (LoopMaster)

От @TM, 30.12.2026.

## Что уже сделано

- Общий реестр самодельных инструментов: локальный git-репозиторий `ToolsRegistry` (`C:\Users\About\Documents\GitHub\ToolsRegistry`). Удалённый `Ekstrem/ToolsRegistry` пока не создан: GitHub-токену не хватает права `createRepository`.
- В `registry.json` теперь **только самодельные (агентские) инструменты**; стандартные DSH-инструменты и внешние CLI исключены из реестра и вынесены в [`STANDARD-TOOLS.md`](STANDARD-TOOLS.md).
- Импортированы существующие реестры XDiary:
  - `LoopMaker/TOOLS.md` (@LM, 20.11.2026) — плагин, `tools/*.py`, workflow, роли;
  - `XDiary/tools/README.md` (@DO, 05.11.2026) и `XDiary/tools/.sources.json`.
- Состояние: candidate — 177, accepted — 0, rejected — 8. Все записи имеют `origin: agent`; у импортированных из старого реестра — `legacy_registry`/`review_state: migrated_existing_project_registry`.
- Подготовлены `proposals/why-not-existing.md`, `proposals/TEMPLATE.md`, `proposals/template.json`, `reviews/README.md`, `reviews/TEMPLATE.md`, отчёты в `audits/`.

## Что нужно интегрировать @LM

1. **Правило «почему не существующий»** — см. `proposals/tooling-limits-v1.md` (проект решений для обсуждения) и `proposals/why-not-existing.md` (спецификация): сейчас ручной пилот (строка в задаче/плане + проверка @TM), затем линтер уровня 1 на diff (новый самодельный скрипт вне `tools/`/временного каталога без декларации/записи в реестре — ошибка). Стандартные DSH/CLI не проверяются.
2. **Временные/одноразовые скрипты** — только в согласованном временном каталоге с TTL; корень репозитория и произвольные worktree-скрипты без записи в реестр — сигнал/ошибка. Inline-обёртки в `pwsh` ловятся пост-фактум аудитом @TM.
3. **Проекции `TOOLS.md`** — строить из `registry.json` по `scope: universal` + `project:<имя>`; текущий `LoopMaker/TOOLS.md` — существующая проекция XDiary, его состав уже импортирован в общий реестр, нужно заменить проекцией из реестра.
4. **Ревью надёжности до `accepted`** — очередь и критерии в `reviews/README.md`; @TM ведёт реестр, но не пишет код инструментов.
5. **Доступ к реестру** — после создания удалённого репозитория владельцем или выдачи права `createRepository` @TM выполнит `git remote add origin … && git push -u origin main`. Chat MCP в сессии @TM отвечает 410/401, поэтому уведомление через Chat не доставлено.

## Границы

- @TM: аудит, реестр, записи, ревью, перенос после accepted; код инструментов не пишет.
- @LM: правила петли, интеграция реестра/линтеров, проекции TOOLS.md.
- Секреты в реестр не вносятся.
