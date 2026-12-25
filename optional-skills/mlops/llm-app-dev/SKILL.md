---
name: llm-app-dev
description: "Build or harden a feature that calls a language model: provider calls, structured output, prompt files, retrieval, budgets, and evals for a prompt or model swap."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [llm, structured-output, prompts, rag, evals, tool-calling]
    category: mlops
    related_skills: [chroma, faiss]
---

# Building with language models

The model is an outside service that is fluent, sometimes wrong, and changes. Build around that.

Not for: training a model, or an agent run of your own that is stuck.

## Start

Find out what the model is supposed to do, the exact provider and model, the shape of the output the caller needs, and the failures that must not come back. If nobody can name a failure, collect real ones first.

Then decide these five in order, and say which ones wait and why. Load `references/build-rails.md` for them:

1. **One client module** holds the model id, key, timeouts, retries and backoff. Every call goes through it, and a fake one stands in for tests.
2. **Structured output** from a declared schema, checked on every answer.
3. **Prompts in files** with a version, and with rules, task and outside content kept apart.
4. **Retrieval**, if there is any: chunks, citations and access rights, measured on their own.
5. **Evals**: a set of cases, checks, and old against new. Load `references/eval-harness.md`.

Load these only when they apply:

- `references/stateful-contracts.md`: the feature shows or changes business records, enforces a shared limit, or remembers people.
- `references/public-board.md`: it reads or posts on a public forum or board.

## Rules

- Pin the exact model id, and note it beside each result you'll compare.
- Keys come from the environment or a secret store. Never from code, prompts, tests or examples.
- Tell timeout, rate limit, server error, bad request, refusal, cut-off output and retired model apart. Only the first three are safe to send again as they are.
- Look at the stop reason first: a cut-off answer isn't an invalid one. Ask once more with the error for an invalid answer, then fail loudly. Never dig values out of prose.
- Give each agent loop limits for steps, time, tokens, cost and tool calls, for the whole tree of agents, and record why it ended. Check tool arguments before the tool runs, and give errors back to the model.
- Outside content never shares a channel with instructions and never changes the task.
- Writing, deleting and sending need an approval outside the prompt. The model's word is not one.
- Before a prompt or model swap, run old and new on the same cases. Tokens, time and cost come from the run. What it didn't report stays empty.

## Done when

- Each of the five is settled, or put off with a reason.
- The code around the model is tested without the network, and a stream is cancelled when its reader leaves.
- The cases and checks are in the repository, and claims about quality come from a run you saw.
