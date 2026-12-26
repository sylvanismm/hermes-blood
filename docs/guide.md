# The full guide

Everything Hermes Blood can do, in detail. New here? Start with the [README](../README.md).

- [Where it works, and the web](#where-it-works-and-the-web)
- [In a chat](#in-a-chat)
- [Browser, Python, pictures and speech](#browser-python-pictures-and-speech)
- [Skills](#skills)
- [Plugins](#plugins)
- [Hooks](#hooks)
- [Commands, jobs and subagents](#commands-jobs-and-subagents)
- [The board, the API and editors](#the-board-the-api-and-editors)
- [Profiles and backups](#profiles-and-backups)
- [Models](#models)
- [Scheduled jobs](#scheduled-jobs)
- [Chat apps](#chat-apps)
- [Isolated runs](#isolated-runs)
- [Other agents](#other-agents)
- [MCP servers](#mcp-servers)
- [If something goes wrong](#if-something-goes-wrong)

## Where it works, and the web

It can search the web and read pages, and asks before it opens a site for the first time in a session. Sites listed in `web_hosts` in `config.json`, such as `["docs.python.org"]`, open without asking, and are the only ones `hermes-blood -q` can open. Searches need no key. `hermes-blood config set search NAME` picks a service: brave, exa, tavily, firecrawl or perplexity with their key in the environment (`EXA_API_KEY` and so on), xai or openai with the key from setup, or `"searxng http://localhost:8888"`.

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

In a chat, a pasted block is one message, and a line that ends in `\` goes on in the next one. Instructions for a project come from the first of these it has: `.hermes.md`, `AGENTS.md`, `CLAUDE.md`, or Cursor rules.

## In a chat

The screen is kept quiet: white and grey text with one red, a line per tool call, and at the bottom of the window one place to type, with the agent, the model, how full the chat is and the folder under it. Amber means it waits for your permission. It works like the original command line, and `/skin gold` brings back its colors. `/skin NAME` picks one of ten color sets, `/skin new NAME` makes a file with one of your own, and a terminal with a light background gets darker ones by itself (`HERMES_LIGHT=0` or `1` overrules that). With `NO_COLOR` set, or when the output goes to a file or another program, it's plain text.

- Type `/` for a menu of all commands and `@` for files: the arrows go through it, Tab takes the lit row, and Enter runs a lit command. Without a menu, up and down bring back earlier messages, and the right arrow takes the grey suggestion.
- You can type during a reply. Enter stops it and goes on with your line, Tab sends the line afterwards. `/busy` changes what Enter does. What waits stands above the line: the up arrow brings it back to change it, Enter twice sends the first one now. Commands that leave the reply alone, such as `/usage` or `!ls`, run at once.
- Ctrl+C or Esc twice stops a reply; Ctrl+C also clears what is typed, and leaves when there's nothing of either.
- Ctrl+P finds a command or skill by a part of its name, and Ctrl+R a message you typed before. Ctrl+Z takes typing back and Ctrl+Y brings it again. Ctrl+O switches the model, Shift+Tab turns the questions about risky commands off and on, and Ctrl+G opens the line in your editor. A paste never sends itself. A long paste stands in the line as `[Pasted #1: 40 lines]` and is sent in full.
- Esc twice drops what is typed. On an empty line it goes back to an earlier question, to change it or to go on from there in a copy, like `/rewind`.
- `/new`, `/clear` and `/undo` ask before they take something away; `/new now` doesn't, and "Always" stops the question.
- Longer thinking is folded: Alt+T or a click opens it in the full window, `/reasoning full` always shows all of it, `/reasoning hide` none.
- The model names a new chat and guesses your next message, which Tab takes. Each is one more small request: `"auto_titles": false` and `"suggestions": "off"` in `config.json` stop them.
- Questions about permission are a list: arrows and Enter, or a number. Enter alone means "Allow once". `▲` marks the commands known to be dangerous and says why, such as `git push --force`. No mark doesn't mean safe. The last choice says no and lets you write what to do instead.
- `/resume` and `/model` open a list: arrows and Enter pick, typing narrows it down. `/model` shows the models of every saved provider, with the context window of each, and asks next how long the model thinks. `/model NAME --session` is for this chat only, `--once` for the next message. A chat you open again goes on in its folder and with its model.
- `/skills` and `/plugins` are lists too: Enter adds a skill that comes with Hermes Blood, or uses, shows or puts away one you have, and turns a plugin on or off. `/journey` lists what was learned.
- Ctrl+X lists the chats at work. `/bg TASK` starts one beside this one, and once it's done Enter opens it to go on there. What it needs a yes for is asked here.
- In the full window (`--tui`), drag with the mouse to mark text, or double-click a word: letting go copies it, a right click pastes. `/mouse off` leaves the mouse to the terminal.
- Ctrl+S sets the line aside and brings one back, Alt+P unfolds a long paste, and `{!git log -3}` in a message is replaced by what the command prints. `@` also finds files by a part of their name. A picture you drop on the window or paste with Alt+V goes with the message, and is shown in the chat; `"pictures": false` in `config.json` stops the showing.
- `/voice on` and Ctrl+B: speak, and it's sent when you pause. After the reply it listens again, until you say "stop", press Ctrl+C or say nothing three times. It needs `/voice-model`. `/voice tts` reads replies aloud.
- `/statusbar fields` lists the figures the status line can show, such as cost, speed and time. `/verbose focus` only counts tool calls.
- What `/status`, `/context`, `/usage`, `/config`, `/help`, `/tools` and other commands show stands on the box until you type or press Esc. The up and down arrows scroll it; the left and right ones go from status to context, usage and settings.
- `/session` or `/resume` lists a new chat, this one and the earlier ones by day. Enter opens one, typing narrows the list, and Del pressed twice deletes one for good.
- The todos of a longer task hang under the row that says what goes on, and stand above the line in between. Ctrl+T folds them, `/todos` shows them all. A goal or loop has a row of its own there: the turn it's at, or that it's paused. While subagents run, each has a row there with its time, the tokens in its context, the lines it added and removed, and what it does now. A click on one, or the down arrow and Enter, opens its own window: what it thinks, the tools it uses, its edits as a diff, and what it says. There the arrows scroll and go to the other agents, x twice stops it, s tells it something, and Esc closes it. In the rows, p holds back those that haven't begun. `/replay` opens the agents of an earlier turn again. While agents run, marking text needs Shift. The wheel scrolls the terminal from its second notch on, and for some seconds after it, or until you press a key, clicks don't reach the agents. `/todos` prints the whole plan, also during a reply. `/agents` shows the same for `/bg` tasks and background commands.
- The terminal rings when a turn of more than 10 seconds ends and when you're asked for permission, and Windows Terminal shows progress in the taskbar. `/alerts off` stops both, and `/alerts text` adds a note on the desktop where the terminal can show one. F7 folds the running programs.

`hermes-blood --tui` is the other interface: the chat takes the whole window and scrolls above the line you type in, with PgUp, PgDn and the mouse wheel. `"interface": "tui"` in `config.json` makes it the usual one, and `hermes-blood --cli` is the way back.

`/pet list` shows small mascots from petdex.dev that react to what goes on above the prompt; `/pet NAME` puts one there and `/pet off` takes it away. `/hatch a tiny cyber fox` has your image model draw a new one, which takes about ten image requests and some minutes.

`/help` lists every command. Some to know:

- `/goal TEXT` works on something turn after turn until another look says it's done, 20 turns at most. `/loop 10m TASK` repeats a task in this chat, which stays free in between: `--times 5` or `--until "the build is green"` end it, without a time it finds its own pace, and `/loop pause`, `resume` and `stop` steer it. It ends with the window; `/cron` jobs don't.
- `/agents TEXT` has the model split a task among subagents, look after them in this chat and check the result. Use it for quick work, and `/flow` when steps depend on each other or a command should decide at the end. `/agents` alone shows the ones at work.
- `/flow TEXT` splits a goal into steps for several agents. You see the plan as a tree, with the files each step may write and the command that decides at the end, and say yes once; "Deny, and say what to do instead" gets you another plan.
  - Steps that don't wait for each other run side by side. A plan where two of those write the same files is refused, and each step can only write its own files with the file tools. Commands you have allowed to run aren't held to that.
  - At the end Hermes Blood runs the check itself: what the agents say doesn't count. If it fails, an agent gets the output and repairs, twice at most. With `/goal gate` set, that command is the check.
  - What an agent needs a yes for is asked here, with its name. `allow_commands` lets them run tests without asking.
  - Ctrl+C stops, x twice stops one step. `/flow` shows where it stands, `/flow resume` goes on, also in a new window, and `/flow clear` drops it. The steps are cards on the board: `/board show ID`, `/board log ID`. Edits made by the agents aren't covered by `/rollback`, so commit first.
- `/goal gate "npm test"` gives the goal a check of its own: it only counts as reached once that command succeeds, and what failed goes back to the model, which is asked for another approach each time. A command you name here runs without asking. After four failures, or three turns that bring nothing new, the goal pauses. It's kept with the chat: `/goal resume` goes on after a restart.
- `/plan`, `/review`, `/diff` and `/rollback` plan work, check it, show it and undo Hermes Blood's own edits. `/diff session` shows only those, `/rollback diff 2` the newest two, and `/rollback 2 FILE` undoes them in one file.
- `hermes-blood -w NAME` works in a git worktree with a branch of its own. When you leave, one with nothing new goes away; for the others you choose: keep it, archive and remove it (`hermes-blood worktree restore NAME` brings it back), or lose it. Files git ignores aren't archived.
- `/btw QUESTION` asks something outside the chat. `/moa QUESTION` first asks the models in `"advisors": [{"provider": "openai", "model": "MODEL"}]` in `config.json`, which see the chat so far.
- `/yolo` stops the questions in this chat, except about files that hold secrets, Hermes Blood's own folder and commands or scripts that can wreck the PC. It recognizes those by their usual names only, so it can miss some: use it for work you could lose.
- `/busy` says what a line typed during a reply does: `interrupt` it, `steer` it or `queue`.
- `/model`, `/fallback`, `/config` and most `hermes-blood` commands work in a chat too.
- `/tools off NAME`, `/reasoning high` and `/personality NAME` are kept for later chats.

## Browser, Python, pictures and speech

- Hermes Blood drives your Chrome or Edge without a window, with a profile of its own. It asks for each new site, before it clicks or types on one, and before it opens a local HTML file. To log in to sites for it, run `hermes-blood browser`. `"browser_window": true` in `config.json` shows the window. While Hermes Blood has the browser open, `hermes-blood browser` and other chats can't use it.
- It reads Jupyter notebooks cell by cell and changes one without touching the others.
- It can write Python scripts that call its tools. You see each script and are asked first; a script can do anything you can. Needs Python on the PATH.
- `/image-model MODEL PROVIDER` lets it make pictures, and `/voice-model whisper-1 openai` turns on `/voice`: speak, press Enter, and it's sent as your message. `/voice FILE` takes a recording. `/speak` reads replies aloud with Windows' voice, or with a service after `/speech-model`. The same picture tool changes pictures you already have.

Some groups of tools are off until you turn them on with `hermes-blood tools enable NAME`; `hermes-blood toolsets` lists all:

- `computer_use`: sees and uses the windows on your screen. It asks before each app and never touches consoles.
- `video`: makes, edits and watches videos, after `/video-model`. `x_search`: searches posts on X, with an xAI key. Both cost money with each call.
- `vault`: fills in logins saved with `hermes-blood vault add HOST` without the model seeing them. Only your Windows account can open them.
- `discord`: reads and manages a Discord server, with a bot's token.

## Skills

    hermes-blood skills                              what is installed, and what comes with hermes-blood
    hermes-blood skills install pdf                  one of those, or all
    hermes-blood skills install OWNER/REPO/FOLDER    from GitHub, or a folder on this PC

43 skills come with Hermes Blood, in the `skills` folder next to `hermes-blood.exe`, and 157 for special purposes in `optional-skills`: `hermes-blood skills browse WORD` finds them, and they install by name too. Every installed one adds a line to what the model reads in each chat. Many use Python packages or programs they name themselves, and some have examples for Linux shells. A skill from elsewhere is shown before it's installed: it tells the model what to do, so take only what you trust.

`/learn` makes a skill of files, pages or the chat, `hermes-blood bundles` groups some under one name, and `hermes-blood curator` puts away those you don't use.

## Plugins

A plugin is a folder with a `plugin.json`, installed with `hermes-blood plugins install FOLDER` or `OWNER/REPO/FOLDER`. It can add tools, hooks, commands, and skills in a `skills` folder:

    {
      "description": "Our wiki",
      "tools": [{ "name": "wiki", "description": "Search the wiki", "command": "python '{plugin}\\wiki.py'",
                  "parameters": { "type": "object", "properties": { "words": { "type": "string" } } } }],
      "commands": { "standup": "Sum up what changed in git since yesterday" }
    }

A tool's command is PowerShell and gets its arguments as JSON on the input. Python plugins don't run here.

## Hooks

Your own PowerShell commands around tool calls and turns, in `config.json`:

    "hooks": {
      "pre_tool_call": [{ "matcher": "write_file|patch", "command": "python check.py", "timeout": 60 }],
      "post_llm_call": [{ "command": "python log.py" }]
    }

A hook gets JSON on its input (`tool_name`, `tool_input`, `session_id`, `cwd`, `extra`). `pre_tool_call` stops the call with exit code 2 or `{"decision": "block", "reason": "..."}`; `pre_llm_call` adds to the question with `{"context": "..."}`. The other event is `post_tool_call`. A hook that fails or takes too long is reported and stops nothing.

## Commands, jobs and subagents

- `cd` and `$env:` changes carry over from one command to the next, until `/new`. Commands that run without asking never get changed variables.
- At a prompt, `a` allows that exact command, or reading or writing in the folder shown, until `/new`. It isn't offered for files that hold secrets, `.git` or Hermes Blood's own folder.
- Commands and scripts don't get variables that look like keys or tokens. Name the ones they need in `env_passthrough`.
- Background commands and subagents end when Hermes Blood does, even if its window is closed or it crashes. The chat is saved before each step, so `hermes-blood -c` goes on from there.

- The model can have a background command or subagent call it back: when it ends, or prints a line that matches. That starts a turn by itself while you aren't typing, 20 in a row at most, and each costs a request. `/stop` ends them all.
- For a large or unclear task the model can plan first. Until you agree to the plan, it can only look, and the status line says "planning".
- `lsp` asks language servers where code is defined and used, what calls it and what is wrong with it. It works with the ones you have installed: `rust-analyzer`, `typescript-language-server`, `pyright`, `gopls`, `clangd` and Blood's own. You're asked before one starts, since it may run the project's build scripts.
- `notify` shows a Windows notification when long work is done or needs you. `/tools off notify` stops that, and works for every other tool too.

Settings to add by hand in `config.json`:

- `allow_commands`: commands that run without asking, also with `-q` and in subagents: `["npm test", "cargo build *"]`. Everything must match; `*` stands for plain arguments, never for `;`, `|`, `$`, quotes or a new line. It also matches any option of that program, so don't use it for programs that can run others. Not used while a command has changed variables.
- `env_passthrough`: variables that look like keys but that commands may have: `["GH_TOKEN", "NPM_TOKEN"]`.
- `security_guidance`: `true` gives the model a note when code it wrote has something that often opens a security hole.
- `guards`: small checks on the model's own work, on unless this is `false`. It is told when the same call keeps giving the same result, when an edit leaves a JSON, Python or JavaScript file that doesn't parse, and when it says "done" though the last test run failed (English replies only). A call that has failed five times in the same way isn't run again in that turn.
- `subagents`: how many run at once (3). It counts for the steps of `/flow` and for cards on the board too.
- `subagent_seconds`: how long each may take (900).

## The board, the API and editors

- `hermes-blood board` keeps a board of tasks. Cards wait for each other, go to profiles of Hermes Blood that work on them by themselves, and come back for review. Several are worked on at once, as many as `subagents` says, but never two in the same folder (`--worktree` gives each its own copy). After three rounds of review a card waits for a person. `hermes-blood board help` lists the commands. The old names `kanban` and `/dag` still work.
- `hermes-blood serve` offers an OpenAI-style API at `http://127.0.0.1:8642/v1`, on this PC only, with the key from `serve_key.txt` in the data folder. `hermes-blood webhook add NAME "TASK"` lets signed requests, such as GitHub's, start a task there. Both refuse whatever needs approval.
- `hermes-blood acp` talks to editors with the Agent Client Protocol. In Zed's settings:

      "agent_servers": { "hermes-blood": { "command": "C:\\hermes-blood\\hermes-blood.exe", "args": ["acp"] } }

## Profiles and backups

`hermes-blood profile create work` makes a second Hermes Blood with its own settings, chats and memory; `hermes-blood -p work` uses it. `hermes-blood backup` writes the data folder to one file, `hermes-blood import FILE` brings it back, and `hermes-blood backup snapshot` keeps a copy of settings, keys, memory and jobs in it. A backup holds your API keys, so keep it to yourself.

## Models

`hermes-blood setup` knows some thirty services by name and takes the URL of any OpenAI-compatible server. Anthropic's own API is used for Anthropic, and for any URL that ends in `/anthropic`; OpenAI's Responses API for OpenAI, xAI and Meta, and for any URL that ends in `/responses`. Run it again to add another provider; `/model PROVIDER MODEL` switches, also in the middle of a chat. Each key is kept in `api_keys.json` next to the address it was given for and only goes there. `HERMES_API_KEY` replaces the key of a provider that was set up without one.

`config.json` can name models to try when the current one fails (no credit, unknown model, refused key, or still busy after three retries). The names are those `/model` shows:

    "fallbacks": [{"provider": "anthropic", "model": "claude-sonnet-5-6"}]

`context_tokens` there is the model's context window. Setup, `/model` and the first message to a new model fill it in: from the server, or else from the public list at models.dev, which is fetched at most once a day and gets nothing but that request. A number you set yourself stays until you switch models. Servers nearby are only asked themselves.

After "too many requests" the chosen model is left alone for as long as its service asks, or for a minute that doubles each time, and the fallbacks take over until then. `/model NAME` tries it again right away.

**Lanes** are names for models, so that easy work goes to a cheap one and hard work to a strong one. Subagents and cards on the board can take a lane; without any, they use the chat's model.

    hermes-blood lanes add quick openrouter MODEL low      the effort is optional
    hermes-blood lanes add deep anthropic MODEL high       a second one for a lane is its fallback
    hermes-blood lanes check                               whether each service still lists its model
    hermes-blood board add "Fix the typo" --lane quick

**Models on this PC**: setup looks for Ollama, LM Studio, llama.cpp and vLLM and lists what they offer. Before the first message Hermes Blood asks such a server how much of a chat it really takes, uses that number, and warns when it is too small: Ollama often gives 4,096 tokens, and cuts off the rest without a word. Some of these models write their tool calls into the answer as plain text; those are recognized and run like any other call, with the same questions. `"repair_calls": "off"` in `config.json` stops that, `"always"` does it for servers elsewhere too.

## Scheduled jobs

    hermes-blood cron add "weekdays at 9am" "Read notes.md and list what is due today"
    hermes-blood cron on

Jobs run in the folder they were added in; `hermes-blood cron help` lists the rest, and in a chat it's `/cron`. `on` adds a task to Windows that looks for due jobs every minute while you're signed in; run it again if you move `hermes-blood.exe`. A job gets a fresh chat without MCP servers and is refused whatever would need your approval, except `allow_commands` and `web_hosts`. `/cron allow ID` shows which commands and sites its last run was refused, and after your yes adds them to those lists for good. It may take `subagent_seconds`. Results are kept in the data folder, the newest 20 of each job, and the next chat says when there are new ones. Runs missed while the PC was off are made up for with one.

`hermes-blood cron edit ID` changes a job. A job can use skills (`--skill NAME`), get another job's result (`--after ID`) or the output of a command (`--script "..."`), run without a model (`--only-script`), speak up only when something changed (`--monitor`) or stop after some runs (`--repeat N`). `hermes-blood blueprint` has ready-made ones.

The chat a job was made in shows a small box above the prompt while the job runs, and how it ended. The box stands still while you type.

With a chat app set up, each result is sent there too.

## Chat apps

`hermes-blood gateway set APP` sets one up and says what it needs; `hermes-blood gateway` alone takes a webhook address or a Telegram token. Set up as many as you like. Results of scheduled jobs go to the one you chose with `hermes-blood gateway home APP`, or else to the newest; `hermes-blood gateway off APP` forgets one.

`hermes-blood gateway run` answers in all of them, or in one with `run APP`, working in the folder you start it from, until Ctrl+C.

| Kind | Apps |
|---|---|
| Asks the app for news, nothing else needed | Telegram, Discord, Slack, Mattermost, Matrix, SMS (Twilio), ntfy, email, IRC, Google Chat bot |
| Needs a program beside it | Signal (signal-cli-rest-api), iMessage (BlueBubbles on a Mac, or Photon without one), WhatsApp phone, SimpleX, Buzz, Raft |
| Calls you through a tunnel | WhatsApp Cloud, LINE, Teams bot |
| Only receives | Webhooks of Discord, Slack, Teams and Google Chat |

- **One person only.** It listens to the account you name, in a private chat. Whoever can write there commands this PC, so protect that account.
- **Permission is asked there.** Answer yes, no or always. No answer in 10 minutes means no.
- Messages sent while it was off are dropped. Tokens are in `gateway.json` in the data folder, as plain text.
- **SMS** senders can be forged. Nothing protects you there but that nobody knows both numbers.
- **ntfy** has no accounts by default: whoever knows the second topic's name commands this PC.
- **Email** is read only when your own mail server says the sender is real, and only plain answers above the quoted letter count.
- **WhatsApp phone** links like WhatsApp Web and lets you write to yourself. WhatsApp doesn't support it and could block the account. It and Photon need Node.js, and install their packages the first time.
- **Raft** says only that there is news. Hermes Blood then reads and answers with the `raft` program: `hermes-blood approvals add "raft *"`.

For the apps that call you, Hermes Blood opens a door on this PC only, and a tunnel such as `cloudflared tunnel --url http://127.0.0.1:PORT` makes it reachable. Enter the tunnel's address with the path at the service. Every call must carry the service's own signature.

| App | Port | Path |
|---|---|---|
| Teams bot | 3978 | `/api/messages` |
| WhatsApp Cloud | 8090 | `/whatsapp/webhook` |
| LINE | 8646 | `/line/webhook` |

## Isolated runs

By default commands and scripts run on this PC. `hermes-blood sandbox` sends them elsewhere, together with the tools that read and write files there:

    hermes-blood sandbox docker python:3.12     a container for each working folder; --mount shares that folder
    hermes-blood sandbox ssh me@server          another machine, with your ssh key
    hermes-blood sandbox modal                  a cloud: modal, daytona or vercel, with its key in the environment
    hermes-blood sandbox check                  try it out
    hermes-blood sandbox off                    back to this PC

A container or cloud machine can't reach this PC, so nothing in it needs your yes. Over SSH and with `--mount` you are asked as usual. Files stay there until `hermes-blood sandbox clear`. A cloud costs money while it runs: modal needs its Python package and login, daytona `DAYTONA_API_KEY`, and vercel `VERCEL_TOKEN`, `VERCEL_TEAM_ID` and `VERCEL_PROJECT_ID`.

## Other agents

Hermes Blood talks to other agents over A2A, the Agent2Agent protocol.

    hermes-blood a2a add helper https://agent.example.com     asks for a token if it needs one
    hermes-blood a2a add work profile:work                    another profile on this PC
    hermes-blood a2a ask helper "What is new?"

Adding the first one turns on the `a2a` tools, so the model can ask them too, several at once if need be. It does so without your yes, but asks before it contacts any other address. The other way round, `hermes-blood serve` answers A2A at `/a2a` with the key from `serve_key.txt`.

## MCP servers

Add them to `config.json` in the data folder. A project can't add any.

    "mcpServers": {
      "files": { "command": "npx", "args": ["-y", "@modelcontextprotocol/server-filesystem", "C:\\notes"], "trust": ["read_text_file"] },
      "web": { "url": "https://example.com/mcp", "headers": { "Authorization": "Bearer ${MY_TOKEN}" }, "timeout": 60 }
    }

Every call asks first, unless `trust` is `true` or lists that tool. `${NAME}` in `env` and `headers` is read from the environment. Programs run in the data folder unless `cwd` says otherwise, and get only basic variables plus `env`. `"disabled": true` turns a server off; `/mcp` shows them all. What a server offers beside tools, such as files or records, is read with `read_resource`, which asks once for each server and session. When servers and plugins bring more tools than fit, the model gets three tools to search and call them instead.

## If something goes wrong

| You see | Do this |
|---|---|
| `blood` or `hermes-blood` is not recognized | Open a new terminal, or run `.\hermes-blood.exe` in its folder |
| Something about `clang` or `lld-link` | Install LLVM again |
| Missing Windows or C++ libraries | Run the Build Tools line again |
| The key is refused, or the model is unknown | `hermes-blood setup` |
