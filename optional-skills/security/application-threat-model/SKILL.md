---
name: application-threat-model
description: "Model how an app or service could be attacked: assets, trust boundaries, scenarios, controls, and a security test for each control."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [threat-model, stride, trust-boundary, security-design, controls]
    category: security
    related_skills: [web-pentest]
---

# Application threat model

Know the real system first. A list of threats for a system nobody described is only a checklist.

Not for: finding bugs in a diff, or testing a running site (`web-pentest`).

## Start

1. Get the parts and which calls which, from the code and its deployment files where you can. Ask for what is missing.
2. List what each store, queue and message holds.
3. List where trust changes: logins, network edges, borders between tenants, other companies' services.
4. Ask which attackers count, what is out of scope, and who owns each control.

Load `references/threat-model-method.md` for the six STRIDE questions and the formats.

## Work

- Give each asset a class of data and its worst loss: disclosure, corruption, outage or fraud.
- For each boundary, say what crosses it, what proves who is calling, and what the receiver takes on trust.
- Ask all six STRIDE questions at each boundary. Drop what can't be reached, with the reason.
- Decide each scenario: reduce, hand over, accept or remove. Give it an owner, and rank it by likelihood times damage.
- Give each control a test that fails when the control is taken away.

## Rules

- No working exploit, payload or attack script. Name the way in, the path and the condition.
- A control counts as deployed only when its settings or a passing test show it. A drawing doesn't.
- Keep secrets and customer records out of the examples.
- This is not a scan, a penetration test or a certificate. Say which of them is still needed.

## Done when

- Each scenario has a decision and an owner, and each control its test.
- Controls are marked deployed, planned or unverified.
- The risk that stays is listed.
