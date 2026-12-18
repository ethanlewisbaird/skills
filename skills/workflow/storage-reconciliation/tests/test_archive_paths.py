#!/usr/bin/env python3
"""Synthetic tests for archive_paths.py; no research objects or network."""

import csv
import os
import subprocess
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "archive_paths.py"


class ArchivePathsTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "project"
        self.archive = Path(self.tmp.name) / "archive"
        self.manifest = Path(self.tmp.name) / "manifest.tsv"
        (self.root / "objects").mkdir(parents=True)
        (self.root / "cellranger" / "outs").mkdir(parents=True)
        self.canonical = self.root / "objects" / "central.rds"
        self.canonical.write_bytes(b"canonical")
        (self.root / "README.md").write_text("Accepted central object: objects/central.rds\n")
        (self.root / "extra.bin").write_bytes(b"extra-data")
        self.cr_data = self.root / "cellranger" / "outs" / "data.txt"
        self.cr_data.write_text("counts\n")
        self.cr_link = self.root / "cellranger" / "outs" / "data.link"
        os.symlink("data.txt", self.cr_link)

    def tearDown(self):
        self.tmp.cleanup()

    def run_tool(self, *args):
        return subprocess.run([sys.executable, str(SCRIPT), *map(str, args)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                              text=True)

    def test_protected_path_aborts_before_changes(self):
        result = self.run_tool(
            "--project-root", self.root, "--archive-root", self.archive,
            "--source", self.root / "cellranger", "--source", self.root / "objects",
            "--protect", self.canonical, "--manifest", self.manifest,
            "--delete-local")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("protected", result.stdout)
        self.assertTrue(self.canonical.exists())
        self.assertTrue((self.root / "cellranger").exists())
        self.assertFalse(self.manifest.exists())

    def test_archive_file_and_symlink_dir_then_delete(self):
        result = self.run_tool(
            "--project-root", self.root, "--archive-root", self.archive,
            "--source", self.root / "extra.bin", "--source", self.root / "cellranger",
            "--protect", self.canonical, "--manifest", self.manifest,
            "--delete-local")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertEqual((self.archive / "extra.bin").read_bytes(), b"extra-data")
        tar_path = self.archive / "cellranger.tar"
        self.assertTrue(tar_path.is_file())
        with tarfile.open(tar_path) as tf:
            names = tf.getnames()
            self.assertIn("cellranger/outs/data.txt", names)
            link = tf.getmember("cellranger/outs/data.link")
            self.assertTrue(link.issym())
        self.assertFalse((self.root / "extra.bin").exists())
        self.assertFalse((self.root / "cellranger").exists())
        self.assertTrue(self.canonical.exists())
        with open(self.manifest, newline="") as fh:
            rows = list(csv.DictReader(fh, delimiter="\t"))
        self.assertEqual(len(rows), 2)
        self.assertEqual({r["kind"] for r in rows}, {"file", "directory_tar"})
        self.assertEqual(rows[0]["bytes"], "10")

    def test_bad_destination_size_keeps_local_source(self):
        self.archive.mkdir()
        (self.archive / "extra.bin").write_bytes(b"wrong")
        result = self.run_tool(
            "--project-root", self.root, "--archive-root", self.archive,
            "--source", self.root / "extra.bin", "--manifest", self.manifest,
            "--delete-local")
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue((self.root / "extra.bin").exists())
        self.assertFalse(self.manifest.exists())

    def test_same_size_destination_is_verified_retry(self):
        self.archive.mkdir()
        (self.archive / "extra.bin").write_bytes(b"extra-data")
        result = self.run_tool(
            "--project-root", self.root, "--archive-root", self.archive,
            "--source", self.root / "extra.bin", "--manifest", self.manifest,
            "--delete-local")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertFalse((self.root / "extra.bin").exists())
        self.assertTrue(self.manifest.exists())

    def test_dry_run_changes_nothing(self):
        result = self.run_tool(
            "--project-root", self.root, "--archive-root", self.archive,
            "--source", self.root / "extra.bin", "--manifest", self.manifest,
            "--dry-run")
        self.assertEqual(result.returncode, 0, result.stdout)
        self.assertIn("PLAN", result.stdout)
        self.assertTrue((self.root / "extra.bin").exists())
        self.assertFalse(self.archive.exists())
        self.assertFalse(self.manifest.exists())

    def test_source_outside_project_refused(self):
        outside = Path(self.tmp.name) / "outside.bin"
        outside.write_bytes(b"x")
        result = self.run_tool(
            "--project-root", self.root, "--archive-root", self.archive,
            "--source", outside, "--manifest", self.manifest)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(outside.exists())


if __name__ == "__main__":
    unittest.main()
