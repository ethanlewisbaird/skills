"""Make a stratified pilot loom and a permuted negative-control loom.

The pilot is used to time GRNBoost2 before the full runs. The permuted loom
preserves each gene's marginal distribution but destroys co-expression, so the
pipeline should recover few or no motif-supported regulons from it.
"""

import argparse
from pathlib import Path

import loompy
import numpy as np
import pandas as pd

META = ["CellID", "sample_id", "batch", "genotype", "dataset_role", "cluster"]
DEFAULT_META = ",".join(META)


def write_loom(path, matrix, genes, col_attrs):
    col_attrs = {
        k: (v.astype(str) if v.dtype == object else v) for k, v in col_attrs.items()
    }
    loompy.create(
        path,
        layers={"": matrix.astype(np.float32)},
        row_attrs={"Gene": genes.astype(str)},
        col_attrs=col_attrs,
    )


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--loom", required=True)
    ap.add_argument("--out-pilot", required=True)
    ap.add_argument("--out-permuted", required=True)
    ap.add_argument("--out-cells", required=True)
    ap.add_argument("--per-cluster", type=int, default=100)
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--meta", default=DEFAULT_META)
    args = ap.parse_args()
    meta = [c.strip() for c in args.meta.split(",") if c.strip()]

    rng = np.random.default_rng(args.seed)
    with loompy.connect(args.loom, validate=False) as ds:
        genes = np.asarray(ds.ra.Gene)
        col_attrs = {k: np.asarray(ds.ca[k]) for k in meta}
        clusters = col_attrs["cluster"]
        selected = []
        for cl in np.unique(clusters):
            idx = np.flatnonzero(clusters == cl)
            take = min(args.per_cluster, len(idx))
            selected.extend(rng.choice(idx, size=take, replace=False).tolist())
        selected = np.sort(np.array(selected))
        matrix = ds[:, selected]

    pilot_attrs = {k: v[selected] for k, v in col_attrs.items()}
    write_loom(args.out_pilot, matrix, genes, pilot_attrs)

    permuted = np.empty_like(matrix)
    for i in range(matrix.shape[0]):
        permuted[i] = rng.permutation(matrix[i])
    write_loom(args.out_permuted, permuted, genes, pilot_attrs)

    cells = pd.DataFrame(pilot_attrs)
    cells.to_csv(args.out_cells, index=False)

    print(f"pilot cells={matrix.shape[1]} genes={matrix.shape[0]}")
    print(f"pilot={args.out_pilot}")
    print(f"permuted={args.out_permuted}")
    print("cluster counts=" + "; ".join(
        f"{k}={v}" for k, v in zip(*np.unique(pilot_attrs["cluster"], return_counts=True))
    ))
    print(f"row_sum_correlation={np.corrcoef(matrix.sum(1), permuted.sum(1))[0,1]:.6f}")


if __name__ == "__main__":
    main()
