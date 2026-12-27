# Changelog

Public data/model/index changes for MaintainerWatch. The dataset is a research
preview, not a live malware verdict feed.

## 2026-12-27

### Dataset and model

- Published `snapshot-20261227`: **20,594 scored packages**
  - 9,555 npm, 7,650 PyPI, 2,650 crates, 601 Maven, 138 GitHub
- Model **0.5.4**; app **0.4.24**
- 2,586,167 versions, 3,109,461 commits, 42,450 maintainers, 12,508 OSV
  records, 73,742 dependency edges, 44,970 identity links
- Context: 17,950 repo stats, 20,435 deps.dev impact rows, 20,448 findings,
  13,939 Scorecard observations
- Risk bands: **17 high, 7,193 medium, 13,384 low**
- 12 high-band packages are MAL/deps.dev-confirmed; five remain review cases
  (`@cloudbase/wx-cloud-client-sdk`, `pgpass`, `paste`, `bincode`,
  `@apideck/better-ajv-errors`)
- Model 0.5.4 cleans `commit_anomaly` and `maintainer_continuity`: filters
  automation/placeholder authors, resolves identity links, requires a
  historical commit baseline (>=10 commits and >=10% of recent commits),
  ignores registered maintainers, and requires prior-window commits for burst;
  commit/continuity no longer grant the high band alone
- `loro`, `p-shells` and `psycopg-c` left the high band; validation is stable
  (v1 AUC 0.875 / AP 0.854, v2 AUC 0.891 / AP 0.877)
- Provider consensus conflict states now require deps.dev MALICIOUS/VULNERABLE
  findings; OSV ranges are complete (0 missing)

### Index, Pages and docs

- Compact index: `maintainerwatch-index.json` (20,594 records, model 0.5.4);
  checksum `7081c0520a743878cc1098fd00e2b23d8b4fcabca3fba43f6c563d2cd6f81daf`
- Demo database rebuilt: 2,016 packages
- Pages FAQ and objection-handling page published (`site/faq.html`)
- High-band review refreshed to 12 confirmed + 5 review cases

## 2026-12-15

### Dataset and model

- Republished `snapshot-20261215`: **20,594 scored packages**
  - 9,555 npm, 7,650 PyPI, 2,650 crates, 601 Maven, 138 GitHub
- Model **0.5.3**; app **0.4.23**
- 2,586,167 versions, 1,634,382 commits, 42,450 maintainers, 12,508 OSV
  records, 73,742 dependency edges
- OSV affected ranges complete after the monthly backfill (0 missing)
- Risk bands: **20 high, 7,177 medium, 13,397 low**
- 12 high-band packages are MAL/deps.dev-confirmed; eight remain review cases.
  `pypi/loro` entered the high band on maintainer/commit evidence, while
  `caniuse-api`, `@c1-ease/commerce`, `libbz2-rs-sys` and `proc-macro-error`
  left it.
- A new MAL advisory (`MAL-2026-21427`) is matched to
  `npm/49-stream-deutsch-kino-johu` through an OSV range and sets `osv_risk`
  to 1.0; the package remains medium at 27.1 because signal coverage is low.

### Index and CI

- Compact index: `maintainerwatch-index.json` (20,594 records).
- Current index checksum:
  `4a917ce365b3988cc45d6123a4ba8c6959dd02b82d5f7e24d819ea4230d9c3e4`.
- Demo database rebuilt: 2,019 packages.

### Validation

- Weekly v6 intake now honors OSV ranges; `MAL-2026-21427` is the first
  current-state v6 candidate. No v6 metrics until unseen labels accumulate.

## 2026-11-23

### Dataset and model

- Expanded and republished `snapshot-20261123`: **20,594 scored packages**
  - 9,555 npm, 7,650 PyPI, 2,650 crates, 601 Maven, 138 GitHub
- Model **0.5.3**; app **0.4.23**
- 2,540,566 versions, 1,634,382 commits, 42,129 maintainers, 11,279 OSV
  records, 73,713 dependency edges
- Risk bands: **23 high, 7,376 medium, 13,195 low**
- 13 high-band packages are MAL/deps.dev-confirmed; ten remain review cases
- deps.dev impact rows: 20,280; deps.dev findings: 20,448; Scorecard scores:
  13,247; OSV ranges missing: 0

### Index and CI

- Compact index updated with the top three signals per package.
- Public index: `maintainerwatch-index.json` (5.5 MB, 20,594 records).
- Current index checksum:
  `5f651aab1d9c77a935cf868c40cebeb61d3f07d20106d0a50b9acb285ed13da1`.
- Added the public package lookup and first-10-minutes page on Pages.
- Added `mw lookup PACKAGE --system SYSTEM` for the public index without ingest.
- Added expiring waivers for `scan-diff` and the GitHub Action.
- Added `mw diff-index` for weekly high/medium changes.
- Added opt-in feedback intake through the issue form.
- Added self-reported onboarding steps, `make onboarding-metrics`, and a
  compressed 2,017-package demo SQLite asset.
- Added `mw team-report` for static repository/team review.
- Added Codeberg/Gitea, self-hosted GitLab and Heptapod repository adapters,
  plus npm shorthand normalization.
- Added deps.dev impact fallback to previous package versions and ingested
  `agent-framework` for current-state context.
- Enriched all new medium/high packages and the remaining new low packages
  with GitHub, deps.dev impact/findings and recent commit context where available.

### Database and operations

- `scorecard_history` seeded with 13,247 baseline observations from current
  Scorecard scores.
- Added score band/system indexes and removed unused/redundant indexes.
- Version reads now use `idx_versions_pkg` ordering.
- Local DB is ~1.5 GB after the 20k expansion and context backfills.
- Tests: **217 passed**, coverage **78.42%**.

## 2026-11-22

- Published `snapshot-20261122`: **18,652 scored packages**, model `0.5.3`.
- Included JSON, Parquet, CSV, SPDX, CycloneDX, OSV, HTML report and compact
  index assets.

## Verification

```bash
mw lookup lodash --system npm
curl -fsSL https://github.com/ovidiurg/maintainerwatch/releases/latest/download/maintainerwatch-index.json -o index.json
sha256sum index.json
```

Public assets:

- <https://github.com/ovidiurg/maintainerwatch/releases>
- <https://ovidiurg.github.io/maintainerwatch/>

## Known limitations

- The sample is not the full npm/PyPI/crates/Maven/GitHub universe.
- Ten high-band packages are review cases, not malware labels; see
  [high-band review](validation/high-band-review.md).
- v6 is a frozen current-state holdout with no unseen labels yet. Do not compute
  v6 metrics until labels exist.
- v3/v4/v5 are diagnostics, not production tuning sets.
- OSV affected ranges are incomplete for some records; coverage is reported
  rather than guessed.
- The public index is a static snapshot, not real-time telemetry.
