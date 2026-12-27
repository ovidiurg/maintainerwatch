# High-band review — 27 Dec 2026

Generate the current review packet with:

```bash
make high-band-review
# writes data/reviews/high-band-YYYYMMDD.{json,md}
```

Model: `0.5.4`. This is a manual review of the **5 high-band packages not
confirmed malicious by MAL/deps.dev**. Twelve high-band packages are MAL or
deps.dev confirmed (17 total). Two review cases carry a current-version RUSTSEC
vulnerability advisory, but not a malware label.

The purpose is calibration review, not an accusation against the maintainers.

| Package | Score | Downloads/wk | OSV | Main high-band driver | Review status |
|---|---:|---:|---|---|---|
| `@cloudbase/wx-cloud-client-sdk` | 56.9 | 33,610 | none | repeated publisher changes; no repository URL | likely first-party SDK; no advisory |
| `pgpass` | 53.5 | 105,299,055 | none | publisher email change; active repo; Scorecard available | likely legitimate email change; no advisory |
| `paste` | 53.2 | 154,625,630 | RUSTSEC-2024-0436 | dependency risk, bus factor, release anomaly | vulnerability, not malware; review |
| `bincode` | 52.9 | 95,346,021 | RUSTSEC-2025-0141 | bus factor, dependency risk, release anomaly | vulnerability, not malware; review |
| `@apideck/better-ajv-errors` | 50.2 | 12,665,520 | none | publisher change; Scorecard available | likely legitimate first-party transfer; no advisory |

## What the evidence says

- Two review cases have current-version RUSTSEC vulnerability advisories; the
  other three have none.
- The review cases enter the high band through publisher/continuity,
  repository, or dependency evidence rather than a malware advisory; commit
  and continuity signals alone no longer grant the high band under model 0.5.4.
- `@cloudbase` has no repository URL, so repository/commit context is absent.
- `pgpass` and `@apideck` are publisher-change cases with active repository
  context; verify the transfer through project channels.
- `paste` and `bincode` are unmaintained/vulnerable crates with RUSTSEC
  advisories and large dependency footprints, not malware labels.
- `loro`, `p-shells` and `psycopg-c` left the high band after model 0.5.4
  cleaned commit-history noise and tightened the high-confidence gate;
  `caniuse-api`, `@c1-ease/commerce`, `libbz2-rs-sys` and `proc-macro-error`
  left it on 15 Dec. They remain documented historical review cases.

## Decision

No scoring-weight change was made for the 0.5.4 release. These five remain in a
review queue, not used as malware labels. A future high-band precision change
should require, for high-download packages, an advisory or an independent
behavioural/content signal in addition to publisher change, and be evaluated on
the frozen v6 holdout only after labels are frozen.

## Next checks

1. Verify the package source/release diff and the publisher transfer through
   project channels.
2. Add matched controls or review notes before any weight change.
3. Re-run calibration against v6 only after labels are frozen.
