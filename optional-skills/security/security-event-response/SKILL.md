---
name: security-event-response
description: "A security event that already happened: a CVE in a dependency, a leaked secret, a licence that may not fit, or suspected unauthorized access."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [cve, advisory, leaked-secret, license, account-takeover, containment]
    category: security
    related_skills: [oss-forensics, 1password]
---

# Security event response

Contain it in the right order, and close it only on evidence.

Not for: a review before anything happened (`application-threat-model`), or legal advice.

## Start

1. Say which kind of event it is: an advisory, a leaked secret, a licence question, a forced major version, or unauthorized access. Each has its own order.
2. State the exposure window. If it's unknown, a secret counts as exposed since its first push.
3. Get the facts for that kind:
   - advisory: its id, the affected versions, and the installed version from the lockfile
   - secret: its type and scope, where it was pushed, whether that is public
   - licence: the package, its declared licence, and how the product is distributed
   - access: the account or host, the first odd sign, and what it could reach

Load `references/event-containment-order.md` for the order of each kind, severity, and licence duties.

## Work

- Adjust severity by reach: a critical advisory on a function that nothing calls is not the same as one on the request path. Show the path, or that there is none.
- Leaked secret: revoke it first, unless evidence shows every condition for a planned rotation. See that the old one is refused. Only then think about rewriting history.
- Unauthorized access: section 4 of the reference.
- If the fix needs a big version jump, plan that apart, and keep the event open until the fix has shipped.

## Rules

- Never print a secret, and never paste it into a plan, a search or a command line that is logged.
- Ask the user before revoking, rotating, disabling an account or rewriting history.
- A version number alone doesn't make a dependency safe.
- A leaked secret isn't closed while its rotation is only planned, or while an attacker may still have a way in.

## Done when

- Kind, source and exposure window are stated.
- The rotation and the refusal of the old secret, the fixed version, the licence decision or the ended access was seen.
- If not, the event is open, and you say what is missing.
