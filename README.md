# hermes

A small command-line AI agent for Windows, written in [Blood](https://github.com/anomalyco/blood). It ports the core of Hermes Agent: chat, tools, memory, skills and sessions.

    hermes setup           add or change a provider, its model and API key
    hermes                 start a chat (/help lists the commands)
    hermes -q "question"   ask one question and exit

It works in the folder you start it from and asks before it changes anything outside it, reads outside it, or runs a command that does more than look. Settings, sessions, memory and skills live in `%LOCALAPPDATA%\hermes-blood`.

## Models

`hermes setup` knows some thirty services by name and takes the URL of any OpenAI-compatible server. Anthropic's own API is used for Anthropic, and for any URL that ends in `/anthropic`. Run it again to add another provider; `/model PROVIDER MODEL` switches, also in the middle of a chat. Each key is kept in `api_keys.json` next to the address it was given for and only goes there. `HERMES_API_KEY` replaces the key of a provider that was set up without one.

`config.json` can name models to try when the current one fails (no credit, unknown model, refused key, or still busy after three retries). The names are those `/model` shows:

    "fallbacks": [{"provider": "anthropic", "model": "claude-sonnet-5-6"}]

`context_tokens` there is the model's context window. Setup fills it in when the server says what it is.

## Build and test

Needs Blood 0.0.21, LLVM and the Visual Studio C++ build tools.

    blood check
    blood test
    blood build hermes.main --release -o hermes.exe
    python tests/e2e.py    # drives hermes.exe against a fake model server
