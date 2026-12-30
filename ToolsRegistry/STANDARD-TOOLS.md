# Стандартные инструменты — НЕ реестр самодельных инструментов

Это отдельная справка, чтобы не смешивать платформу и внешние CLI с инструментами, которые создали роли.

## DSH-инструменты платформы (примеры)

`pwsh`, `read`, `write`, `edit`, `apply_patch`, `grep`, `glob`, `read_image`, `job_output`, `job_list`, `job_kill`, `chat_inbox`, `chat_send`, `chat_recent`, `chat_register`, `chat_roles`, `todo_write`, `subagent`, `subagent_fork`, `send_message`, `wait_agent`, `list_agents`, `list_subagent_models`, `create_goal`, `get_goal`, `update_goal`, `timeline_tree`, `timeline_tasks`, `timeline_pull`, `timeline_read`, `skill`, `ask_user_question`, `present`, `web_fetch`, `web_search`, `schedule_create`, `schedule_edit`, `plugin_manager`, `cordis_inspect`, `load_workspace_dependencies`, `list_mcp_resources`, `list_mcp_resource_templates`, `working_directory`, `cua_run_code`.

Это стандартные средства DSH. Они показываются в аудитах для контекста использования, но **не вносятся** в `entries` и не требуют записи «почему не существующий».

## Внешние стандартные CLI/API (примеры)

`git`, `gh`, `ssh`, `scp`, `rsync`, `python`, `node`, `npm`, `npx`, `pnpm`, `dotnet`, `cargo`, `go`, `k3s`, `kubectl`, `helm`, `argocd`, `ansible`, `docker`, `podman`, `buildah`, `skopeo`, `curl`, `wget`, `Invoke-WebRequest`, `Invoke-RestMethod`, `psql`, `pg_dump/pg_restore`, `mongosh`, `redis-cli`, `sops`, `age`, `jq`, `yq`, `openssl`, `systemctl`, `journalctl`, `terraform/tofu`, `minikube/kind`, `kustomize`.

Это внешние стандартные инструменты, а не самодельные. В [сценариях PowerShell](SCENARIOS.md) они могут использоваться как зависимости, но не получают записей в `entries`.

Пример: `gh run watch` ждёт конкретный прогон, а `gh pr checks $PrNumber -R $Repo --watch` — проверки одного PR (положительный номер в указанном `OWNER/REPO`; код 8 означает ожидание). Второй приём в выборке встречался только у BE в XDiary, поэтому отдельно как общий сценарий пока не учтён.

## Граница с MCP

DSH-клиент MCP и имена `mcp__<server>__<tool>` — стандартный транспорт платформы. Если MCP-сервер (`dtf_registry`, `graphify_dtf_code`, `graphify_xdiary_code` и т.п.) создан/поддерживается ролями — в реестр вносится **сервер как самодельный инструмент** (`kind: mcp`), а не каждый клиентский вызов.

## Что внесено в реестр

В `entries` — только то, что сделали/поддерживают роли или проектные команды: проектные скрипты, плагин-компоненты, MCP-серверы, workflow, обёртки. Существующий реестр XDiary (`LoopMaker/TOOLS.md`, @LM, 20.11.2026) импортирован сюда (плагин, скрипты, workflow); инвентарь `XDiary/tools/README.md` (@DO, 05.11.2026) и манифест `XDiary/tools/.sources.json` использованы как источник правды для состава tools/ и копий.
