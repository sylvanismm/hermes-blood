---
name: release-cut
description: "Decide, tag, stage or undo a release: contents, version, canary, rollout, and a rollback with a named trigger and command."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [release, version, tag, canary, rollout, rollback]
    category: software-development
    related_skills: [github, sdlc-review]
---

# Cutting a release

Decide how to undo it before the first user gets it.

Not for: store releases of phone apps (`mobile-release`), or an outage (`live-incident-response`).

## Start

1. List the changes since the last release, what stays out, and the current version and its scheme.
2. Find out how releases are made here: the workflow or command, who approves, and every file that holds the version.
3. Ask how traffic can be split, which signals show health, and their normal range.
4. Find the way back: the previous build, a flag or a revert, and who may do it.

Load `references/release-and-rollback-method.md` for the order of the cut, the stages and the ways back.

## Work

- Take the version from the kind of changes, not from how big it feels.
- Give each stage a share of the traffic, a waiting time, and a signal that lets it go on. Time alone is not enough.
- Write the trigger for going back as a signal, a limit and a window, and the command as the exact line to run.
- Without a traffic split, go by environment or by group of users, and say that this is coarse.

## Rules

- No release without a trigger and an exact command for going back. If one is missing, say which.
- Tagging, publishing, deploying and rolling back each need the user's yes.
- Nothing is merged into the release branch between the start of the cut and the push of its tag.
- If going back crosses a database migration or a published package, say what can't be undone and how to limit it.

## Done when

- Contents, version, stages and the way back are written down.
- Prepared, started and published are told apart, each from output you saw.
