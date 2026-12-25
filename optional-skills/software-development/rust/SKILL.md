---
name: rust
description: "Write or change Rust: ownership, errors, API types, cargo and clippy checks, and the extra proof that unsafe, FFI or lock-free code needs."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [rust, cargo, clippy, ownership, unsafe, miri, ffi]
    category: software-development
    related_skills: [native-debugging, test-driven-development]
---

# Rust

That it compiles is one check of several.

Not for: debugging a compiled program (`native-debugging`).

## Start

1. Does the change touch `unsafe`, `*const`/`*mut`, FFI or `extern`, `MaybeUninit`, `transmute`, `unsafe impl Send`/`Sync`, a hand-written lock-free primitive, or code in a module whose `unsafe` depends on it? Then it's a UB-risk change: load `references/ub-escalation.md`. If you can't tell, it is one.
2. Find the edition, the oldest supported Rust version, the async runtime, the error type and what the public API promises.
3. Find the checks the repository already runs.

Load `references/rust-discipline.md` for ownership, errors, APIs, command-line programs, dependencies and the list of checks.

## Work

- Decide who owns what before writing. Have a reason for each clone, `Arc`, `RefCell` and lifetime you add.
- Name the error type and where errors are converted. An `unwrap` that stays needs a written reason.
- Run the checks: format, clippy on all targets, tests with all and with no features, doc tests, and the oldest supported version.

## Rules

- Don't quiet the borrow checker with a clone, `Rc<RefCell<_>>` or `unsafe` without saying which decision made it necessary.
- Each `unsafe` block has a comment that says what must hold, and why it does. The compiler doesn't check that.
- A UB-risk change isn't done without Miri, a sanitizer where Miri can't go, and loom-style tests for lock-free code. If they can't run here, say so, name the best smaller proof, and leave it open.

## Done when

- You said whether it's a UB-risk change, and why.
- Each check was run, and its result is given separately.
