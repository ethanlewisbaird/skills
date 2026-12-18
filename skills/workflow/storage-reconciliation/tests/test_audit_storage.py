#!/usr/bin/env python3
"""Synthetic tests for audit_storage.py; no research objects or network."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "audit_storage.py"


class AuditStorageTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name) / "project"
        self.root.mkdir()
        (self.root / "README.md").write_text("Accepted central object: objects/central.rds\n")
        (self.root / "objects").mkdir()
        (self.root / "objects" / "central.rds").write_bytes(b"c" * 20)
        (self.root / "big_a.bin").write_bytes(b"a" * (2 * 1024 * 1024))
        (self.root / "big_b.bin").write_bytes(b"b" * (2 * 1024 * 1024))
        (self.root / "script.R").write_text("# old root /old/data/path\nprint(1)\n")
        (self.root / ".git").mkdir()
        (self.root / ".git" / "config").write_text("[remote]\n\turl = /old/data/path\n")

    def tearDown(self):
        self.tmp.cleanup()

    def run_audit(self, root, *extra):
        result = subprocess.run([sys.executable, str(SCRIPT), str(root), "--json", *extra],
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True)
        return result.returncode, json.loads(result.stdout)

    def test_reports_large_duplicate_candidate_and_stale_paths(self):
        code, data = self.run_audit(self.root, "--large-mib", "1",
                                    "--stale-pattern", "/old/data")
        self.assertEqual(code, 0)
        result = data[0]
        self.assertEqual(len(result["large_files"]), 2)
        self.assertEqual(len(result["size_duplicate_groups"]), 1)
        self.assertFalse(result["missing_canonical_readme"])
        self.assertEqual(len(result["stale_path_hits"]), 1)
        self.assertTrue(result["stale_path_hits"][0]["path"].endswith("script.R"))

    def test_missing_canonical_readme_and_fail_flag(self):
        (self.root / "README.md").write_text("# Project\n")
        code, data = self.run_audit(self.root, "--large-mib", "1",
                                    "--stale-pattern", "/old/data",
                                    "--fail-on-findings")
        self.assertEqual(code, 1)
        self.assertTrue(data[0]["missing_canonical_readme"])

    def test_clean_project_passes(self):
        for name in ("big_a.bin", "big_b.bin", "script.R"):
            (self.root / name).unlink()
        code, data = self.run_audit(self.root, "--large-mib", "1",
                                    "--stale-pattern", "/old/data",
                                    "--fail-on-findings")
        self.assertEqual(code, 0)
        self.assertEqual(data[0]["large_files"], [])
        self.assertEqual(data[0]["size_duplicate_groups"], [])
        self.assertEqual(data[0]["stale_path_hits"], [])
        self.assertFalse(data[0]["missing_canonical_readme"])


if __name__ == "__main__":
    unittest.main()
