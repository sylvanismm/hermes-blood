---
name: data-share-review
description: "Clean a file before it leaves the team: a dataset, log bundle, ticket or CRM export, or transcript. Finds personal data and secrets, and counts what is left."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [privacy, pii, redaction, anonymize, export, dataset]
    category: security
    related_skills: [microsoft-office]
---

# Data share review

Before a file goes to a vendor, a public issue, a model provider or a training set, take out what they don't need and prove the rest is clean.

Not for: whether the data may legally leave at all. That needs a person who knows the contracts and the law.

## Start

1. Ask where the file goes, what they need it for, and which countries' id and phone formats apply.
2. List the fields from the header or the schema, with a line limit. Don't read rows yet: every row you read is sent to the model provider.
3. If a field is unclear, run a script that prints counts of shapes per column, not values.

Load `references/data-share-method.md` for the classes of fields, the order of work, pseudonyms, and scan patterns.

## Work

1. Give each field a class and an action, and each field that stays a reason.
2. Drop first, then mask. A masked field that nobody needs still links rows to people.
3. If rows must stay joinable, keep the pseudonym mapping on this computer, outside the shared folder.
4. Scan the exact file that leaves: `python scripts/residual_scan.py --input FILE` in this skill's folder. It prints counts and a digest, never a value. `scripts/README.md` lists its options.
5. Read a small sample of the free text with the user's consent, or let the user read it. Patterns miss names.
6. Write down where it goes, the date, the fields, the number of rows and the digest. No values.

## Rules

- Say "redacted" only after a scan of the exact file that leaves. Until then say "not scanned".
- Free text counts as dirty until it was scanned and sampled.
- Never print a match. Counts only.
- Don't upload the file yourself unless the user asks for it after seeing the counts.

## Done when

- Each field has a class, an action and, if kept, a reason.
- The scan ran on the final file, and each class is at zero or accepted by the user by name.
- The digest in the record is that of the scanned file.
