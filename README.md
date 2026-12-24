# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports the core of Hermes Agent: chat, tools, memory, skills and sessions.

    hermes setup           set the server, model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit

It can search the web and read pages, and asks before it opens a site for the first time in a session. Sites listed in `web_hosts` in `config.json`, such as `["docs.python.org"]`, open without asking, and are the only ones `hermes -q` can open. Searches need no key; set `BRAVE_SEARCH_API_KEY` to use Brave.

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

## Commands, jobs and subagents

- `cd` and `$env:` changes carry over from one command to the next, until `/new`. Commands that run without asking never get changed variables.
- At a prompt, `a` allows that exact command, or reading or writing in the folder shown, until `/new`. It isn't offered for files that hold secrets, `.git` or hermes's own folder.
- Background commands and subagents end when hermes does, even if its window is closed or it crashes.

Settings to add by hand in `config.json`:

- `allow_commands`: commands that run without asking, also with `-q` and in subagents: `["npm test", "cargo build *"]`. Everything must match; `*` stands for plain arguments, never for `;`, `|`, `$`, quotes or a new line. It also matches any option of that program, so don't use it for programs that can run others. Not used while a command has changed variables.
- `subagents`: how many run at once (3).
- `subagent_seconds`: how long each may take (900).

## Build and test

Needs Blood 0.0.21, LLVM and the Visual Studio C++ build tools.

    blood check
    blood test
    blood build hermes.main --release -o hermes.exe
    python tests/e2e.py    # drives hermes.exe against a fake model server
