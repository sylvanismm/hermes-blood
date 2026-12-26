This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

Every `.blood` file is `namespace hermes`, whatever folder it's in: folders only sort the files, named after the original's. The list is at the end. A test goes in `tests/`, in the folder of the file it tests, as `NAME_tests.blood`.
`skills/` and `optional-skills/` stay in the root: `hermes-blood.exe` looks for them next to itself.
`python tests/e2e/e2e.py [NAME...]` drives the built program; `HERMES_EXE` names another build than `hermes-blood.exe`.
`tests/e2e/fake_model.py` and `fake_apps.py` stand in for the AI service and the chat apps, `stand_in.cs` for docker, ssh and other programs. Add new services there.
`gateway/whatsapp-bridge/`, `gateway/photon-sidecar/`, `tests/approval/dangerous.txt` and `tests/tools/edits.json` are taken from the original (MIT, their licence files stay): replace them with newer copies instead of editing them, and change its name in them to Hermes Blood again.

- `hermes_cli`, `ui-tui`: commands and settings; the screen
- `agent`, `providers`, `persistence`: the loop, AI services, saved chats
- `tools`, `web`, `browser`, `approval`: what it can do, and what needs a yes
- `cron`, `kanban`, `gateway`, `acp_adapter`: jobs, the board, chat apps and the API, editors
- `mcp`, `plugins`, `skills`, `optional-skills`: what adds to it
- `terminal_backends`, `utils`: isolated runs, helpers
- `tests`: unit tests, `tests/e2e` for the whole program (`HERMES_EXE` names another build), `tests/bench` for the numbers in the README
