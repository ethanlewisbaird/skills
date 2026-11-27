#!/usr/bin/env python3
"""Synthetic tests for evaluate_assignments.py.

Covers perfect, merged and split assignments, unmatched transcripts, duplicate
IDs and a cell table without transcript_counts. Run from the skill root:
  python3 tests/test_evaluate_assignments.py
"""

from __future__ import annotations

import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "evaluate_assignments.py"


def write_tables(tmp: Path) -> tuple[Path, Path]:
    ref = pd.DataFrame(
        {
            "transcript_id": [f"t{i}" for i in range(1, 11)],
            "cell_id": ["R1"] * 5 + ["R2"] * 5,
        }
    )
    ref_path = tmp / "reference.parquet"
    ref.to_parquet(ref_path, index=False)
    return ref_path, tmp


def run(ref: Path, method: pd.DataFrame, name: str, tmp: Path, cells=None):
    mpath = tmp / f"{name}.parquet"
    method.to_parquet(mpath, index=False)
    out = tmp / f"{name}.csv"
    cmd = [
        sys.executable,
        str(SCRIPT),
        "--reference",
        str(ref),
        "--method",
        str(mpath),
        "--method-name",
        name,
        "--out",
        str(out),
    ]
    if cells is not None:
        cpath = tmp / f"{name}_cells.parquet"
        cells.to_parquet(cpath, index=False)
        cmd += ["--cells", str(cpath)]
    proc = subprocess.run(cmd, capture_output=True, text=True)
    return proc, out


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td)
        ref, tmp = write_tables(tmp)

        perfect = pd.DataFrame(
            {"transcript_id": [f"t{i}" for i in range(1, 11)], "cell_id": ["M1"] * 5 + ["M2"] * 5}
        )
        proc, out = run(ref, perfect, "perfect", tmp)
        assert proc.returncode == 0, proc.stderr
        row = pd.read_csv(out).iloc[0]
        assert row["purity_weighted"] == 1.0
        assert row["recall_weighted"] == 1.0
        assert row["capture_of_reference_assigned"] == 1.0
        assert row["capture_of_roi_tx"] == 1.0
        assert row["frac_method_cells_split"] == 0.0

        merged = pd.DataFrame(
            {"transcript_id": [f"t{i}" for i in range(1, 11)], "cell_id": ["M1"] * 10}
        )
        proc, out = run(ref, merged, "merged", tmp)
        row = pd.read_csv(out).iloc[0]
        assert row["purity_weighted"] == 0.5
        assert row["recall_weighted"] == 1.0
        assert row["frac_method_cells_split"] == 1.0

        split = pd.DataFrame(
            {
                "transcript_id": [f"t{i}" for i in range(1, 11)],
                "cell_id": ["M1", "M1", "M2", "M2", "M2", "M3", "M3", "M3", "M3", "M3"],
            }
        )
        proc, out = run(ref, split, "split", tmp)
        row = pd.read_csv(out).iloc[0]
        assert row["purity_weighted"] == 1.0
        assert abs(row["recall_weighted"] - 0.8) < 1e-9
        assert row["frac_reference_cells_merged"] == 0.5

        partial = perfect.iloc[:5].copy()
        proc, out = run(ref, partial, "partial", tmp)
        row = pd.read_csv(out).iloc[0]
        assert row["capture_of_reference_assigned"] == 0.5
        assert row["matched_tx"] == 5

        duplicate = pd.concat([perfect, perfect.iloc[[0]]], ignore_index=True)
        proc, _ = run(ref, duplicate, "duplicate", tmp)
        assert proc.returncode != 0
        assert "duplicate transcript_id" in proc.stderr

        cells = pd.DataFrame({"transcript_counts": [5, 5]})
        proc, out = run(ref, perfect, "with_cells", tmp, cells=cells)
        row = pd.read_csv(out).iloc[0]
        assert row["n_cells"] == 2
        assert row["median_tx_per_cell"] == 5

        print("evaluate_assignments: all checks passed")


if __name__ == "__main__":
    main()
