---
name: live-incident-response
description: "Run an open incident. Use when production is down or degraded right now: severity, roles, timeline, mitigation, recovery check and customer notice."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [incident, outage, on-call, severity, mitigation]
    category: devops
    related_skills: [watchers]
---

# Live incident response

Something is broken right now. Stop the damage, write down what happens, and prove it's over.

Not for: the review after the incident, or one customer's support case.

## Start

1. Find out what is broken, who sees it, how many customers or regions, and since when.
2. Name one commander. With only one person, that person is commander and operations, and you keep the timeline.
3. Name the signal that decides recovery, and the value that counts as healthy.
4. Ask what changed in the last hour: a deploy, a flag, a setting, a migration, a dependency, traffic.

Load `references/incident-command-method.md` for severities, roles, the timeline format and mitigations.

## Work

- Set the severity from what you can see, and note what set it. A change of severity is a new entry.
- Keep the timeline in a file. Each entry has a time, a person, and a kind: observation, action or decision.
- Prefer undoing the last change over a clever fix. A database migration is the exception: stop and decide that with the user.
- Say for each mitigation what it changed, whether it's temporary, and what removes it.
- Draft the page, the status update and the customer notice. The user approves each before it is sent.

## Rules

- Never edit or delete a timeline entry. Correct it with a new one that names the old one.
- A mitigation that was applied is not a recovery. The incident ends when the named signal was seen at its healthy value.
- Don't say that a page, a notice or a status update went out until you saw the result of sending it.
- Keep customer records, tokens and connection strings out of the timeline.

## Done when

- Severity, commander and recovery signal are on record.
- Recovery cites the signal, its healthy value, the value seen, and who saw it.
- Each temporary mitigation is removed, or listed as work to do.
