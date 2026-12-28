# Validation v6 — frozen current-state snapshot

This is the **snapshot half** of a clean current-state holdout. The snapshot is
frozen; labels are pending.

- Snapshot: `data/validation-v6/maintainerwatch.sqlite`
- Source: current main DB at 2026-11-21
- SHA-256: `manifest.json`
- Excluded from labels/controls: v1, v2, v3, v4, v5 and historical cohorts
- Controls: to be sampled from the frozen snapshot, matched by ecosystem and
  download band

No model metrics have been computed on v6. Do not inspect or tune on it until
labels are frozen with `scripts/build_holdout.py`.

## Why labels are pending

A fresh OSV dump on 2026-11-21 produced **zero** new current-state positives
that were absent from the earlier validation sets. Later MAL records are mostly
for packages outside the frozen 16,526-package snapshot; the intake now also
matches OSV `ranges` (not only explicit `affected[].versions`), which found one
current-state candidate as of 2026-12-28. The holdout stays pending until at
least 50 positives are collected.

## Weekly intake

Cron runs every Monday at 05:30:

```bash
.venv/bin/python scripts/intake_v6_labels.py --refresh >> logs/v6-intake.log 2>&1
```

It downloads the current OSV npm/PyPI archives, filters MAL advisories published
after the frozen snapshot date, keeps only packages whose latest version is
affected (explicit version list or OSV range), and excludes every package
already used in v1–v5 or the historical cohort. It writes
`data/validation-v6/new-osv-labels.jsonl` and does not compute or inspect model
metrics. Output distinguishes newly added labels from the total candidate count.

Current state: **1 candidate, 0 new since 2026-12-07** (`MAL-2026-21427`,
npm/49-stream-deutsch-kino-johu) as of 2026-12-28; the holdout remains
`awaiting_labels`.

## Build command

```bash
python scripts/build_holdout.py \
  --snapshot-db data/validation-v6/maintainerwatch.sqlite \
  --labels data/validation-v6/new-osv-labels.jsonl
```

The builder refuses fewer than 50 positives and writes a frozen protocol with
the snapshot hash.
