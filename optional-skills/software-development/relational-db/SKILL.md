---
name: relational-db
description: "Slow queries, indexes, online migrations, locks, N+1 queries, partitioning. Use when the work is the database itself, on Postgres or MySQL."
version: 1.0.0
author: oh-my-hermes contributors, adapted for Hermes Blood
license: MIT
platforms: [linux, macos, windows]
metadata:
  hermes:
    tags: [sql, postgres, mysql, index, migration, locks]
    category: software-development
    related_skills: [systematic-debugging]
---

# Relational databases

Find out what the database really does, then change it without stopping it.

Not for: analysing the data itself, or designing a whole service.

## Start

1. Ask for the engine, its version, whether it is managed, and the size of the tables in rows and bytes. Lock behaviour differs by engine and version; when the version is unknown, plan for the strictest.
2. For a slow query, get the query, its latency and its observed plan (`EXPLAIN (ANALYZE, BUFFERS)` or the engine's equivalent).
3. For a migration, get the statements, the way they are deployed, the write rate, and the longest lock the service can stand.

Load `references/engine-lock-tables.md` for lock modes, online DDL, index types and concurrency. Don't recall them from memory.

## Work

- Size an index before proposing it: rows, key width, and what it adds to every write.
- Order an online migration as expand, backfill in batches, switch, contract. Each step has its lock, its longest duration and its way back.
- For a read-modify-write, an upsert, a queue table or a deadlock, name the isolation level, the row lock and its order, and the error codes after which the whole transaction runs again.
- Give `CREATE INDEX CONCURRENTLY` and other statements that can't run in a transaction a migration of their own, marked so. Never drop `CONCURRENTLY` to please the migration tool.

## Rules

- `EXPLAIN ANALYZE` runs the statement. Never use it for a write on a primary.
- Ask the user before any statement that changes a live database. Reading is fine where they gave you access.
- Never propose an index on a guess: cite the plan it changes, or call it unverified.
- Build indexes on live tables the non-blocking way (`CREATE INDEX CONCURRENTLY`, `LOCK=NONE`), and say what that way can't do.
- Keep connection strings, passwords and customer rows out of plans and answers.

## Done when

- Engine, version and table sizes are stated.
- Each index cites an observed plan or is marked unverified.
- Each migration step has its lock, its limit and its way back. If one is missing, the plan isn't ready: say which.
- Planned and applied are told apart for every statement.
