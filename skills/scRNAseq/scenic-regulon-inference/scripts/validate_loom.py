"""Validate the SCENIC loom before any expensive inference.

Checks the matrix, cell/gene identity, database coverage and TF coverage, and
writes a report plus the lists of genes/TFs absent from the motif database.
"""

import argparse
from pathlib import Path

import loompy
import numpy as np
import pandas as pd
import pyarrow.feather as feather


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loom", required=True)
    ap.add_argument("--genes", required=True)
    ap.add_argument("--cells", required=True)
    ap.add_argument("--feather", required=True)
    ap.add_argument("--tfs", required=True)
    ap.add_argument("--report", required=True)
    ap.add_argument("--missing_tfs", required=True)
    ap.add_argument("--missing_genes", required=True)
    ap.add_argument(
        "--required-cols",
        default="CellID",
        help="comma-separated column attributes that must be present",
    )
    args = ap.parse_args()
    required_cols = [c.strip() for c in args.required_cols.split(",") if c.strip()]

    genes = pd.read_csv(args.genes)["gene"].astype(str).to_numpy()
    cells = pd.read_csv(args.cells)["cell"].astype(str).to_numpy()
    tf = [line.strip() for line in open(args.tfs) if line.strip()]
    db_genes = set(
        feather.read_table(args.feather, memory_map=True).column_names
    )

    lines = []
    with loompy.connect(args.loom, validate=False) as ds:
        lines.append(f"loom={args.loom}")
        lines.append(f"shape={ds.shape[0]} genes x {ds.shape[1]} cells")
        lines.append(f"layers={list(ds.layers)}")
        lines.append(f"row_attrs={list(ds.ra.keys())}")
        lines.append(f"col_attrs={list(ds.ca.keys())}")

        assert list(ds.ra.Gene) == list(genes), "gene order differs from genes.csv"
        assert list(ds.ca.CellID) == list(cells), "cell order differs from cells.csv"
        assert len(set(genes)) == len(genes), "duplicate genes"
        assert len(set(cells)) == len(cells), "duplicate cells"

        matrix = ds[:, :]
        lines.append(f"dtype={matrix.dtype}")
        lines.append(f"min={float(np.nanmin(matrix)):.6f}")
        lines.append(f"max={float(np.nanmax(matrix)):.6f}")
        lines.append(f"nnz={int(np.count_nonzero(matrix))}")
        lines.append(
            f"density_pct={100.0 * np.count_nonzero(matrix) / matrix.size:.3f}"
        )
        assert np.isfinite(matrix).all(), "non-finite values"
        assert matrix.min() >= 0, "negative expression"
        assert matrix.max() < 50, "expression looks like raw counts"

        col_sums = np.asarray(matrix.sum(axis=0)).ravel()
        lines.append(f"empty_cells={int((col_sums == 0).sum())}")
        row_sums = np.asarray(matrix.sum(axis=1)).ravel()
        lines.append(f"empty_genes={int((row_sums == 0).sum())}")
        assert (col_sums > 0).all(), "cells with zero total expression"

        for col in required_cols:
            assert col in ds.ca.keys(), f"missing column attribute {col}"
        for col in required_cols:
            if col == "CellID":
                continue
            values, counts = np.unique(ds.ca[col], return_counts=True)
            lines.append(
                "col_attr_"
                + col
                + "="
                + "; ".join(f"{v}={c}" for v, c in zip(values, counts))
            )

    in_db = np.array([g in db_genes for g in genes])
    lines.append(f"genes_in_motif_db={in_db.sum()} of {len(genes)}")
    lines.append(f"genes_absent_motif_db={int((~in_db).sum())}")
    missing_genes = sorted(set(genes[~in_db]))
    Path(args.missing_genes).write_text("\n".join(missing_genes) + "\n")

    tf_present = np.array([g in set(genes) for g in tf])
    lines.append(f"tfs_in_list={len(tf)}")
    lines.append(f"tfs_present_in_loom={int(tf_present.sum())}")
    lines.append(f"tfs_absent_from_loom={int((~tf_present).sum())}")
    missing_tfs = sorted(set(np.array(tf)[~tf_present]))
    Path(args.missing_tfs).write_text("\n".join(missing_tfs) + "\n")

    lines.append(f"tf_in_motif_db={sum(g in db_genes for g in np.array(tf)[tf_present])}")

    text = "\n".join(lines) + "\n"
    Path(args.report).write_text(text)
    print(text)


if __name__ == "__main__":
    main()
