#!/usr/bin/env python3
"""Synthetic test for check_platform_inputs.py.

Builds a minimal Xenium-like directory and checks the audit handles a present
DAPI, a small transcript table, offsets and a boundary table, then checks the
missing-input report.

  python3 tests/test_check_platform_inputs.py
"""

from __future__ import annotations

import json
import subprocess
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
import tifffile

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts" / "check_platform_inputs.py"


def main() -> None:
    with tempfile.TemporaryDirectory() as td:
        tmp = Path(td) / "xenium"
        (tmp / "morphology_focus").mkdir(parents=True)
        pd.DataFrame(
            {
                "feature_name": ["GeneA", "GeneA", "GeneB"],
                "is_gene": [True, True, True],
                "qv": [40.0, 20.0, 10.0],
                "x_location": [0.0, 1.0, 2.0],
                "y_location": [0.0, 1.0, 2.0],
            }
        ).to_parquet(tmp / "transcripts.parquet", index=False)
        tifffile.imwrite(tmp / "morphology_focus" / "ch0000_dapi.ome.tif", np.zeros((32, 32), np.uint16))
        (tmp / "subset_offsets.json").write_text(json.dumps({"x_offset_um": 1.0, "y_offset_um": 2.0}))
        pd.DataFrame(
            {"cell_id": ["c1"], "vertex_x": [0.0], "vertex_y": [0.0]}
        ).to_parquet(tmp / "cell_boundaries.parquet", index=False)

        out = Path(td) / "audit.json"
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--xenium-dir", str(tmp), "--out", str(out)],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0, proc.stderr
        report = json.loads(out.read_text())
        assert report["transcripts"]["rows"] == 3
        assert report["transcripts"]["sampled_features"] == 2
        assert report["dapi"]["shape"] == [32, 32]
        assert report["offsets"]["x_offset_um"] == 1.0
        assert report["cell_boundaries"]["rows"] == 1

        empty = Path(td) / "empty"
        empty.mkdir()
        proc = subprocess.run(
            [sys.executable, str(SCRIPT), "--xenium-dir", str(empty)],
            capture_output=True,
            text=True,
        )
        assert proc.returncode == 0
        assert "missing transcripts.parquet" in proc.stdout

        print("check_platform_inputs: all checks passed")


if __name__ == "__main__":
    main()
