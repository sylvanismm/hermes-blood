# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports the core of Hermes Agent: chat, tools, memory, skills and sessions.

    hermes setup           set the server, model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

In a chat, a pasted block is one message, and a line that ends in `\` goes on in the next one. Instructions for a project come from the first of these it has: `.hermes.md`, `AGENTS.md`, `CLAUDE.md`, or Cursor rules.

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
