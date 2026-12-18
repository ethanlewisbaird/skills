#!/usr/bin/env python3
"""Archive explicit files/directories with size verification and safe deletion.

Files keep their path relative to --project-root under --archive-root.
Directories become tarballs (preserving symlinks and .git contents) at
<relative-path>.tar under --archive-root.  Local sources are deleted only after
every destination has been verified byte-for-byte by size and the manifest has
been written.
"""

import argparse
import csv
import os
import shutil
import subprocess
import sys
import tarfile
import tempfile
from pathlib import Path

MANIFEST_COLUMNS = ["relative_path", "original_path", "archived_path",
                    "bytes", "kind", "files", "symlinks"]


def read_credentials(path):
    cred = {}
    with open(path, encoding="utf-8") as fh:
        for line in fh:
            if "=" in line:
                key, value = line.rstrip("\n").split("=", 1)
                cred[key] = value
    if not cred.get("username") or cred.get("password") is None:
        raise RuntimeError(f"credentials file {path} needs username= and password=")
    return cred["username"], cred["password"]


def count_tree(root):
    files = symlinks = 0
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        for name in filenames + dirnames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                symlinks += 1
            elif os.path.isfile(path):
                files += 1
    return files, symlinks


def is_within(path, parent):
    try:
        Path(path).resolve().relative_to(Path(parent).resolve())
        return True
    except ValueError:
        return False


def make_tar(source, tar_path):
    source = Path(source)
    parent, base = source.parent, source.name
    with tarfile.open(tar_path, "w") as tf:
        tf.add(source, arcname=base, recursive=True)


def upload_local(local_path, destination):
    destination = Path(destination)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(local_path, destination)


def upload_smbclient(local_path, archive_rel, archive_root, smb_share, smb_dir,
                     credentials):
    """Upload through smbclient and let the mounted archive_root verify size."""
    username, password = read_credentials(credentials)
    remote_dir = str(Path(smb_dir) / Path(archive_rel).parent).replace("\\", "/")
    if remote_dir == ".":
        remote_dir = smb_dir
    destination = Path(archive_root) / archive_rel
    destination.parent.mkdir(parents=True, exist_ok=True)
    cmd = ["smbclient", smb_share, "-U", f"{username}%{password}",
           "-D", remote_dir, "-c", f'put "{local_path}" "{Path(archive_rel).name}"']
    result = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                            text=True)
    if result.returncode != 0:
        raise RuntimeError(f"smbclient upload failed for {archive_rel}: "
                           f"{result.stdout.strip()[-400:]}")


def build_plan(project_root, archive_root, sources, protections):
    project_root = Path(project_root).resolve()
    protections = [Path(p).resolve() for p in protections]
    rows = []
    for raw in sources:
        source = Path(raw)
        if not source.exists():
            raise RuntimeError(f"source does not exist: {raw}")
        source_abs = source.resolve()
        if not is_within(source_abs, project_root):
            raise RuntimeError(f"source is outside --project-root: {raw}")
        for protected in protections:
            if source_abs == protected or (source.is_dir() and is_within(protected, source_abs)):
                raise RuntimeError(f"source contains protected path {protected}: {raw}")
        rel = source_abs.relative_to(project_root) if source_abs != project_root else Path(project_root.name)
        if source.is_dir():
            archive_rel = rel.as_posix().rstrip("/") + ".tar"
            kind = "directory_tar"
            files, symlinks = count_tree(source_abs)
            size = None  # set after tar creation
        elif source.is_file():
            archive_rel = rel.as_posix()
            kind = "file"
            files, symlinks = 1, 1 if source.is_symlink() else 0
            size = source.stat().st_size
        else:
            raise RuntimeError(f"source is not a regular file or directory: {raw}")
        rows.append({"source": source_abs, "relative_path": rel.as_posix(),
                     "archive_rel": archive_rel, "kind": kind,
                     "files": files, "symlinks": symlinks, "bytes": size})
    return rows


def parse_args(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--project-root", required=True, type=Path)
    parser.add_argument("--archive-root", required=True, type=Path)
    parser.add_argument("--source", action="append", required=True, type=Path,
                        help="file or directory to archive; repeatable")
    parser.add_argument("--protect", action="append", default=[], type=Path,
                        help="protected file/directory; never archive or delete; repeatable")
    parser.add_argument("--manifest", required=True, type=Path)
    parser.add_argument("--delete-local", action="store_true",
                        help="delete each source only after every archive destination verifies")
    parser.add_argument("--transport", choices=["local", "smbclient"], default="local")
    parser.add_argument("--smb-share")
    parser.add_argument("--smb-dir")
    parser.add_argument("--smb-credentials", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    return parser.parse_args(argv)


def main(argv=None):
    args = parse_args(argv)
    try:
        rows = build_plan(args.project_root, args.archive_root, args.source, args.protect)
    except Exception as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    if args.transport == "smbclient":
        if not (args.smb_share and args.smb_dir and args.smb_credentials):
            print("ERROR: smbclient transport requires --smb-share, --smb-dir and --smb-credentials", file=sys.stderr)
            return 2
    if args.dry_run:
        for row in rows:
            print(f"PLAN {row['kind']} {row['source']} -> {args.archive_root / row['archive_rel']}")
        return 0

    with tempfile.TemporaryDirectory(prefix="archive_paths_") as tmpdir:
        tar_paths = {}
        try:
            for row in rows:
                if row["kind"] == "directory_tar":
                    tar_path = Path(tmpdir) / (row["archive_rel"].replace("/", "__"))
                    make_tar(row["source"], tar_path)
                    row["bytes"] = tar_path.stat().st_size
                    tar_paths[row["archive_rel"]] = tar_path
        except Exception as exc:
            print(f"ERROR: could not create tar: {exc}", file=sys.stderr)
            return 2

        verified = []
        try:
            for row in rows:
                archive_rel = row["archive_rel"]
                destination = args.archive_root / archive_rel
                local_path = tar_paths.get(archive_rel, row["source"])
                if destination.is_file():
                    if destination.stat().st_size != row["bytes"]:
                        raise RuntimeError(f"destination exists with wrong size: {destination}")
                else:
                    if args.transport == "smbclient":
                        upload_smbclient(local_path, archive_rel, args.archive_root,
                                         args.smb_share, args.smb_dir,
                                         args.smb_credentials)
                    else:
                        upload_local(local_path, destination)
                if not destination.is_file() or destination.stat().st_size != row["bytes"]:
                    raise RuntimeError(f"archive size verification failed: {destination}")
                verified.append(row)
        except Exception as exc:
            print(f"ERROR: {exc}; local sources untouched", file=sys.stderr)
            return 2

        args.manifest.parent.mkdir(parents=True, exist_ok=True)
        with open(args.manifest, "w", newline="", encoding="utf-8") as fh:
            writer = csv.writer(fh, delimiter="\t")
            writer.writerow(MANIFEST_COLUMNS)
            for row in rows:
                writer.writerow([row["relative_path"], str(row["source"]),
                                 str(args.archive_root / row["archive_rel"]),
                                 row["bytes"], row["kind"], row["files"],
                                 row["symlinks"]])
        print(f"VERIFIED {len(rows)} sources; manifest written to {args.manifest}")

    if args.delete_local:
        for row in rows:
            source = row["source"]
            if source.is_dir() and not source.is_symlink():
                shutil.rmtree(source)
            else:
                source.unlink()
            print(f"DELETED_LOCAL {source}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
