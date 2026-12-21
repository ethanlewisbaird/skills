# Migrating the data root to /home

The current root is `/home/ebaird`; it is temporary. Treat the root as one
documented value rather than scattering it through new scripts and skills.

## Before moving

1. Inventory active project roots, canonical objects, shared references, archive
   manifests, symlinks and hard-coded `/home/ebaird` paths in scripts, READMEs
   and agent-facing documents. Use `scripts/audit_storage.py` with
   `--stale-pattern /home/ebaird` and record the count.
2. Confirm the new root and its quota with Ethan. Preserve accepted objects,
   external references and archive mappings in the project READMEs.
3. Copy `mnt-storage` to `~/.local/bin/mnt-storage` and ensure the profile check
   and any automation invoke it there; do not depend on `/home/ebaird` during or
   after migration.
4. Archive or remove superseded bulk first so the move carries only accepted
   objects, kept tables, scripts and provenance. Follow the archive-before-delete
   sequence in [archive storage](archive_storage.md).

## Move and update

Copy the active tree to the new root, verify file counts and sizes, and check
that relative symlinks resolve. Update the single root variable/documentation
location and replace old paths in project READMEs, run records, maintained
scripts and configuration through Git commits. Do not leave a second copy of the
active tree on `/data` after verification; do not move dormant or archived tracks
into `/home` without Ethan's decision.

Keep archived objects on the SMB share; they do not consume the `/home` quota.
The archive mount path `~/storage/hibu-scentinel` and the helper path
`~/.local/bin/mnt-storage` should remain stable across the migration.

## Verify after moving

Run the audit with the old root as a stale pattern and require zero hits in
agent-facing files, run the synthetic archive helper tests from the new checkout,
open one canonical object from the active worker or a lightweight syntax check,
and confirm `git status` is clean for the updated source/docs. Record the new
root, date, commit and any unresolved path or quota limits in the existing
project record.

## Limits

This checklist covers path and storage migration, not a scientific revalidation.
Re-running analyses after the move still needs the project's validation design
and persistent worker. An object that is archived rather than copied to `/home`
remains available only from the archive path recorded in its manifest.
