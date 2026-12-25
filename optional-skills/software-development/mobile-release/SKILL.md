---
name: mobile-release
description: "Release an iOS or Android app: signing, privacy forms, TestFlight or Play testing, staged rollout, and a hotfix for a build that's already out."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [ios, android, app-store, google-play, testflight, code-signing]
    category: software-development
    related_skills: [release-cut]
---

# Mobile release

A store release can't be taken back. Plan how to halt it, and the next build, before it starts.

Not for: services and libraries (`release-cut`), or finding the cause of a crash (`app-debugging`).

## Start

1. Ask for the platforms, the bundle or package id, and the version and build number.
2. Ask how signing is done today, when each certificate or key expires, and who holds it. If one is lost or expired, that comes first.
3. List the SDKs in the build itself, not those in the plan.
4. Ask which crash-free and ANR figures halt the rollout.

Load `references/mobile-release-method.md` for signing, privacy, testing, rollout and hotfix steps per store. Store rules change: check limits and dates in the current App Store Connect and Play Console documentation.

## Work

- Compare the privacy manifest (iOS) and the data safety form (Play) with the SDK list.
- Name the testers and what they must check before the rollout.
- Keep the steps for iOS and Android apart where the stores differ.
- Give each rollout step the figure that halts it.

## Rules

- Never commit, paste or print a signing key, keystore or password. Say where it is and who holds it.
- Don't submit a build whose privacy answers don't fit its SDKs.
- Uploading, submitting and widening the rollout each need the user's yes.
- Widen it only on figures you saw. If they aren't there yet, wait at the current step.

## Done when

- Signing, privacy, testers and halting figures are settled.
- The hotfix's build number and the way to halt are known.
- Prepared, submitted, approved and released are told apart for each build.
