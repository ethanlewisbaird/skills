#!/usr/bin/env python3
"""Audit a Xenium run directory or bundle before segmentation.

Reports transcript schema and sampled extent, DAPI shape/pixel size/compression,
subset offsets, default boundary presence and panel size. It does not decode the
full DAPI; it reports whether the codec is available.

Usage:
  python check_platform_inputs.py --xenium-dir /path/to/outs --out audit.json
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pyarrow.parquet as pq


def transcript_audit(path: Path, sample_rows: int = 1_000_000) -> dict:
    pf = pq.ParquetFile(path)
    names = pf.schema_arrow.names
    out = {"path": str(path), "rows": pf.metadata.num_rows, "columns": names}
    need = {"feature_name", "is_gene", "qv", "x_location", "y_location"}
    if not need.issubset(names):
        out["error"] = f"missing columns: {sorted(need - set(names))}"
        return out
    cols = ["feature_name", "is_gene", "qv", "x_location", "y_location"]
    batch = next(pf.iter_batches(batch_size=sample_rows, columns=cols)).to_pandas()
    out.update(
        sampled_rows=int(len(batch)),
        sampled_features=int(batch["feature_name"].nunique()),
        sampled_gene_fraction=float(batch["is_gene"].mean()),
        sampled_qv20_fraction=float((batch["qv"] >= 20).mean()),
        x_min=float(batch["x_location"].min()),
        x_max=float(batch["x_location"].max()),
        y_min=float(batch["y_location"].min()),
        y_max=float(batch["y_location"].max()),
    )
    return out


def image_audit(path: Path) -> dict:
    if not path.exists():
        return {"path": str(path), "error": "missing"}
    import tifffile

    with tifffile.TiffFile(path) as tif:
        page = tif.pages[0]
        out = {
            "path": str(path),
            "shape": list(page.shape),
            "dtype": str(page.dtype),
            "compression": str(page.compression),
        }
        try:
            ome = tif.ome_metadata or ""
            for key in ("PhysicalSizeX", "PhysicalSizeY"):
                marker = f'{key}="'
                if marker in ome:
                    out[key.lower()] = ome.split(marker, 1)[1].split('"', 1)[0]
        except Exception:
            pass
    try:
        import imagecodecs  # noqa: F401

        out["imagecodecs"] = True
    except ImportError:
        out["imagecodecs"] = False
    return out


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1].strip())
    p.add_argument("--xenium-dir", required=True, type=Path)
    p.add_argument("--out", type=Path, default=None)
    args = p.parse_args()

    d = args.xenium_dir
    report = {"directory": str(d)}
    report["transcripts"] = (
        transcript_audit(d / "transcripts.parquet")
        if (d / "transcripts.parquet").exists()
        else {"error": "missing transcripts.parquet"}
    )
    report["dapi"] = image_audit(d / "morphology_focus" / "ch0000_dapi.ome.tif")
    offsets = d / "subset_offsets.json"
    report["offsets"] = json.loads(offsets.read_text()) if offsets.exists() else {"error": "missing"}
    boundaries = d / "cell_boundaries.parquet"
    if boundaries.exists():
        pf = pq.ParquetFile(boundaries)
        report["cell_boundaries"] = {
            "rows": pf.metadata.num_rows,
            "columns": pf.schema_arrow.names,
        }
    else:
        report["cell_boundaries"] = {"error": "missing"}
    panel = d / "gene_panel.json"
    if panel.exists():
        data = json.loads(panel.read_text())
        targets = data.get("payload", {}).get("targets", [])
        report["panel_targets"] = len(targets)
    else:
        report["panel_targets"] = None

    text = json.dumps(report, indent=2)
    print(text)
    if args.out is not None:
        args.out.write_text(text + "\n")


if __name__ == "__main__":
    main()
