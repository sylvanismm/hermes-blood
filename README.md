# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports Hermes Agent's command line: chat, tools, memory, skills, sessions, a browser, scheduled jobs, a task board, chat apps and more.

    hermes setup           add or change a provider, its model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit
    hermes help            every other command

It can search the web and read pages, and asks before it opens a site for the first time in a session. Sites listed in `web_hosts` in `config.json`, such as `["docs.python.org"]`, open without asking, and are the only ones `hermes -q` can open. Searches need no key. `hermes config set search NAME` picks a service: brave, exa, tavily, firecrawl or perplexity with their key in the environment (`EXA_API_KEY` and so on), xai or openai with the key from setup, or `"searxng http://localhost:8888"`.

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

In a chat, a pasted block is one message, and a line that ends in `\` goes on in the next one. Instructions for a project come from the first of these it has: `.hermes.md`, `AGENTS.md`, `CLAUDE.md`, or Cursor rules.

## In a chat

It looks and works like the original command line: the gold banner with the tools and skills, a line per tool call, and at the bottom a place to type with the model, how full the chat is and the time under it. `/skin NAME` picks one of its nine color sets, and a terminal with a light background gets darker ones by itself (`HERMES_LIGHT=0` or `1` overrules that). With `NO_COLOR` set, or when the output goes to a file or another program, it's plain text.

- Type `/` for a menu of commands and `@` for files. Up and down bring back earlier messages, and the right arrow takes the grey suggestion.
- You can type during a reply. Enter stops it and goes on with your line, Tab sends the line afterwards. `/busy` changes what Enter does.
- Ctrl+C stops a reply, clears what is typed, and leaves when there's nothing of either.
- Ctrl+P finds a command or skill by a part of its name.
- Esc twice drops what is typed. On an empty line it goes back to an earlier question, to change it or to go on from there in a copy, like `/rewind`.
- The model names a new chat and guesses your next message, which Tab takes. Each is one more small request: `"auto_titles": false` and `"suggestions": "off"` in `config.json` stop them.
- Questions about permission are a list: arrows and Enter, or a number. Enter alone means "Allow once".

`hermes --tui` is the original's other interface: the chat takes the whole window and scrolls above the line you type in, with PgUp, PgDn and the mouse wheel. Hold Shift to mark text with the mouse. `"interface": "tui"` in `config.json` makes it the usual one, and `hermes --cli` is the way back.

`/pet list` shows small mascots from petdex.dev that react to what goes on above the prompt; `/pet NAME` puts one there and `/pet off` takes it away. `/hatch a tiny cyber fox` has your image model draw a new one, which takes about ten image requests and some minutes.

`/help` lists every command. Some to know:

- `/goal TEXT` works on something turn after turn until another look says it's done, 20 turns at most. `/loop 10m TASK` repeats a task in this chat, `/bg TASK` runs one beside it.
- `/plan`, `/review`, `/diff` and `/rollback` plan work, check it, show it and undo hermes's own edits.
- `/btw QUESTION` asks something outside the chat. `/moa QUESTION` first asks the models in `"advisors": [{"provider": "openai", "model": "MODEL"}]` in `config.json`, which see the chat so far.
- `/yolo` stops the questions in this chat, except about files that hold secrets, hermes's own folder and commands that can wreck the PC. It recognizes those by their usual names only, and Python scripts not at all.
- `/busy` says what a line typed during a reply does: `interrupt` it, `steer` it or `queue`.
- `/model`, `/fallback`, `/config` and most `hermes` commands work in a chat too.
- `/tools off NAME`, `/reasoning high` and `/personality NAME` are kept for later chats.

## Browser, Python, pictures and speech

- hermes drives your Chrome or Edge without a window, with a profile of its own. It asks for each new site, before it clicks or types on one, and before it opens a local HTML file. To log in to sites for it, run `hermes browser`. `"browser_window": true` in `config.json` shows the window. While hermes has the browser open, `hermes browser` and other chats can't use it.
- It can write Python scripts that call its tools. You see each script and are asked first; a script can do anything you can. Needs Python on the PATH.
- `/image-model MODEL PROVIDER` lets it make pictures, and `/voice-model whisper-1 openai` turns on `/voice`: speak, press Enter, and it's sent as your message. `/voice FILE` takes a recording. `/speak` reads replies aloud with Windows' voice, or with a service after `/speech-model`. The same picture tool changes pictures you already have.

Some groups of tools are off until you turn them on with `hermes tools enable NAME`; `hermes toolsets` lists all:

- `computer_use`: sees and uses the windows on your screen. It asks before each app and never touches consoles.
- `video`: makes, edits and watches videos, after `/video-model`. `x_search`: searches posts on X, with an xAI key. Both cost money with each call.
- `vault`: fills in logins saved with `hermes vault add HOST` without the model seeing them. Only your Windows account can open them.
- `discord`: reads and manages a Discord server, with a bot's token.

## Skills

    hermes skills                              what is installed, and what comes with hermes
    hermes skills install pdf                  one of those, or all
    hermes skills install OWNER/REPO/FOLDER    from GitHub, or a folder on this PC

43 skills come with hermes, in the `skills` folder next to `hermes.exe`, and 142 for special purposes in `optional-skills`: `hermes skills browse WORD` finds them, and they install by name too. Every installed one adds a line to what the model reads in each chat. Many use Python packages or programs they name themselves, and some have examples for Linux shells. A skill from elsewhere is shown before it's installed: it tells the model what to do, so take only what you trust.

`/learn` makes a skill of files, pages or the chat, `hermes bundles` groups some under one name, and `hermes curator` puts away those you don't use.

## Plugins

A plugin is a folder with a `plugin.json`, installed with `hermes plugins install FOLDER` or `OWNER/REPO/FOLDER`. It can add tools, hooks, commands, and skills in a `skills` folder:

    {
      "description": "Our wiki",
      "tools": [{ "name": "wiki", "description": "Search the wiki", "command": "python '{plugin}\\wiki.py'",
                  "parameters": { "type": "object", "properties": { "words": { "type": "string" } } } }],
      "commands": { "standup": "Sum up what changed in git since yesterday" }
    }

A tool's command is PowerShell and gets its arguments as JSON on the input. The original's Python plugins don't run here.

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
- `security_guidance`: `true` gives the model a note when code it wrote has something that often opens a security hole.
- `subagents`: how many run at once (3).
- `subagent_seconds`: how long each may take (900).

## The board, the API and editors

- `hermes kanban` keeps a board of tasks. Cards wait for each other, go to profiles of hermes that work on them by themselves, and come back for review. `hermes kanban help` lists the commands.
- `hermes serve` offers an OpenAI-style API at `http://127.0.0.1:8642/v1`, on this PC only, with the key from `serve_key.txt` in the data folder. `hermes webhook add NAME "TASK"` lets signed requests, such as GitHub's, start a task there. Both refuse whatever needs approval.
- `hermes acp` talks to editors with the Agent Client Protocol. In Zed's settings:

      "agent_servers": { "hermes": { "command": "C:\\hermes\\hermes.exe", "args": ["acp"] } }

## Profiles and backups

`hermes profile create work` makes a second hermes with its own settings, chats and memory; `hermes -p work` uses it. `hermes backup` writes the data folder to one file, `hermes import FILE` brings it back, and `hermes backup snapshot` keeps a copy of settings, keys, memory and jobs in it. A backup holds your API keys, so keep it to yourself.

## Models

`hermes setup` knows some thirty services by name and takes the URL of any OpenAI-compatible server. Anthropic's own API is used for Anthropic, and for any URL that ends in `/anthropic`; OpenAI's Responses API for OpenAI, xAI and Meta, and for any URL that ends in `/responses`. Run it again to add another provider; `/model PROVIDER MODEL` switches, also in the middle of a chat. Each key is kept in `api_keys.json` next to the address it was given for and only goes there. `HERMES_API_KEY` replaces the key of a provider that was set up without one.

`config.json` can name models to try when the current one fails (no credit, unknown model, refused key, or still busy after three retries). The names are those `/model` shows:

    "fallbacks": [{"provider": "anthropic", "model": "claude-sonnet-5-6"}]

`context_tokens` there is the model's context window. Setup fills it in when the server says what it is.

## Scheduled jobs

    hermes cron add "weekdays at 9am" "Read notes.md and list what is due today"
    hermes cron on

Jobs run in the folder they were added in; `hermes cron help` lists the rest, and in a chat it's `/cron`. `on` adds a task to Windows that looks for due jobs every minute while you're signed in; run it again if you move `hermes.exe`. A job gets a fresh chat without MCP servers and is refused whatever would need your approval, except `allow_commands` and `web_hosts`. `/cron allow ID` shows which commands and sites its last run was refused, and after your yes adds them to those lists for good. It may take `subagent_seconds`. Results are kept in the data folder, the newest 20 of each job, and the next chat says when there are new ones. Runs missed while the PC was off are made up for with one.

`hermes cron edit ID` changes a job. A job can use skills (`--skill NAME`), get another job's result (`--after ID`) or the output of a command (`--script "..."`), run without a model (`--only-script`), speak up only when something changed (`--monitor`) or stop after some runs (`--repeat N`). `hermes blueprint` has ready-made ones.

The chat a job was made in shows a small box above the prompt while the job runs, and how it ended. The box stands still while you type.

`hermes gateway` also sends each result to your chat app.

## Chat apps

`hermes gateway` sets up one at a time, or `hermes gateway set APP`; it says what each one needs.

- hermes can be answered in Telegram, Discord, Slack, Mattermost, Matrix, Signal (through signal-cli-rest-api) and iMessage (through BlueBubbles).
- It only sends to email, SMS (Twilio), ntfy, LINE, WhatsApp Cloud, and Discord, Slack, Teams and Google Chat webhooks. `hermes send TEXT` does it by hand.

`hermes gateway run` answers there, working in the folder you start it from, until Ctrl+C. It listens to one person in a private chat: whoever can write there commands this PC. What needs approval is asked there; answer yes, no or always. No answer in 10 minutes means no. Messages sent while it was off are dropped. Tokens are in `gateway.json` in the data folder, as plain text.

## MCP servers

Add them to `config.json` in the data folder. A project can't add any.

    "mcpServers": {
      "files": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\notes"], "trust": ["read_text_file"] },
      "web": { "url": "https://example.com/mcp", "headers": { "Authorization": "Bearer ${MY_TOKEN}" }, "timeout": 60 }
    }

Every call asks first, unless `trust` is `true` or lists that tool. `${NAME}` in `env` and `headers` is read from the environment. Programs run in the data folder unless `cwd` says otherwise, and get only basic variables plus `env`. `"disabled": true` turns a server off; `/mcp` shows them all. When servers and plugins bring more tools than fit, the model gets three tools to search and call them instead.

## Build and test

Needs Blood 0.0.21, LLVM and the Visual Studio C++ build tools.

    blood check
    blood test
    blood build hermes.main --release -o hermes.exe
    python tests/e2e.py    # drives hermes.exe against a fake model server
    python tests/e2e.py cron_windows    # adds a real Windows task for a minute

## Licences

The files in `skills` and `optional-skills` are from Hermes Agent by Nous Research (MIT, `skills/LICENSE`), changed where they named tools hermes doesn't have. Some name other authors and carry their own licence file. The checks behind `security_guidance` follow Anthropic's security-guidance plugin (Apache 2.0), as the original's do.
