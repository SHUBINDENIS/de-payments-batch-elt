# Architecture

## Overview

This repository is structured around a daily batch ELT contract:

- ingestion is tied to `logical_date`
- all writes are partition-scoped and rerunnable
- business marts are separated from raw landing logic

## Components

- `src/dags/payments_daily_elt.py`: orchestration and retry policy
- `src/sql/staging/`: source normalization and deduplication
- `src/sql/marts/`: business-facing marts
- `sample_data/`: local mock input for development and tests

## Design decisions

- Idempotency is implemented at the partition level, not as append-only logic.
- Backfill is a first-class operation, not an afterthought.
- SQL is intentionally separated into staging and mart layers to keep business logic reviewable.
