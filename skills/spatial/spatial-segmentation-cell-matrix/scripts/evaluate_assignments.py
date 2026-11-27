#!/usr/bin/env python3
"""Uniform capture and boundary-agreement metrics for one segmentation assignment.

The reference and method tables must have unique transcript_id values and a
cell_id column. Unassigned values are "", UNASSIGNED, "0" or null. The script
joins on transcript_id, builds a sparse contingency by cell pair, and writes one
row of metrics. It reports capture against two denominators: all reference rows
(`capture_of_roi_tx`) and rows assigned to a reference cell
(`capture_of_reference_assigned`). It does not compute marker coherence.

Usage:
  python evaluate_assignments.py --reference ref.parquet --method method.parquet \
      --cells method_cells.parquet --method-name cellpose --out metrics.csv
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
import pandas as pd

UNASSIGNED = {"", "UNASSIGNED", "0", "nan", "None"}


def read_cells(path: Path) -> pd.DataFrame:
    if path.suffix == ".parquet":
        return pd.read_parquet(path, columns=["transcript_id", "cell_id"])
    return pd.read_csv(path, usecols=["transcript_id", "cell_id"])


def clean(df: pd.DataFrame, label: str) -> pd.DataFrame:
    if not {"transcript_id", "cell_id"}.issubset(df.columns):
        sys.exit(f"{label}: need transcript_id and cell_id columns")
    df = df.copy()
    df["cell_id"] = df["cell_id"].astype(str)
    df = df.loc[~df["cell_id"].isin(UNASSIGNED) & df["cell_id"].notna()]
    dup = int(df["transcript_id"].duplicated().sum())
    if dup:
        sys.exit(f"{label}: {dup} duplicate transcript_id values; assignment must be unique")
    return df


def cell_level(path: Path | None) -> dict:
    if path is None or not path.exists():
        return {}
    if path.suffix == ".parquet":
        cols = pd.read_parquet(path).columns
        frame = pd.read_parquet(path)
    else:
        frame = pd.read_csv(path)
        cols = frame.columns
    out = {"n_cells": int(len(frame))}
    if "transcript_counts" in cols:
        tx = frame["transcript_counts"].to_numpy()
        out.update(
            median_tx_per_cell=float(np.median(tx)),
            mean_tx_per_cell=float(tx.mean()),
            total_assigned_tx=int(tx.sum()),
        )
    return out


def metrics(reference: pd.DataFrame, method: pd.DataFrame) -> dict:
    ref = reference.rename(columns={"cell_id": "xcell"})
    met = method.rename(columns={"cell_id": "mcell"})
    joined = ref.merge(met, on="transcript_id", how="inner")
    if joined.empty:
        return {
            "matched_tx": 0,
            "n_method_cells": 0,
            "n_reference_cells": int(ref["xcell"].nunique()),
            "purity_weighted": np.nan,
            "recall_weighted": np.nan,
            "purity_median": np.nan,
            "recall_median": np.nan,
            "frac_method_cells_split": np.nan,
            "frac_reference_cells_merged": np.nan,
        }

    cont = joined.groupby(["mcell", "xcell"], observed=True).size().reset_index(name="n")
    mt = cont.groupby("mcell", observed=True)["n"].agg(["sum", "max"])
    xt = cont.groupby("xcell", observed=True)["n"].agg(["sum", "max"])
    matched = int(mt["sum"].sum())

    return {
        "matched_tx": matched,
        "n_method_cells": int(mt.shape[0]),
        "n_reference_cells": int(xt.shape[0]),
        "purity_weighted": float(mt["max"].sum() / matched),
        "recall_weighted": float(xt["max"].sum() / matched),
        "purity_median": float((mt["max"] / mt["sum"]).median()),
        "recall_median": float((xt["max"] / xt["sum"]).median()),
        "frac_method_cells_split": float((mt["max"] / mt["sum"] < 0.9).mean()),
        "frac_reference_cells_merged": float((xt["max"] / xt["sum"] < 0.9).mean()),
    }


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[1].strip())
    p.add_argument("--reference", required=True, type=Path)
    p.add_argument("--method", required=True, type=Path)
    p.add_argument("--cells", type=Path, default=None)
    p.add_argument("--method-name", required=True)
    p.add_argument("--out", required=True, type=Path)
    p.add_argument("--notes", default="")
    args = p.parse_args()

    ref_raw = read_cells(args.reference)
    ref_total = int(len(ref_raw))
    ref = clean(ref_raw, "reference")
    met = clean(read_cells(args.method), "method")
    ref_assigned = int(len(ref))
    met_assigned = int(len(met))
    m = metrics(ref, met)

    row = {
        "method": args.method_name,
        "roi_total_tx": ref_total,
        "reference_assigned_tx": ref_assigned,
        "method_assigned_tx": met_assigned,
        "capture_of_roi_tx": float(m["matched_tx"] / ref_total)
        if ref_total
        else np.nan,
        "capture_of_reference_assigned": float(m["matched_tx"] / ref_assigned)
        if ref_assigned
        else np.nan,
        "method_assigned_vs_reference": float(met_assigned / ref_assigned)
        if ref_assigned
        else np.nan,
    }
    row.update(cell_level(args.cells))
    row.update(m)
    row["notes"] = args.notes

    out = pd.DataFrame([row])
    if args.out.exists():
        old = pd.read_csv(args.out)
        old = old.loc[old["method"] != args.method_name]
        out = pd.concat([old, out], ignore_index=True, sort=False)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(args.out, index=False)
    print(out.to_string(index=False))


if __name__ == "__main__":
    main()
