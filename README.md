<p align="center">
  <img src="assets/banner.svg" alt="Hermes Blood: an AI agent that lives in your Windows terminal" width="100%">
</p>

<p align="center">
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-2a2a2e?style=for-the-badge">
  <img alt="Written in Blood 0.0.21" src="https://img.shields.io/badge/Blood-0.0.21-e5484d?style=for-the-badge">
  <img alt="185 skills" src="https://img.shields.io/badge/Skills-185-2a2a2e?style=for-the-badge">
</p>

<p align="center">
  <a href="#-install"><b>Install</b></a> ·
  <a href="#-first-steps"><b>First steps</b></a> ·
  <a href="#-what-it-can-do"><b>What it can do</b></a> ·
  <a href="docs/guide.md"><b>Full guide</b></a> ·
  <a href="#-if-something-goes-wrong"><b>Help</b></a>
</p>

**Hermes Blood is an AI helper for your terminal.** You type what you want in normal words. It reads and edits files, runs commands, looks things up on the web, and remembers what you taught it. It asks you before it does anything risky.

It is [Hermes Agent](https://github.com/NousResearch/hermes-agent) by Nous Research, rewritten in [Blood](https://github.com/anomalyco/blood) as one small Windows program.

## 📦 Install

<p align="center">
  <img src="assets/install.svg" alt="Four steps: get the tools, download, build, set up" width="100%">
</p>

There is no ready-made download yet, so you build it once yourself. You copy and paste a few lines; the big downloads take the longest.

**You need:** Windows 10 or 11 (64-bit), a few GB of free space, and an API key from an AI service such as OpenAI, Anthropic or OpenRouter. A model on your own PC works too.

### Step 1: Get the tools

Open **PowerShell** (press <kbd>Win</kbd>, type `powershell`, press <kbd>Enter</kbd>) and paste these one at a time. Skip what you already have.

```powershell
winget install --id Git.Git -e
winget install --id LLVM.LLVM -e
winget install --id Microsoft.VisualStudio.2022.BuildTools -e --override "--wait --passive --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended"
```

Then install Blood, the language Hermes Blood is written in. The first line downloads its installer, the second runs it:

```powershell
Invoke-WebRequest https://raw.githubusercontent.com/anomalyco/blood/v0.0.21/tools/install/install.ps1 -OutFile "$env:TEMP\install-blood.ps1"
powershell -ExecutionPolicy Bypass -File "$env:TEMP\install-blood.ps1" -Version 0.0.21
```

Now **close PowerShell and open it again**, so it finds the new programs. This should print `blood 0.0.21`:

```powershell
blood --version
```

### Step 2: Download Hermes Blood

```powershell
git clone https://github.com/sylvanismm/hermes-blood.git
cd hermes-blood
```

### Step 3: Build it

This takes a minute or a few:

```powershell
blood build hermes.main --release -o hermes-blood.exe
```

### Step 4: Set it up

Pick your AI service, paste your key, choose a model:

```powershell
.\hermes-blood.exe setup
```

Done. Start it with `.\hermes-blood.exe` 🎉

<details>
<summary><b>Optional: start it from any folder by typing just <code>hermes-blood</code></b></summary>

1. Press <kbd>Win</kbd>, type `environment variables`, and open **Edit environment variables for your account**.
2. Click **Path**, then **Edit**, then **New**.
3. Paste the path of your `hermes-blood` folder and click **OK** twice.
4. Open a new terminal and type `hermes-blood`.

Leave `hermes-blood.exe` in its folder: it looks for `skills` and `optional-skills` next to itself.

</details>

<details>
<summary><b>Update or remove it</b></summary>

- **Update:** `hermes-blood update` gets the newest code and builds it.
- **Remove:** `hermes-blood uninstall` stops its scheduled jobs and keeps your data. `hermes-blood uninstall --purge` deletes your data too. Then delete the `hermes-blood` folder.

</details>

## 🚀 First steps

The examples say `hermes-blood`. If you skipped the optional step above, type `.\hermes-blood.exe` in its folder instead.

| Type this | What happens |
|---|---|
| `hermes-blood` | Starts a chat |
| `hermes-blood --tui` | Starts a chat that fills the whole window |
| `hermes-blood -q "question"` | Answers one question and closes |
| `hermes-blood help` | Shows every command |

Try one of these in a chat:

```text
What is in this folder?
Find the newest PDF here and sum it up.
Every weekday at 9, read notes.md and tell me what is due.
```

**Good to know in a chat:**

| Key | What it does |
|---|---|
| <kbd>/</kbd> | Opens the list of commands |
| <kbd>@</kbd> | Picks a file to talk about |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | Finds any command or skill |
| <kbd>Esc</kbd> <kbd>Esc</kbd> | Goes back to an earlier question |
| <kbd>Ctrl</kbd>+<kbd>C</kbd> | Stops the reply. On an empty line, it leaves |

## ✨ What it can do

<table>
<tr>
<td width="33%" valign="top"><h3>💬 Chat</h3>Two looks, ten color sets, saved chats you can search and continue, and even a small pet above the prompt.</td>
<td width="33%" valign="top"><h3>🛠️ Work</h3>Reads and edits files, runs commands and Python scripts, and undoes its own edits with <code>/rollback</code>.</td>
<td width="33%" valign="top"><h3>🌐 Browse</h3>Searches the web, reads pages, and clicks and types in Chrome or Edge for you.</td>
</tr>
<tr>
<td valign="top"><h3>🧠 Remember</h3>Keeps notes about you and your projects. <code>/learn</code> turns something you showed it into a skill.</td>
<td valign="top"><h3>📚 Skills</h3>43 ready to install and 142 for special jobs: PDF, Office, research, design and more.</td>
<td valign="top"><h3>⏰ Schedule</h3>Does jobs at set times while you are signed in, even with no chat open. <code>hermes-blood cron on</code> starts it.</td>
</tr>
<tr>
<td valign="top"><h3>📱 Chat apps</h3>Answers you in Telegram, Discord, Slack, Signal and others.</td>
<td valign="top"><h3>👥 Team up</h3>Starts helpers for parts of a job and keeps a board of tasks.</td>
<td valign="top"><h3>🔌 Connect</h3>MCP servers, plugins, hooks, the Zed editor, and an OpenAI-style API on your PC.</td>
</tr>
</table>

Each of these is explained in the **[full guide](docs/guide.md)**.

## 🧩 How it works

<p align="center">
  <img src="assets/how-it-works.svg" alt="Five layers: you, the agent loop, the safety check, the tools, and the memory" width="100%">
</p>

## 🔒 Your safety

- It works in the folder you start it from. It **asks first** before it reads or changes anything outside, opens a new website, or runs a command that does more than look.
- Your settings, keys and chats are kept on your PC, in `%LOCALAPPDATA%\hermes-blood`. Each key goes only to the service you gave it for.
- What you write, and what Hermes Blood reads for you, is sent to the AI service you chose.
- `/yolo` turns most questions off for one chat. Use it only when you can afford a mistake.

## 🆘 If something goes wrong

| You see | Do this |
|---|---|
| `blood` is not recognized | Close the terminal and open a new one |
| Something about `clang` or `lld-link` | Install LLVM again (step 1) |
| Missing Windows or C++ libraries | Run the Build Tools line of step 1 again |
| `hermes-blood` is not recognized | Type `.\hermes-blood.exe` in its folder, or do the optional step |
| The key is refused, or the model is unknown | Run `hermes-blood setup` again |

## 📁 Folders

```text
hermes-blood/
├── hermes_cli/       starting up, chat commands, settings
├── ui-tui/           everything drawn on the screen: themes, menus, the pet
├── agent/            the loop that thinks, calls tools and repeats
├── providers/        talking to the AI services
├── approval/         what needs your yes
├── tools/            files, terminal, skills, pictures, video, helpers
├── web/              searching and reading web pages
├── browser/          driving Chrome or Edge, and saved logins
├── cron/             scheduled jobs
├── kanban/           the board of tasks
├── gateway/          chat apps, the API and webhooks
├── acp_adapter/      editors such as Zed
├── mcp/              MCP servers
├── plugins/          plugins and hooks
├── persistence/      settings, saved chats, undo
├── utils/            small shared helpers
├── skills/           43 skills that come with hermes-blood
├── optional-skills/  142 skills for special jobs
├── tests/            unit tests in the same folders, and e2e/ for the whole program
├── docs/             the full guide
└── assets/           the pictures on this page
```

## 🧪 For developers

```powershell
blood check                        # does it compile?
blood test                         # unit tests
python tests/e2e/e2e.py            # runs the real hermes-blood.exe against a fake AI service
python tests/e2e/e2e.py cron_windows    # adds a real Windows task for a minute
```

The end-to-end tests need Python. Set `HERMES_EXE` to test another build than `hermes-blood.exe`.

## 📜 Licences

The files in `skills` and `optional-skills` are from Hermes Agent by Nous Research (MIT, see [skills/LICENSE](skills/LICENSE)), changed where they named tools this version doesn't have. Some name other authors and carry their own licence file. The checks behind `security_guidance` follow Anthropic's security-guidance plugin (Apache 2.0), as the original's do.
