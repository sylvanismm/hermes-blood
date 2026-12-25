---
name: git-workflow
description: "Repair a git branch. Use for a merge or rebase conflict, a regression to bisect, history to rewrite, squash or recover, or a stack of branches."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [git, conflict, rebase, bisect, recover, stacked-branches]
    category: software-development
    related_skills: [github, systematic-debugging]
---

# Git repair

Know what is already pushed, keep a way back, then repair.

Not for: writing commit messages or pull requests, or finding bugs in a diff.

## Start

1. Run `git status`, `git fetch`, and list each branch involved: local head, remote head, and whether others may have fetched it.
2. Find out the repository's merge policy: merge commits, squash or rebase.
3. For a bisect, get a good commit, a bad commit and the command that tells them apart.

Load `references/git-repair-method.md` for conflicts, bisecting, rewriting and stacked branches.

## Work

- Before every step that rewrites history, make a recovery point: a backup branch or a noted reflog entry.
- Rebase a stack one branch at a time, each onto the new head of the one below, with `--onto` and the old base. A merge base computed after the base moved is wrong.
- Look at the output of each step before the next one.

## Rules

- Rewriting pushed commits affects everyone who fetched them. Ask the user first.
- Push only when the user asked for it. Force only with `--force-with-lease`, never with a bare `--force`.
- Never settle a conflict in a generated file or a lockfile by picking a side. Merge its source, then generate it again.
- If a rewrite went wrong, go back to the recovery point before trying anything else.

## Done when

- Every rewriting step had a recovery point, and you can name it.
- Generated files were made again, not picked.
- Resolved, tested and pushed are reported separately, each from output you saw.
