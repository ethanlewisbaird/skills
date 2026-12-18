# Archive storage on the HIBU SMB share

The archive is the SMB share `hibu-scentinel` on `139.91.160.119`, user
`scentinel`; credentials are in `~/.smbcred-scentinel` (mode `600`). The mounted
path is `~/storage/hibu-scentinel`, a symlink into the gvfs SMB mount. Only the
HIBU head node can see the share; compute nodes cannot. Copy any needed input back
to local project storage before running computation.

## Mount and helper

Use the system `gio` because the conda `gio` on PATH lacks the SMB backend:

```bash
PATH=/usr/bin:/bin:/usr/sbin:/sbin /data/ebaird/.local/bin/mnt-storage
```

`mnt-storage` pipes the credentials from `~/.smbcred-scentinel` and refreshes the
`~/storage/hibu-scentinel` link. Before `/data` is retired, copy the helper to
`~/.local/bin/mnt-storage` and make `~/.profile` run the auto-mount check from
there; after migration use `~/.local/bin/mnt-storage`. Remount after a head-node
reboot. The profile check should not assume `/data` exists.

## Uploading

`smbclient` is the reliable uploader on this gvfs mount. Its `-D` directory is
relative to the share root, not the filesystem root. Parallel workers are much
faster for several large files. Parse username and password from
`~/.smbcred-scentinel`; keep the credentials out of scripts and logs.

Do not use `rsync -rt` on this mount: it fails because SMB does not support the
chmod operation. Plain `cp` works for small files; use `smbclient` for large or
parallel uploads. Retry a timeout; never delete a source when any upload fails.

## Layout and manifests

- Partial project archive: `superseded_objects/<project>/...`, preserving the
  path relative to the project root. Directory archives are tarballs named after
  the relative directory (`cellranger.tar`, `infercnv4.tar`).
- Whole track archive: `superseded_objects/analysis_tracks/<track>.tar`.
- Tar keeps symlinks, permissions, empty directories and `.git`; verify the tar
  listing and byte size after upload. Do not let a cleanup helper walk the
  project root and delete empty directories: that can remove `.git/objects/pack`
  and `.git/refs/tags` even when harmless to Git recovery.
- Manifest columns: `relative_path`, `original_path`, `archived_path`, `bytes`,
  `kind` (`file` or `directory_tar`), `files`, `symlinks`. For whole-track
  archives the existing archive index uses `track`, `source_path`,
  `archive_path`, `tar_bytes`, `files`, `symlinks`. Keep one row per archived
  source and copy the manifest to the archive root.

## Verify, delete and restore

`scripts/archive_paths.py` performs the safe sequence: build tarballs or
locate files, upload via `local` or `smbclient`, verify every destination size
against the source bytes, write the manifest, then delete the explicit local
sources. A pre-existing destination with the wrong size is an error; a matching
destination is reused on a retry.

Restore one file from a partial archive by copying it from the archive path back
to its original relative path. Restore a directory or whole track with:

```bash
tar -C <parent-directory> -xf <archive.tar>
```

Check the archive byte size from the manifest before restoring or deleting
anything else. Protected paths, shared references and canonical objects must be
passed with `--protect`; the helper refuses to archive or delete a source that
equals or contains a protected path.
