<p align="center">
  <img src="assets/banner.svg" alt="Hermes Blood: an AI agent that lives in your Windows terminal" width="100%">
</p>

<p align="center">
  <a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
  <a href="#use"><b>Use</b></a> &nbsp;·&nbsp;
  <a href="#what-it-does"><b>Features</b></a> &nbsp;·&nbsp;
  <a href="#how-it-works"><b>How it works</b></a> &nbsp;·&nbsp;
  <a href="docs/guide.md"><b>Full guide</b></a>
</p>

<p align="center">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-1b1b1f?style=flat-square">
  <img alt="Written in Blood 0.0.21" src="https://img.shields.io/badge/Blood-0.0.21-e5484d?style=flat-square&labelColor=1b1b1f">
  <img alt="200 skills" src="https://img.shields.io/badge/Skills-200-1b1b1f?style=flat-square">
</p>

**Hermes Blood** is a terminal-first AI agent for Windows. It reads and edits files, runs commands, searches the web, remembers your projects, and asks before doing anything risky.

It is [Hermes Agent](https://github.com/NousResearch/hermes-agent) by Nous Research, rebuilt in [Blood](https://github.com/anomalyco/blood) as one small `.exe`.

<p align="center">
  <img src="assets/terminal.svg" alt="A 3D terminal showing Hermes Blood reading a PDF and answering a question" width="100%">
</p>

## Install

<p align="center">
  <img src="assets/install.svg" alt="Four 3D steps: get the tools, download, build, set up" width="100%">
</p>

**You need:** Windows 10 or 11 (64-bit), Git, LLVM, Visual Studio Build Tools, [Blood 0.0.21](https://github.com/anomalyco/blood), and an API key from an AI service such as OpenAI, Anthropic or OpenRouter. A local model works too.

**1. Install the tools.** In PowerShell, skip what you already have:

```powershell
winget install --id Git.Git -e
winget install --id LLVM.LLVM -e
winget install --id Microsoft.VisualStudio.2022.BuildTools -e --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
```

**2. Install Blood.**

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/anomalyco/blood/v0.0.21/tools/install/install.ps1 -OutFile "$env:TEMP\install-blood.ps1"
powershell -ExecutionPolicy Bypass -File "$env:TEMP\install-blood.ps1" -Version 0.0.21
```

Close PowerShell, open it again, and check `blood --version`. It should print `blood 0.0.21`.

**3. Download and build.**

```powershell
git clone https://github.com/sylvanismm/hermes-blood.git
cd hermes-blood
blood build hermes.main --release -o hermes-blood.exe
```

**4. Set up and start.**

```powershell
.\hermes-blood.exe setup
.\hermes-blood.exe
```

Setup asks for your AI service, key and model.

<details>
<summary><b>Optional: run from any folder with just <code>hermes-blood</code></b></summary>

1. Press <kbd>Win</kbd>, type `environment variables`, and open **Edit environment variables for your account**.
2. Select **Path**, click **Edit**, then **New**.
3. Paste the path of your `hermes-blood` folder and click **OK** twice.
4. Open a new terminal and run `hermes-blood`.

Keep `hermes-blood.exe` in its folder: it looks for `skills` and `optional-skills` beside itself.

</details>

<details>
<summary><b>Update or remove</b></summary>

- **Update:** `hermes-blood update` gets the newest code and rebuilds.
- **Remove:** `hermes-blood uninstall` stops scheduled jobs and keeps your data. Add `--purge` to delete your data too, then remove the folder.

</details>

## Use

Run `hermes-blood` from any folder (after the optional step above), or `.\hermes-blood.exe` inside its folder.

| Command | What it does |
|---|---|
| `hermes-blood` | Start a chat |
| `hermes-blood --tui` | Start a chat that fills the window |
| `hermes-blood -q "question"` | Answer once and close |
| `hermes-blood help` | Show every command |

Inside a chat:

| Key | Action |
|---|---|
| <kbd>/</kbd> | Open the command list |
| <kbd>@</kbd> | Pick a file |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Find a command or skill |
| <kbd>Esc</kbd> <kbd>Esc</kbd> | Go back to an earlier question |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Stop the reply. On an empty line, exit |

Try:

```text
What is in this folder?
Find the newest PDF here and sum it up.
Every weekday at 9, read notes.md and tell me what is due.
```

## What it does

<table>
<tr>
<td width="33%" valign="top"><b>Chat</b><br>Normal and full-screen views, ten colour themes, saved chats and an optional pet above the prompt.</td>
<td width="33%" valign="top"><b>Files and shell</b><br>Reads and edits files, runs commands here, in Docker, over SSH or in the cloud, and undoes its own edits with <code>/rollback</code>.</td>
<td width="33%" valign="top"><b>Web and browser</b><br>Searches, reads pages, and drives Chrome or Edge with your permission.</td>
</tr>
<tr>
<td valign="top"><b>Memory and skills</b><br>Notes about you and your projects. 200 bundled and optional skills. <code>/learn</code> turns anything into a skill.</td>
<td valign="top"><b>Automation</b><br>Scheduled jobs, background tasks, subagents and a task board.</td>
<td valign="top"><b>Connect</b><br>Answers you in 19 chat apps, such as Telegram, WhatsApp, Slack and Signal. Also MCP, plugins, other agents, Zed and a local API.</td>
</tr>
</table>

Every feature is covered in the **[full guide](docs/guide.md)**.

## How it works

<p align="center">
  <img src="assets/how-it-works.svg" alt="Five 3D layers: you, the agent loop, the safety check, the tools and memory" width="100%">
</p>

## Your data

- Hermes Blood works in the folder you start it from. It asks before reading or changing anything outside it, opening a new site, or running a risky command.
- Keys, settings, chats and memory stay on your PC in `%LOCALAPPDATA%\hermes-blood`.
- What you type and what Hermes Blood reads for you is sent to the AI service you choose.

## If something goes wrong

| You see | Do this |
|---|---|
| `blood` is not recognized | Close the terminal and open a new one |
| Something about `clang` or `lld-link` | Install LLVM again (step 1) |
| Missing Windows or C++ libraries | Run the Build Tools line from step 1 again |
| `hermes-blood` is not recognized | Run `.\hermes-blood.exe` in its folder, or add it to Path |
| The key is refused, or the model is unknown | Run `hermes-blood setup` again |

<details>
<summary><b>Project layout</b></summary>

```text
hermes-blood/
├── hermes_cli/       starting up, chat commands, settings
├── ui-tui/           themes, menus, the pet
├── agent/            the loop that thinks, calls tools and repeats
├── providers/        talking to AI services
├── approval/         what needs your yes
├── tools/            files, terminal, skills, pictures, video, helpers
├── web/              searching and reading web pages
├── browser/          driving Chrome or Edge
├── cron/             scheduled jobs
├── kanban/           the task board
├── gateway/          chat apps, other agents, the API and webhooks
├── terminal_backends/  running commands in Docker, over SSH or in the cloud
├── acp_adapter/      editors such as Zed
├── mcp/              MCP servers
├── plugins/          plugins and hooks
├── persistence/      settings, saved chats, undo
├── utils/            shared helpers
├── skills/           43 bundled skills
├── optional-skills/  157 skills for special jobs
├── tests/            unit tests, and e2e/ for the whole program
├── docs/             the full guide
└── assets/           images used in this README
```

</details>

<details>
<summary><b>Development</b></summary>

```powershell
blood check                        # compile check
blood test                         # unit tests
python tests/e2e/e2e.py            # run hermes-blood.exe against a fake AI service
python tests/e2e/e2e.py cron_windows    # add a real Windows task for a minute
```

The end-to-end tests need Python. Set `HERMES_EXE` to test another build than `hermes-blood.exe`.

</details>

## Licences

The files in `skills` and `optional-skills` are from Hermes Agent by Nous Research (MIT, see [skills/LICENSE](skills/LICENSE)), changed where they named tools this version doesn't have. So are `gateway/whatsapp-bridge`, `gateway/photon-sidecar` and the test data in `tests/approval/dangerous.txt` and `tests/tools/edits.json`. Fifteen are shortened from [oh-my-hermes](https://github.com/rlaope/oh-my-hermes) (MIT). Those and some others carry their own licence file. The checks behind `security_guidance` follow Anthropic's security-guidance plugin (Apache 2.0), as the original's do.
