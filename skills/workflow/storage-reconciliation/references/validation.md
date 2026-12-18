# Validation — 2026-12-18

## Scope

Synthetic fixtures only for the helper tests. No research object was loaded, no
network or SMB upload was performed, and no existing project files were changed
during validation. The skill was extracted from the December 2026 storage
cleanup of `SCENTINELsep24`, `SCENTINELmar26`, `2024gal_2026_int`,
`2025_2026_int`, `Baird.et.al.2025` and `Dec25_xenium_benchmark`; those runs
provided the observed failure modes (SMB timeout, tar symlinks, wrong-size
destinations, `.git` empty-directory pruning, shared-reference protection and
duplicate full objects).

## Commands and results

Run from the skill directory with Python 3.12 and Rscript from the Hibu
environment:

```bash
python3 tests/test_archive_paths.py   # 6 tests, OK (0.751 s)
python3 tests/test_audit_storage.py   # 3 tests, OK (0.286 s)
Rscript --vanilla -e 'parse(".../soupx_per_sample.R"); parse(".../batch-effect-diagnostics/assets/config_template.R")'
```

`archive_paths` fixtures passed protected-path refusal, file and tar upload with
symlink preservation, wrong-destination-size abort with local source intact,
same-size retry verification, dry-run no-op and outside-project refusal.
`audit_storage` fixtures passed large-file reporting, same-size duplicate
candidates, missing canonical README, stale-path hits, `.git` exclusion and the
`--fail-on-findings` exit code. The R parse check passed for the modified SoupX
script and batch-effect config template.

The repository structural checker passed `storage-reconciliation` after the
validation record was added (1,145 words, 11 H2 sections, 0 errors, 0 warnings).
The checker also has warnings in older unrelated skills that predate this
revision; the new skill has no dead links or orphan files.

## Activation review

Manual cold review of the description identified triggers for saving a large
object, reconciling superseded outputs, archiving segmentation methods and moving
a project to `/home`; near-misses (ordinary QC, plotting style and report writing)
stay with their sibling skills. No independent-agent behavioral evaluation was
performed.

## Limits

The helper tests validate local archive transport, size verification and manifest
writing; they do not test live SMB credentials, network timeouts or permission
changes. The audit script reports same-size files as duplicate candidates, not
proof of byte-identical content, and its README check is a prose-section regex,
not a scientific review. The skill does not decide which object is accepted or
whether a biological claim is valid.
