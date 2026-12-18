# Validation — 2026-12-18

## Scope

Synthetic fixture only; no research object or ambient dataset was loaded.

## Commands and results

```bash
Rscript --vanilla tests/test_count_provenance.R
Rscript --vanilla -e 'parse("scripts/soupx_per_sample.R")'
```

`tests/test_count_provenance.R` passed with the unchanged provenance helper.
The revised `soupx_per_sample.R` passed R parse checks after making
`--save-adjusted` opt-in; only the summary and soup-profile tables are written
by default. The full SoupX estimation script was not run against a fixture
because it requires SoupX and 10x matrices; its new flag is a storage guard, not
a change to the rho or provenance calculations.

## Limits

This validates syntax and the count-provenance helper, not a biological ambient
estimate or an independent-agent behavior test.
