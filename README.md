# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports the core of Hermes Agent: chat, tools, memory, skills, sessions, a browser, scheduled jobs and more.

    hermes setup           add or change a provider, its model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit

It can search the web and read pages, and asks before it opens a site for the first time in a session. Sites listed in `web_hosts` in `config.json`, such as `["docs.python.org"]`, open without asking, and are the only ones `hermes -q` can open. Searches need no key; set `BRAVE_SEARCH_API_KEY` to use Brave.

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

In a chat, a pasted block is one message, and a line that ends in `\` goes on in the next one. Instructions for a project come from the first of these it has: `.hermes.md`, `AGENTS.md`, `CLAUDE.md`, or Cursor rules.

## In a chat

The screen looks like the original Hermes command line, in red and white: the banner, a status line with how full the chat is, a row per tool, and bars around messages. In a window under 80 columns the banner is one line. With `NO_COLOR` set, or when the output goes to a file or another program, it's plain text.

`/help` lists every command. Some to know:

- `/goal TEXT` works on something turn after turn until another look says it's done, 20 turns at most. `/loop 10m TASK` repeats a task in this chat, `/bg TASK` runs one beside it.
- `/plan`, `/review`, `/diff` and `/rollback` plan work, check it, show it and undo hermes's own edits.
- `/btw QUESTION` asks something outside the chat. `/moa QUESTION` first asks the models in `"advisors": [{"provider": "openai", "model": "MODEL"}]` in `config.json`, which see the chat so far.
- `/yolo` stops the questions in this chat, except about files that hold secrets, hermes's own folder and commands that can wreck the PC. It recognizes those by their usual names only, and Python scripts not at all.
- `/tools off NAME`, `/reasoning high` and `/personality NAME` are kept for later chats.

## Browser, Python, pictures and speech

- hermes drives your Chrome or Edge without a window, with a profile of its own. It asks for each new site, before it clicks or types on one, and before it opens a local HTML file. To log in to sites for it, run `hermes browser`. `"browser_window": true` in `config.json` shows the window. While hermes has the browser open, `hermes browser` and other chats can't use it.
- It can write Python scripts that call its tools. You see each script and are asked first; a script can do anything you can. Needs Python on the PATH.
- `/image-model MODEL PROVIDER` lets it make pictures, and `/voice-model whisper-1 openai` turns on `/voice`: speak, press Enter, and it's sent as your message. `/voice FILE` takes a recording. `/speak` reads replies aloud with Windows' voice.

## Skills

    hermes skills                              what is installed, and what comes with hermes
    hermes skills install pdf                  one of those, or all
    hermes skills install OWNER/REPO/FOLDER    from GitHub, or a folder on this PC

34 skills of the original come with hermes, in the `skills` folder next to `hermes.exe`. Every installed one adds a line to what the model reads in each chat. Many use Python packages or programs they name themselves, and some have examples for Linux shells. A skill from elsewhere is shown before it's installed: it tells the model what to do, so take only what you trust.

## Hooks

Your own PowerShell commands around tool calls and turns, in `config.json`, in the original's format:

    "hooks": {
      "pre_tool_call": [{ "matcher": "write_file|patch", "command": "python check.py", "timeout": 60 }],
      "post_llm_call": [{ "command": "python log.py" }]
    }

A hook gets JSON on its input (`tool_name`, `tool_input`, `session_id`, `cwd`, `extra`). `pre_tool_call` stops the call with exit code 2 or `{"decision": "block", "reason": "..."}`; `pre_llm_call` adds to the question with `{"context": "..."}`. The other event is `post_tool_call`. A hook that fails or takes too long is reported and stops nothing.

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

`hermes gateway` also sends each result to a Discord or Slack webhook or through a Telegram bot. The webhook or token is in `gateway.json` in the data folder, as plain text.

## Telegram

`hermes gateway run` answers in the Telegram chat set up with `hermes gateway`, working in the folder you start it from, until Ctrl+C. It must be a private chat with your bot: whoever can write there commands this PC. What needs approval is asked there; answer yes, no or always. No answer in 10 minutes means no. Messages sent while it was off are dropped. Discord and Slack only get results.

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

## Licences

The files in `skills` are from Hermes Agent by Nous Research (MIT, `skills/LICENSE`), changed where they named tools hermes doesn't have. Some name other authors and carry their own licence file.
