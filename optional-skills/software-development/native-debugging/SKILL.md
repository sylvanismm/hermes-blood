---
name: native-debugging
description: "Debug a crash, hang or memory fault in a compiled program with gdb, lldb, sanitizers, Valgrind, rr or a core dump."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [gdb, lldb, crash, core-dump, sanitizer, memory]
    category: software-development
    related_skills: [systematic-debugging, rust]
---

# Native debugging

Let the debugger tell you, instead of adding prints and guessing.

Not for: a failed build, wrong results in Python, TypeScript or similar (`app-debugging`), or programs that the user neither owns nor runs.

## Start

1. Write down the symptom and the command that shows it, before naming a cause. Note how often it happens.
2. Find out the platform, the architecture, and whether source and debug symbols are there.
3. Collect what exists: crash logs, core dumps, sanitizer output.

Load `references/native-debug-loop.md` for the order of work, the instruments and scripted sessions.

## Work

- Write at least three possible causes of different kinds. For each, name the one observation that would rule it out, and where to read it.
- Pick the instrument that fits the fault: a sanitizer, Valgrind, rr, the core file, then a debugger in batch mode.
- Decide before the session which breakpoints, watchpoints, threads, frames and values you'll read.
- Print and rebuild only when no debugger can attach. Mark such prints with one tag, and search for it at the end.

## Rules

- One possible cause is not enough: everything you read will seem to confirm it.
- A symptom that went away is not a cause that was found.
- If it can't be reproduced, making it happen is the first task.
- Without a debugger, symbols or a core file, say so and don't claim a cause.

## Done when

- Symptom, cause and fix are told apart, each with the output that shows it.
- The other causes are ruled out by something you saw.
- The same command no longer fails, and no tagged print is left.
