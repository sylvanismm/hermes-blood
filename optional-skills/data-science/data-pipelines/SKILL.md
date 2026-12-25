---
name: data-pipelines
description: "Plan or repair a data pipeline: ETL, Airflow, dbt, Spark or Kafka jobs, backfills, replays, duplicate or missing rows, schema changes, data quality."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [etl, airflow, dbt, spark, kafka, backfill, data-quality]
    category: data-science
    related_skills: [jupyter-notebook]
---

# Data pipelines

Make a second run harmless first. Then run it again.

Not for: analysing a dataset, or a slow query (`relational-db`).

## Start

1. Ask what makes a row unique at the sink: a natural key, an event id, a partition. If nothing does, defining that is the first step.
2. Name the pipeline: orchestrator, sources, sinks, schedule. Name the table or topic, and the time window affected.
3. List who reads the result: models, dashboards, exports, services.

Load `references/pipeline-method.md` for safe reruns, schema compatibility, replay and backfill steps, and checks.

## Work

- Take the lineage from the orchestrator's own graph. Mark what you only found by searching.
- Duplicates come from a write that isn't safe to repeat. Fix the write, then the rows.
- Give each load a check that decides whether readers may see it, and the value that stops it.

## Rules

- No replay or backfill until a rerun can't add the same rows twice.
- Limit each rerun to a window and a target. Ask the user before starting it, and say what it will overwrite.
- A breaking schema change waits until each reader is adapted, or its owner accepted the break.
- Don't publish a load before its check has passed.

## Done when

- The unique key and the way reruns stay safe are stated.
- Each reader of a changed schema is named, with what changes for it.
- Counts come from output you saw. The rest is marked unverified.
