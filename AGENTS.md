This is a Blood package (`package.blood` + `.blood` files).
Run `blood guide` for syntax/laws, `blood guide std` for typed stdlib signatures, and `blood guide list` for all topics.
Run `blood check` and `blood test` after edits (both auto-sync disk).

Every `.blood` file is `namespace hermes`, whatever folder it's in: folders only sort the files, named after the original Hermes Agent's. The README lists them. A test goes in `tests/`, in the folder of the file it tests, as `NAME_tests.blood`.
`skills/` and `optional-skills/` stay in the root: `hermes-blood.exe` looks for them next to itself.
`python tests/e2e/e2e.py [NAME...]` drives the built program; `HERMES_EXE` names another build than `hermes-blood.exe`.
`tests/e2e/fake_model.py` and `fake_apps.py` stand in for the AI service and the chat apps, `stand_in.cs` for docker, ssh and other programs. Add new services there.
`gateway/whatsapp-bridge/`, `gateway/photon-sidecar/`, `tests/approval/dangerous.txt` and `tests/tools/edits.json` are taken from the original: replace them with newer copies instead of editing them.
