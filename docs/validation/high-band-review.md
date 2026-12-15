# High-band review — 15 Dec 2026

Generate the current review packet with:

```bash
make high-band-review
# writes data/reviews/high-band-YYYYMMDD.{json,md}
```

Model: `0.5.3`. This is a manual review of the **8 high-band packages not
confirmed malicious by MAL/deps.dev**. Twelve high-band packages are MAL or
deps.dev confirmed. Two review cases carry a current-version RUSTSEC
vulnerability advisory, but not a malware label.

The purpose is calibration review, not an accusation against the maintainers.

| Package | Score | Downloads/wk | OSV | Main high-band driver | Review status |
|---|---:|---:|---|---|---|
| `@cloudbase/wx-cloud-client-sdk` | 56.9 | 33,610 | none | repeated publisher changes; no repository URL | likely first-party SDK; no advisory |
| `loro` | 53.8 | 525,315 | none | commit anomaly, maintainer continuity (new top author), bus factor | unreviewed; no advisory |
| `p-shells` | 53.7 | 20 | none | signing gap, commit anomaly, continuity | likely low-impact false-positive candidate; no advisory |
| `pgpass` | 53.5 | 105,299,055 | none | publisher email change; active repo; Scorecard available | likely legitimate email change; no advisory |
| `paste` | 53.2 | 154,625,630 | RUSTSEC-2024-0436 | dependency risk, bus factor, release anomaly | vulnerability, not malware; review |
| `bincode` | 52.9 | 95,346,021 | RUSTSEC-2025-0141 | bus factor, dependency risk, release anomaly | vulnerability, not malware; review |
| `psycopg-c` | 52.7 | 397,526 | none | commit anomaly, continuity, typosquat | likely legitimate; active psycopg repo, no advisory |
| `@apideck/better-ajv-errors` | 50.2 | 12,665,520 | none | publisher change; Scorecard available | likely legitimate first-party transfer; no advisory |

## What the evidence says

- Two review cases have current-version RUSTSEC vulnerability advisories; the
  other six have none.
- The review cases enter the high band through publisher/continuity,
  repository, or dependency evidence rather than a malware advisory.
- `@cloudbase` has no repository URL, so repository/commit context is absent.
- `loro` gained a new dominant author in its recent commit window
  (`zxch3n`, 71% of recent commits) while the historical top author was
  `Leeeon233`; with 525k weekly downloads, verify the handover through project
  channels before treating it as risk.
- `p-shells` has very low download volume and a small repository; its high band
  should not be read as a high-impact finding.
- `psycopg-c` has an active psycopg repository and no advisory; its typosquat
  and commit signals need careful review before calling it a package risk.
- `caniuse-api`, `libbz2-rs-sys` and `proc-macro-error` left the high band after
  the 15 Dec refresh; `@c1-ease/commerce` also left it. They remain documented
  historical review cases.
- The current high-confidence rules discount some handovers, but not transfers
  where the old publisher is no longer present and the new publisher has not
  published this package before.

## Decision

No model change was made. These eight must remain in a review queue, not be
used as malware labels. A future high-band precision change should require,
for high-download packages, an advisory or an independent behavioural/content
signal in addition to publisher change. That change must be evaluated on the
frozen v6 holdout before release.

## Next checks

1. Verify the package source/release diff and the publisher transfer through
   project channels.
2. Add matched controls or review notes before any weight change.
3. Re-run calibration against v6 only after labels are frozen.
