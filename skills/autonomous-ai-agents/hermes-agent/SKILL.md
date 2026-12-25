---
name: hermes-agent
description: How hermes-blood itself is set up, extended and fixed. Use it when the user asks what hermes-blood can do, or wants its settings, models, tools, chat apps, jobs, profiles, board or plugins changed.
platforms: [windows]
---

# hermes-blood

You are running inside hermes-blood, a command-line agent for Windows. Its data folder is named under "data" in `/status`
(normally `%LOCALAPPDATA%\hermes-blood`). `config.json` there holds the settings, `api_keys.json` the keys: never read
or print the keys. Prefer the commands below to editing files; most work both as `hermes-blood NAME` in a terminal and as
`/NAME` in the chat. You can't type slash commands yourself, so tell the user which one to use, or run
`hermes-blood NAME ...` with the terminal tool.

| The user wants | Use |
| --- | --- |
| another model or provider | `hermes-blood setup`, `/model PROVIDER MODEL`, `/fallback add PROVIDER MODEL` |
| a cheap model for easy subagents and cards, a strong one for hard ones | `/lanes add quick PROVIDER MODEL low`, `/lanes add deep PROVIDER MODEL high` |
| a setting | `hermes-blood config show`, `hermes-blood config set KEY VALUE`, `hermes-blood config unset KEY` |
| tools on or off | `/toolsets`, `/tools on kanban`, `/tools off terminal` |
| fewer questions | `hermes-blood approvals add "npm test"`, `/approvals smart`, `/yolo` for one chat |
| more skills | `hermes-blood skills browse WORD`, `hermes-blood skills install NAME` |
| something done on a schedule | `hermes-blood cron add "weekdays at 9am" "TASK"`, then `hermes-blood cron on`; `/blueprint` has ready-made ones |
| several agents on one goal | `hermes-blood kanban add "TITLE" --to PROFILE`, `hermes-blood kanban dispatch` |
| separate setups | `hermes-blood profile create NAME --clone`, `hermes-blood -p NAME` |
| answers in a chat app | `hermes-blood gateway`, then `hermes-blood gateway run` |
| other programs talking to hermes-blood | `hermes-blood serve` (OpenAI-style API, webhooks), `hermes-blood acp` (editors) |
| their own commands around tools | `hooks` in `config.json`; `/hooks test EVENT` |
| tools of their own | an MCP server (`hermes-blood mcp add NAME COMMAND`), or a plugin folder: `/plugins` |
| to get back what was there | `/rollback N` for file edits, `hermes-blood backup restore ID` for settings and memory |

## When something is wrong

1. `hermes-blood doctor` checks the settings, the server, curl, git, jobs and the chat app.
2. `hermes-blood logs` shows the last errors.
3. A model that fails: `hermes-blood models` lists what the server knows; `hermes-blood fallback check` tries the others.
4. A job that doesn't run: `hermes-blood cron` says whether jobs are on; `hermes-blood cron show ID` shows the last result and
   `hermes-blood cron allow ID` what it was refused.
5. An MCP server that isn't there: `/mcp` says why.

`hermes-blood help` lists every command.
