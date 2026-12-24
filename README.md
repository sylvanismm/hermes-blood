# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports the core of Hermes Agent: chat, tools, memory, skills and sessions.

    hermes setup           add or change a provider, its model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit

It can search the web and read pages, and asks before it opens a site for the first time in a session. Sites listed in `web_hosts` in `config.json`, such as `["docs.python.org"]`, open without asking, and are the only ones `hermes -q` can open. Searches need no key; set `BRAVE_SEARCH_API_KEY` to use Brave.

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

In a chat, a pasted block is one message, and a line that ends in `\` goes on in the next one. Instructions for a project come from the first of these it has: `.hermes.md`, `AGENTS.md`, `CLAUDE.md`, or Cursor rules.

## Commands, jobs and subagents

- `cd` and `$env:` changes carry over from one command to the next, until `/new`. Commands that run without asking never get changed variables.
- At a prompt, `a` allows that exact command, or reading or writing in the folder shown, until `/new`. It isn't offered for files that hold secrets, `.git` or hermes's own folder.
- Background commands and subagents end when hermes does, even if its window is closed or it crashes.

Settings to add by hand in `config.json`:

- `allow_commands`: commands that run without asking, also with `-q` and in subagents: `["npm test", "cargo build *"]`. Everything must match; `*` stands for plain arguments, never for `;`, `|`, `$`, quotes or a new line. It also matches any option of that program, so don't use it for programs that can run others. Not used while a command has changed variables.
- `subagents`: how many run at once (3).
- `subagent_seconds`: how long each may take (900).

## Models

`hermes setup` knows some thirty services by name and takes the URL of any OpenAI-compatible server. Anthropic's own API is used for Anthropic, and for any URL that ends in `/anthropic`. Run it again to add another provider; `/model PROVIDER MODEL` switches, also in the middle of a chat. Each key is kept in `api_keys.json` next to the address it was given for and only goes there. `HERMES_API_KEY` replaces the key of a provider that was set up without one.

`config.json` can name models to try when the current one fails (no credit, unknown model, refused key, or still busy after three retries). The names are those `/model` shows:

    "fallbacks": [{"provider": "anthropic", "model": "claude-sonnet-5-6"}]

`context_tokens` there is the model's context window. Setup fills it in when the server says what it is.

## Scheduled jobs

    hermes cron add "weekdays at 9am" "Read notes.md and list what is due today"
    hermes cron on

Jobs run in the folder they were added in; `hermes cron help` lists the rest, and in a chat it's `/cron`. `on` adds a task to Windows that looks for due jobs every minute while you're signed in; run it again if you move `hermes.exe`. A job gets a fresh chat without MCP servers and is refused whatever would need your approval, except `allow_commands` and `web_hosts`. `/cron allow ID` shows which commands and sites its last run was refused, and after your yes adds them to those lists for good. It may take `subagent_seconds`. Results are kept in the data folder, the newest 20 of each job, and the next chat says when there are new ones. Runs missed while the PC was off are made up for with one.

The chat a job was made in shows a small box above the prompt while the job runs, and how it ended. The box stands still while you type.

`hermes gateway` also sends each result to a Discord or Slack webhook or through a Telegram bot. It only sends: nothing written there reaches hermes. The webhook or token is in `gateway.json` in the data folder, as plain text.

## MCP servers

Add them to `config.json` in the data folder. A project can't add any.

    "mcpServers": {
      "files": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\notes"], "trust": ["read_text_file"] },
      "web": { "url": "https://example.com/mcp", "headers": { "Authorization": "Bearer ${MY_TOKEN}" }, "timeout": 60 }
    }

Every call asks first, unless `trust` is `true` or lists that tool. `${NAME}` in `env` and `headers` is read from the environment. Programs run in the data folder unless `cwd` says otherwise, and get only basic variables plus `env`. `"disabled": true` turns a server off; `/mcp` shows them all.

## Build and test

Needs Blood 0.0.21, LLVM and the Visual Studio C++ build tools.

    blood check
    blood test
    blood build hermes.main --release -o hermes.exe
    python tests/e2e.py    # drives hermes.exe against a fake model server
    python tests/e2e.py cron_windows    # adds a real Windows task for a minute
