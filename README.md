<p align="center">
  <img src="assets/banner.svg" alt="Hermes Blood: an AI agent that lives in your Windows terminal" width="100%">
</p>

<p align="center">
  <a href="#benchmark"><b>Benchmark</b></a> &nbsp;·&nbsp;
  <a href="#install"><b>Install</b></a> &nbsp;·&nbsp;
  <a href="#use"><b>Use</b></a> &nbsp;·&nbsp;
  <a href="#features"><b>Features</b></a> &nbsp;·&nbsp;
  <a href="docs/guide.md"><b>Full guide</b></a>
</p>

<p align="center">
  <img alt="Version 0.2.0" src="https://img.shields.io/badge/Version-0.2.0-e5484d?style=flat-square&labelColor=1b1b1f">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-1b1b1f?style=flat-square">
  <img alt="Written in Blood 0.0.21" src="https://img.shields.io/badge/Blood-0.0.21-1b1b1f?style=flat-square">
  <img alt="200 skills" src="https://img.shields.io/badge/Skills-200-1b1b1f?style=flat-square">
</p>

An AI agent for the Windows terminal, in one small `.exe`. It edits files, runs commands, searches the web, remembers your projects, and asks before anything risky.

<p align="center">
  <img src="assets/terminal.svg" alt="A 3D terminal showing Hermes Blood reading a PDF and answering a question" width="100%">
</p>

## Benchmark

<p align="center">
  <img src="assets/benchmark.svg" alt="Bars comparing the original Hermes with Hermes Blood; the numbers are in the table below" width="100%">
</p>

| Speed and weight | Original Hermes | Hermes Blood |
|---|--:|--:|
| Start (`--version`) | 1.20 s | **0.07 s** |
| First answer of the day | 10.5 s | **0.13 s** |
| Every answer after it | 1.50 s | **0.13 s** |
| Most memory in use | 440 MB | **8 MB** |
| Sent to the model for "hi" | 44 kB | **20 kB** |
| Size on disk | 294 MB, and Python | **22 MB** |

| What it has | Original Hermes | Hermes Blood |
|---|--:|--:|
| Built-in tools | **68** | 53 |
| Chat commands | 91 | **94** |
| Skills | 185 | **200** |
| Chat apps | **20** | 19 |
| Runs on | **Windows, macOS, Linux** | Windows |
| Desktop app | **Yes** | No |

<details>
<summary><b>How this was measured</b></summary>

26 December 2026, on a laptop with an Intel i5-1235U and 8 GB of memory, against Hermes 1.0.6 (`733fcab6f8c`) on Python 3.14.

- Both answered "hi" from the same fake AI service on the same PC, so this is the program's own time. A real model adds its own, often far more.
- Median of 7 runs. "First answer" is one run: the original starts a background process then, which later answers use. Its memory is counted.
- Size on disk is the program, its skills and its Python packages, without tests, website and desktop app.

Run it yourself: `python tests/bench/bench.py --original FOLDER --python FOLDER\venv\Scripts\python.exe`

</details>

## Install

<p align="center">
  <img src="assets/install.svg" alt="Four 3D steps: get the tools, download, build, set up" width="100%">
</p>

You need 64-bit Windows 10 or 11 and a key from an AI service such as OpenAI, Anthropic or OpenRouter. A local model works too.

**1. Get the tools.** In PowerShell, skip what you already have:

```powershell
winget install --id Git.Git -e
winget install --id LLVM.LLVM -e
winget install --id Microsoft.VisualStudio.2022.BuildTools -e --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
Invoke-WebRequest https://raw.githubusercontent.com/anomalyco/blood/v0.0.21/tools/install/install.ps1 -OutFile "$env:TEMP\install-blood.ps1"
powershell -ExecutionPolicy Bypass -File "$env:TEMP\install-blood.ps1" -Version 0.0.21
```

**2. Download, build and set up.** Open a new PowerShell window:

```powershell
git clone https://github.com/sylvanismm/hermes-blood.git
cd hermes-blood
blood build hermes.main --release -o hermes-blood.exe
.\hermes-blood.exe setup
```

**3. Start:** `.\hermes-blood.exe`

<details>
<summary><b>Run it from any folder, update, remove</b></summary>

- **Any folder:** press <kbd>Win</kbd>, type `environment variables`, open **Edit environment variables for your account**, and add the `hermes-blood` folder to **Path**. Keep the `.exe` in its folder: it needs the skills beside it.
- **Update:** `hermes-blood update`
- **Remove:** `hermes-blood uninstall` keeps your data, `--purge` deletes it too. Then remove the folder.
- **Trouble?** See [the guide](docs/guide.md#if-something-goes-wrong).

</details>

## Use

| Command | |
|---|---|
| `hermes-blood` | Start a chat |
| `hermes-blood --tui` | Start a chat that fills the window |
| `hermes-blood -c` | Go on with the last chat |
| `hermes-blood --oneshot -q "question"` | Answer once and close |

| Key in a chat | |
|---|---|
| <kbd>/</kbd> and <kbd>@</kbd> | Commands, and files |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Find a command or skill |
| <kbd>Ctrl</kbd>+<kbd>X</kbd> | The chats at work, side by side |
| <kbd>Esc</kbd> <kbd>Esc</kbd> | Go back to an earlier question |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Stop the reply; on an empty line, leave |

## Features

| | |
|---|---|
| **Files and shell** | Edits files and undoes it with `/rollback`. Commands run here, in Docker, over SSH or in the cloud |
| **Web** | Searches, reads pages, and drives Chrome or Edge |
| **Agents** | Subagents you can watch and talk to, `/goal`, `/loop`, `/flow` and a task board |
| **Automation** | Scheduled jobs in plain words, also while no chat is open |
| **Memory and skills** | Remembers you and your projects. `/learn` makes a skill of anything |
| **Voice and pictures** | `/voice on`, pictures in the chat, drawing and video |
| **Connections** | Chat apps such as Telegram, WhatsApp and Slack, MCP servers, plugins, Zed, a local API |

<p align="center">
  <img src="assets/how-it-works.svg" alt="Five 3D layers: you, the agent loop, the safety check, the tools and memory" width="100%">
</p>

## Your data

Keys, settings, chats and memory stay on your PC, in `%LOCALAPPDATA%\hermes-blood`. What you type, and what Hermes Blood reads for you, goes to the AI service you choose.

<details>
<summary><b>For developers</b></summary>

```powershell
blood check                    # compile check
blood test                     # unit tests
python tests/e2e/e2e.py        # the whole program against a fake AI service
```

The folders are listed in [AGENTS.md](AGENTS.md).

</details>

## Licences

A rewrite of Hermes Agent, Copyright (c) 2025 Nous Research, MIT. Skills, chat app bridges and some test data are adapted from it: see [skills/LICENSE](skills/LICENSE). Fifteen skills are shortened from oh-my-hermes (MIT), and the `security_guidance` checks follow Anthropic's plugin (Apache 2.0). Skills by others carry their own licence.
