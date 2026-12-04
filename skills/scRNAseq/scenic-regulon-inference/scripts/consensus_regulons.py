"""Build a target-set-aware consensus regulon set from repeated pySCENIC runs.

Each run's ctx table is parsed into (TF, sign, target set) modules. A regulon is
kept when its (TF, sign) appears in at least --min-runs runs, and a target is
kept when it appears in at least half of those runs (and at least two runs).
This avoids averaging a TF's activity across runs that recovered different
target sets, which the old pipeline did.
"""

import argparse
import ast
import itertools
import math
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
import pandas as pd


def parse_ctx(path):
    """Return {run_label: {(tf, sign): set(targets)}} for one ctx CSV."""
    df = pd.read_csv(path, skiprows=3, header=None)
    modules = defaultdict(set)
    for _, row in df.iterrows():
        tf = str(row[0]).strip()
        if not tf or tf == "TF":
            continue
        context = str(row[7])
        if "activating" in context:
            sign = "+"
        elif "repressing" in context:
            sign = "-"
        else:
            continue
        try:
            targets = ast.literal_eval(str(row[8]))
        except (ValueError, SyntaxError):
            continue
        genes = {str(g) for g, _ in targets}
        if genes:
            modules[(tf, sign)].update(genes)
    return dict(modules)


def jaccard(a, b):
    if not a or not b:
        return np.nan
    return len(a & b) / len(a | b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ctx", nargs="+", required=True)
    ap.add_argument("--labels", nargs="+", required=True)
    ap.add_argument("--out-gmt", required=True)
    ap.add_argument("--out-table", required=True)
    ap.add_argument("--out-support", required=True)
    ap.add_argument("--out-summary", required=True)
    ap.add_argument("--min-runs", type=int, default=3)
    ap.add_argument("--min-targets", type=int, default=10)
    args = ap.parse_args()

    assert len(args.ctx) == len(args.labels), "one label per ctx file"

    runs = {label: parse_ctx(path) for path, label in zip(args.ctx, args.labels)}
    keys = sorted({k for modules in runs.values() for k in modules})

    support_rows = []
    consensus_rows = []
    gmt_lines = []

    for key in keys:
        tf, sign = key
        present = [label for label in args.labels if key in runs[label]]
        target_counts = Counter()
        for label in present:
            target_counts.update(runs[label][key])
        min_support = max(2, math.ceil(len(present) / 2))
        consensus = {
            gene for gene, count in target_counts.items() if count >= min_support
        }

        pairwise = [
            jaccard(runs[a][key], runs[b][key])
            for a, b in itertools.combinations(present, 2)
        ]
        median_j = float(np.nanmedian(pairwise)) if pairwise else np.nan

        support_rows.append(
            {
                "tf": tf,
                "sign": sign,
                "runs_present": len(present),
                "runs_total": len(args.labels),
                "runs": ";".join(present),
                "targets_per_run": ";".join(
                    str(len(runs[label][key])) for label in present
                ),
                "median_pairwise_jaccard": median_j,
                "consensus_targets": len(consensus),
                "min_target_support": min_support,
            }
        )

        if len(present) < args.min_runs or len(consensus) < args.min_targets:
            continue

        name = f"{tf}({sign})"
        genes = sorted(consensus)
        gmt_lines.append("\t".join([name, name] + genes))
        consensus_rows.append(
            {
                "regulon": name,
                "tf": tf,
                "sign": sign,
                "runs_present": len(present),
                "runs_total": len(args.labels),
                "n_targets": len(genes),
                "median_pairwise_jaccard": median_j,
                "targets": ";".join(genes),
            }
        )

    Path(args.out_gmt).write_text("\n".join(gmt_lines) + "\n")
    pd.DataFrame(consensus_rows).to_csv(args.out_table, index=False)
    pd.DataFrame(support_rows).to_csv(args.out_support, index=False)

    summary = [
        f"runs={len(args.labels)}",
        f"labels={','.join(args.labels)}",
        f"min_runs={args.min_runs}",
        f"min_targets={args.min_targets}",
        f"tf_sign_units={len(keys)}",
        f"units_in_at_least_min_runs={sum(r['runs_present'] >= args.min_runs for r in support_rows)}",
        f"consensus_regulons={len(consensus_rows)}",
        f"consensus_plus={sum(r['sign'] == '+' for r in consensus_rows)}",
        f"consensus_minus={sum(r['sign'] == '-' for r in consensus_rows)}",
        f"median_targets={np.median([r['n_targets'] for r in consensus_rows]) if consensus_rows else 0}",
        f"median_jaccard={np.nanmedian([r['median_pairwise_jaccard'] for r in consensus_rows]) if consensus_rows else 0}",
    ]
    Path(args.out_summary).write_text("\n".join(summary) + "\n")
    print("\n".join(summary))


if __name__ == "__main__":
    main()
