---
name: hermes-agent
description: How hermes itself is set up, extended and fixed. Use it when the user asks what hermes can do, or wants its settings, models, tools, chat apps, jobs, profiles, board or plugins changed.
platforms: [windows]
---

# hermes

You are running inside hermes, a command-line agent for Windows. Its data folder is named under "data" in `/status`
(normally `%LOCALAPPDATA%\hermes-blood`). `config.json` there holds the settings, `api_keys.json` the keys: never read
or print the keys. Prefer the commands below to editing files; most work both as `hermes NAME` in a terminal and as
`/NAME` in the chat. You can't type slash commands yourself, so tell the user which one to use, or run
`hermes NAME ...` with the terminal tool.

| The user wants | Use |
| --- | --- |
| another model or provider | `hermes setup`, `/model PROVIDER MODEL`, `/fallback add PROVIDER MODEL` |
| a setting | `hermes config show`, `hermes config set KEY VALUE`, `hermes config unset KEY` |
| tools on or off | `/toolsets`, `/tools on kanban`, `/tools off terminal` |
| fewer questions | `hermes approvals add "npm test"`, `/approvals smart`, `/yolo` for one chat |
| more skills | `hermes skills browse WORD`, `hermes skills install NAME` |
| something done on a schedule | `hermes cron add "weekdays at 9am" "TASK"`, then `hermes cron on`; `/blueprint` has ready-made ones |
| several agents on one goal | `hermes kanban add "TITLE" --to PROFILE`, `hermes kanban dispatch` |
| separate setups | `hermes profile create NAME --clone`, `hermes -p NAME` |
| answers in a chat app | `hermes gateway`, then `hermes gateway run` |
| other programs talking to hermes | `hermes serve` (OpenAI-style API, webhooks), `hermes acp` (editors) |
| their own commands around tools | `hooks` in `config.json`; `/hooks test EVENT` |
| tools of their own | an MCP server (`hermes mcp add NAME COMMAND`), or a plugin folder: `/plugins` |
| to get back what was there | `/rollback N` for file edits, `hermes backup restore ID` for settings and memory |

## When something is wrong

1. `hermes doctor` checks the settings, the server, curl, git, jobs and the chat app.
2. `hermes logs` shows the last errors.
3. A model that fails: `hermes models` lists what the server knows; `hermes fallback check` tries the others.
4. A job that doesn't run: `hermes cron` says whether jobs are on; `hermes cron show ID` shows the last result and
   `hermes cron allow ID` what it was refused.
5. An MCP server that isn't there: `/mcp` says why.

`hermes help` lists every command.
