---
name: iac-change
description: "Change declared infrastructure safely: Terraform, OpenTofu, Pulumi, CloudFormation, Kubernetes or Helm. Drift, blast radius, cost, staged apply."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [terraform, opentofu, pulumi, cloudformation, kubernetes, helm, drift]
    category: devops
    related_skills: [docker-management]
---

# Infrastructure changes

What counts is what the saved plan says, not what the change was meant to do.

Not for: shipping a new version of an app (`release-cut`), or an outage (`live-incident-response`).

## Start

1. Name the tool and the unit: workspace or stack, cluster and namespace, or Helm release. List the environments in order.
2. Make the plan or diff, and save it to a file where the tool can. Without a saved plan, stop there.
3. Find each environment's health signal: rollout status, probes, error rate or a smoke check.

Load `references/iac-change-method.md` for each tool's commands for drift, plan, health and going back.

## Work

- Separate drift that is already there from the change. Settle the drift first, so that the apply does only what was meant.
- List every replacement and every destroy, and the change in cost. If the cost isn't known, say so.
- Go stage by stage. Each has a health gate and a way back.

## Rules

- Applying needs the user's yes, for the plan they saw. Apply that saved plan, not a fresh one.
- Replacing or destroying something that holds data (a database, a volume, a bucket) or a load balancer's address needs its own yes, by name.
- Don't go on to the next stage before the health gate was seen to pass.
- Never edit a state file or a live object by hand to hide drift. Import, move or declare it again, and say which.
- Never print cloud credentials or secret values from a plan.

## Done when

- Drift and change are apart, and every destroy was approved.
- Each stage names its gate, what was seen, and its way back. If there is no way back, the user agreed to that before.
