#!/usr/bin/env python3
"""Validate one implement-plan JSON run record without loading research data."""

import argparse
import json
import sys
from pathlib import Path


REQUIRED_FIELDS = (
    "question",
    "approval",
    "command",
    "commit",
    "inputs",
    "parameters",
    "environment",
    "execution",
    "status",
)


def present(value):
    if isinstance(value, str):
        return bool(value.strip())
    if isinstance(value, (list, tuple)):
        return bool(value) and all(present(item) for item in value)
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return True
    return False


def blank(value):
    return value is None or (isinstance(value, str) and not value.strip())


def require(record, key, label, errors):
    if not present(record.get(key)):
        errors.append(f"{label} is required")


def validate_record(record):
    errors = []
    if not isinstance(record, dict):
        return ["top level must be a JSON object"]

    for field in REQUIRED_FIELDS:
        if field not in record:
            errors.append(f"missing field: {field}")

    require(record, "question", "question", errors)

    approval = record.get("approval", {})
    if isinstance(approval, dict):
        require(approval, "approver", "approval.approver", errors)
        require(approval, "date", "approval.date", errors)
        require(approval, "plan", "approval.plan", errors)
    else:
        errors.append("approval must be an object")

    if "command" in record and not present(record["command"]):
        errors.append("command must be a non-empty string or list")

    commit = record.get("commit", {})
    if isinstance(commit, dict):
        require(commit, "git", "commit.git", errors)
        if "uncommitted_source_changes" not in commit:
            errors.append("commit.uncommitted_source_changes is required; use an empty string when clean")
    else:
        errors.append("commit must be an object")

    inputs = record.get("inputs", [])
    if not isinstance(inputs, list) or not inputs:
        errors.append("inputs must be a non-empty list")
    else:
        for index, item in enumerate(inputs):
            if not isinstance(item, dict):
                errors.append(f"inputs[{index}] must be an object")
                continue
            require(item, "path", f"inputs[{index}].path", errors)
            require(item, "version", f"inputs[{index}].version", errors)

    parameters = record.get("parameters", {})
    if isinstance(parameters, dict):
        if "seed" not in parameters:
            errors.append("parameters.seed is required; use null when no random procedure was used")
    else:
        errors.append("parameters must be an object")

    environment = record.get("environment", {})
    if isinstance(environment, dict):
        require(environment, "record", "environment.record", errors)
    else:
        errors.append("environment must be an object")

    status = record.get("status", {})
    if isinstance(status, dict):
        state = status.get("state")
        if state not in {"completed", "failed", "partial"}:
            errors.append("status.state must be completed, failed or partial")
        if state in {"failed", "partial"}:
            require(status, "reason", "status.reason", errors)
    else:
        errors.append("status must be an object")

    execution = record.get("execution", {})
    if not isinstance(execution, dict):
        errors.append("execution must be an object")
        return errors

    backend = execution.get("backend")
    if backend == "slurm_persistent":
        require(execution, "persistent_session", "execution.persistent_session", errors)
        require(execution, "slurm_job_id", "execution.slurm_job_id", errors)
    elif backend == "unscheduled":
        require(execution, "persistent_session", "execution.persistent_session", errors)
        require(execution, "backend_detail", "execution.backend_detail", errors)
        require(execution, "exemption", "execution.exemption", errors)
        require(execution, "approval_reference", "execution.approval_reference", errors)
        if not blank(execution.get("slurm_job_id")):
            errors.append("execution.slurm_job_id must be empty for unscheduled execution")
    elif backend == "file_utility":
        require(execution, "exemption", "execution.exemption", errors)
    else:
        errors.append("execution.backend must be slurm_persistent, unscheduled or file_utility")

    return errors


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", type=Path)
    args = parser.parse_args()
    try:
        record = json.loads(args.record.read_text())
        errors = validate_record(record)
        exit_code = 1 if errors else 0
    except (OSError, json.JSONDecodeError) as error:
        errors = [str(error)]
        exit_code = 2
    print(json.dumps({
        "record": str(args.record),
        "valid": not errors,
        "errors": errors,
    }, indent=2))
    return exit_code


if __name__ == "__main__":
    sys.exit(main())
