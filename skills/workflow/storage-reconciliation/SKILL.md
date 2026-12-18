---
name: storage-reconciliation
license: MIT
description: Prevent and reconcile storage waste in bioinformatics projects. Classify each saved object as an accepted central object, a temporary checkpoint or sidecar tables; export tables before dropping full objects; archive superseded data to the SMB archive with size verification, manifests and safe local deletion; audit project READMEs and stale paths before or after a root migration. Use when saving a multi-GB RDS, h5ad, RData or checkpoint, reconciling superseded analysis outputs, archiving whole tracks or segmentation methods, or moving a project to /home; scientific object selection remains Ethan's decision, and ordinary reporting or single-cell analysis is separate.
---

# Storage reconciliation

Storage waste is created at save time, not only during cleanup. Every full
Seurat object, AnnData file, count matrix or run directory should have a role:
the accepted central object, a justified temporary checkpoint, or a table that
can carry the result without a duplicate full object. Ethan decides which object
is accepted and what may be discarded; archive layout, manifests, verification
and directory organisation are operational.

## Decide before saving

Before writing any multi-GB object or a derivative of an accepted object, state
its role and record the decision in the project README or run record:

| Role | Allowed local form | Required action |
|---|---|---|
| Accepted central object | one canonical object; multiple only with named roles | identify path, cells/genes and owner in the project README |
| Derived analysis result | sidecar tables, embeddings and manifests | export the tables needed for plotting and interpretation |
| Temporary checkpoint | explicitly named stage object | archive or delete it once superseded; never accumulate stage copies |

Do not save a new full object per model, per candidate policy or per label-transfer
version. Keep the accepted object unchanged; use `tables/` for barcodes, metadata,
embeddings and summaries. Ask Ethan when the accepted object is unclear or when a
stage would create another full copy.

Completion: every new large output has one stated role and its path is recorded in
the project README or run record.

## Inventory and preserve evidence

For a cleanup, inventory the project read-only before moving anything. Record
sizes, file counts, symlinks, Git status, downstream references and shared inputs
such as reference genomes or motif databases. Identify the canonical object from
the README and confirm it is not inside the deletion set.

Use `scripts/audit_storage.py <project-root> --fail-on-findings` to expose large
files, same-size duplicate candidates, a missing README canonical declaration and
stale root paths. Check references from other projects before removing shared
inputs; when an analysis needs an object that is being archived, record its
archive path in the project README.

Completion: an inventory table naming the canonical object, shared dependencies,
archive candidates and protected paths, with no files changed yet.

## Export sidecar tables before dropping full objects

For a superseded or downstream full object, export what later plotting and
interpretation need: cell IDs, full metadata, reduction coordinates, marker or
activity tables and a manifest with dimensions. Verify cell and gene counts
against the canonical object and record the match or the exact discrepancy. Keep
the exported tables local; archive the full object.

Do not export an entire expression matrix as a duplicate CSV or TSV unless the
project explicitly needs that matrix and the canonical object cannot supply it.
Prefer the accepted object or a compact matrix, and record the reason.

Completion: tables and manifest exist, dimensions and IDs are checked, and the
canonical object is unchanged.

## Choose the archive layout

Use the existing archive root `~/storage/hibu-scentinel` on the HIBU head node;
compute nodes cannot see SMB. Read [archive storage](references/archive_storage.md)
for mount, credentials, transfer and restoration commands.

- **Partial project archive:** files keep their relative path under
  `superseded_objects/<project>/...`; directories become a tarball
  `superseded_objects/<project>/<relative-dir>.tar`.
- **Whole track archive:** one tarball under
  `superseded_objects/analysis_tracks/<track>.tar`, including `.git` when present.
- **Manifest:** one TSV with original path, archive path, bytes, kind, file count
  and symlink count; keep a copy in the project and at the archive root.
- Prefer tar for directories with thousands of files or internal symlinks; tar
  preserves symlinks and avoids uploading small files one by one.

Completion: the target layout and exact source list are approved or recorded,
with protected paths excluded.

## Verify before deleting

Run the bundled helper with explicit sources and protected paths:

```bash
python3 scripts/archive_paths.py --project-root PATH --archive-root ARCHIVE \
  --source PATH --source PATH --protect CANONICAL_OBJECT \
  --manifest PATH --transport smbclient --smb-share //SERVER/SHARE \
  --smb-dir superseded_objects/PROJECT --smb-credentials ~/.smbcred-scentinel \
  --delete-local
```

The helper uploads, verifies every destination size, writes the manifest and
only then removes the explicit local sources. It never scans or prunes unrelated
empty directories and therefore never touches `.git`. A failed upload or size
mismatch leaves all local sources untouched. Retry an SMB timeout before deleting;
verify the archived byte size independently if you use another uploader.

Completion: all archived sizes equal the manifest bytes, the manifest exists
locally and in the archive, and only the explicit sources are gone.

## Record provenance

Update the project README with the canonical object, archive location, manifest
path and what remains local. Update the disclosed storage/canonical reference when
a project is archived or a canonical object changes. Commit source and
documentation changes in the project's Git repository; large outputs stay out of
Git. For whole archived tracks, update the archive index as well.

Completion: the project README and archive manifest agree, and the Git commit
names the storage change.

## Prevent recurring waste

Use the save gate at every stage boundary and the audit script when a project
grows unexpectedly. Treat large same-size files, multiple full objects in
`objects/`, stray `*_magic.rds`, `*_with_sigs.rds`, `*_final*.rds` copies and
per-run raw directories as review triggers, not automatic deletions. Archive
before deleting and keep the accepted object and tables local.

## Migrate to /home

Before moving a data root, follow [home migration](references/home_migration.md):
inventory active projects and hard-coded paths, move the storage helper to
`~/.local/bin/mnt-storage`, update the single documented root, rewrite project
and script references through Git, and verify canonical objects and symlinks.
After migration run the audit with the old root as a stale pattern and require
zero hits in agent-facing files.

Completion: every active canonical object resolves at the new root, archive
mount works from `~/.local/bin`, and the stale-root audit is clean.

## Hard gates

- No multi-GB object is saved without a stated role; no full copy is made per
  model, label-transfer version or candidate policy.
- No local file is deleted before its archive destination verifies byte-for-byte
  and the manifest exists.
- No cleanup script prunes directories recursively or touches `.git` internals.
- Shared references and accepted objects are protected explicitly.
- Agent-facing docs use relative paths or one documented root, never a new
  hard-coded `/data/ebaird` path.

## Decision request

When a cleanup or migration raises these, pause the affected step and ask Ethan:

1. Which object is the accepted central object, and which role paths are retained
   (primary, companion, subsets)?
2. Whether a proposed large checkpoint or alternative object is kept as a new
   accepted version, archived, or discarded.
3. Whether an archived track is still active or should be removed from the local
   working set.

## Validation

Run the skill tests from this directory:

```bash
python3 tests/test_archive_paths.py
python3 tests/test_audit_storage.py
```

The synthetic fixtures cover protected canonical paths, tar symlink preservation,
failed size verification leaving sources intact, manifest contents and audit
findings; see [validation](references/validation.md) for the dated record and
limits. The helper never loads a research object; analysis stages still require
**persistent-analysis**.
