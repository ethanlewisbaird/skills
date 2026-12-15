import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/check_run_record.py"
SPEC = importlib.util.spec_from_file_location("check_run_record", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


def valid_record():
    return {
        "question": "Does the retained checkpoint reproduce the accepted result?",
        "approval": {
            "approver": "Ethan Lewis Baird",
            "date": "2026-12-15",
            "plan": "logs/plan.md",
        },
        "command": "python code/run_stage.py --seed 42",
        "commit": {"git": "0123456789abcdef", "uncommitted_source_changes": ""},
        "inputs": [{"path": "objects/input.rds", "version": "2026-12-14"}],
        "parameters": {"seed": 42},
        "environment": {"record": "logs/environment.txt"},
        "execution": {
            "backend": "slurm_persistent",
            "persistent_session": "analysis-r",
            "slurm_job_id": "50001",
        },
        "status": {"state": "completed", "reason": ""},
    }


class RunRecordTests(unittest.TestCase):
    def setUp(self):
        self.record = valid_record()

    def assert_error(self, fragment):
        errors = MODULE.validate_record(self.record)
        self.assertTrue(any(fragment in error for error in errors), errors)

    def test_valid_slurm_record(self):
        self.assertEqual(MODULE.validate_record(self.record), [])

    def test_missing_persistent_session_rejected(self):
        self.record["execution"]["persistent_session"] = ""
        self.assert_error("execution.persistent_session")

    def test_missing_slurm_job_rejected(self):
        self.record["execution"]["slurm_job_id"] = ""
        self.assert_error("execution.slurm_job_id")

    def test_valid_unscheduled_record(self):
        self.record["execution"] = {
            "backend": "unscheduled",
            "persistent_session": "gpu-controller",
            "slurm_job_id": None,
            "backend_detail": "GPU workstation; no scheduler",
            "exemption": "Training requires the workstation GPU",
            "approval_reference": "D11",
        }
        self.assertEqual(MODULE.validate_record(self.record), [])

    def test_unscheduled_missing_exemption_rejected(self):
        self.record["execution"] = {
            "backend": "unscheduled",
            "persistent_session": "gpu-controller",
            "slurm_job_id": None,
            "backend_detail": "GPU workstation; no scheduler",
            "exemption": "",
            "approval_reference": "D11",
        }
        self.assert_error("execution.exemption")

    def test_unscheduled_missing_approval_rejected(self):
        self.record["execution"] = {
            "backend": "unscheduled",
            "persistent_session": "gpu-controller",
            "slurm_job_id": None,
            "backend_detail": "GPU workstation; no scheduler",
            "exemption": "Training requires the workstation GPU",
            "approval_reference": "",
        }
        self.assert_error("execution.approval_reference")

    def test_valid_file_utility_exemption(self):
        self.record["execution"] = {
            "backend": "file_utility",
            "exemption": "Metadata-only check; no research object loaded",
        }
        self.assertEqual(MODULE.validate_record(self.record), [])

    def test_file_utility_requires_exemption(self):
        self.record["execution"] = {"backend": "file_utility", "exemption": ""}
        self.assert_error("execution.exemption")

    def test_missing_seed_rejected(self):
        del self.record["parameters"]["seed"]
        self.assert_error("parameters.seed")

    def test_failed_status_requires_reason(self):
        self.record["status"] = {"state": "failed", "reason": ""}
        self.assert_error("status.reason")

    def test_missing_uncommitted_source_declaration_rejected(self):
        del self.record["commit"]["uncommitted_source_changes"]
        self.assert_error("commit.uncommitted_source_changes")

    def test_cli_rejects_bad_record_without_modifying_input(self):
        self.record["execution"]["persistent_session"] = ""
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            path.write_text(json.dumps(self.record, indent=2) + "\n")
            before = hashlib.sha256(path.read_bytes()).hexdigest()
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path)],
                text=True,
                capture_output=True,
                check=False,
            )
            report = json.loads(result.stdout)
            self.assertEqual(result.returncode, 1, result.stderr)
            self.assertFalse(report["valid"])
            self.assertIn("execution.persistent_session", " ".join(report["errors"]))
            self.assertEqual(hashlib.sha256(path.read_bytes()).hexdigest(), before)

    def test_cli_accepts_valid_record(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            path.write_text(json.dumps(self.record))
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertTrue(json.loads(result.stdout)["valid"])

    def test_cli_malformed_json_has_controlled_exit(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "run.json"
            path.write_text("{not json")
            result = subprocess.run(
                [sys.executable, str(SCRIPT), str(path)],
                text=True,
                capture_output=True,
                check=False,
            )
            self.assertEqual(result.returncode, 2)
            self.assertFalse(json.loads(result.stdout)["valid"])


if __name__ == "__main__":
    unittest.main()
