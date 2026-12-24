# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports the core of Hermes Agent: chat, tools, memory, skills and sessions.

    hermes setup           set the server, model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit

It can search the web and read pages, and asks before it opens a site for the first time in a session. Sites listed in `web_hosts` in `config.json`, such as `["docs.python.org"]`, open without asking, and are the only ones `hermes -q` can open. Searches need no key; set `BRAVE_SEARCH_API_KEY` to use Brave.

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

## Build and test

Needs Blood 0.0.21, LLVM and the Visual Studio C++ build tools.

    blood check
    blood test
    blood build hermes.main --release -o hermes.exe
    python tests/e2e.py    # drives hermes.exe against a fake model server
