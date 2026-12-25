---
name: app-debugging
description: "Find why application code misbehaves: a wrong value, a flaky or order-dependent test, a race, a lost update, or a bug that moves when you look."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [debugging, flaky-test, race, root-cause, reproduction]
    category: software-development
    related_skills: [systematic-debugging, python-debugpy, node-inspect-debugger]
---

# Application debugging

First make it fail on demand, then find the cause, then fix it.

Not for: crashes in compiled programs (`native-debugging`), or a build that fails the same way each time.

## Start

1. Write down what happens and what should happen, apart from what you suspect.
2. Find the one command, request or test that shows it. Run it, and note the output and how often it fails in N runs.
3. Check that this is the failure the user reported, not another one nearby.
4. Make it smaller: take away inputs, settings and steps as long as it still fails at the same rate.

Load `references/hypothesis-and-race-method.md` for ways to reproduce, flaky tests, races and the table of causes.

## Work

- Write at least three possible causes of different kinds before the first probe.
- Choose the next probe by its cost and by how many causes it can rule out. Note what it ruled out.
- Mark each print or log line you add with one tag, such as `[DBG-7f3a]`.
- Turn what is left of the reproduction into a test that fails before the fix and passes after it. If there's no good place for one, say why.

## Rules

- No fix before you saw it fail. Without that, a change is a guess.
- A bug that goes away after a print, a retry or a sleep is a timing bug that is still there.
- After three fixes that didn't work, stop. Look at what they all assumed, and ask the user how to go on.
- Read credentials from the environment, and put `<redacted>` for secrets in what you quote.

## Done when

- The cause has an observation that shows it, and one that rules out each other cause.
- The same command that failed now passes, as many times as it takes to trust it.
- A search for the tag finds nothing, and throwaway files are gone or listed.
