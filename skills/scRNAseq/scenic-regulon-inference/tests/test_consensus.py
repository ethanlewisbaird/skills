"""Synthetic test for scripts/consensus_regulons.py.

Builds five pySCENIC-style ctx tables with known units and checks the
target-set-aware consensus rules. No research objects and no network.
"""

import csv
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "scripts" / "consensus_regulons.py"

HEADER = [
    ["", "", "Enrichment", "Enrichment", "Enrichment", "Enrichment", "Enrichment", "Enrichment", "Enrichment", "Enrichment"],
    ["", "", "AUC", "NES", "MotifSimilarityQvalue", "OrthologousIdentity", "Annotation", "Context", "TargetGenes", "RankAtMax"],
    ["TF", "MotifID", "", "", "", "", "", "", "", ""],
]


def row(tf, sign, targets, motif="m1"):
    context = "frozenset({'activating', 'weight>75.0%'})" if sign == "+" else "frozenset({'repressing', 'weight>75.0%'})"
    genes = "[" + ", ".join(f"('{g}', 1.0)" for g in targets) + "]"
    return [tf, motif, "0.1", "4.0", "0.0", "1.0", "annotated", context, genes, "0.1"]


def write_ctx(path, rows):
    with open(path, "w", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerows(HEADER)
        writer.writerows(rows)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        # TF_A(+): 12 targets in all five runs; g13 only in run 1; duplicate g1.
        # TF_A(-): separate repressing unit in three runs.
        # TF_B(-): 10 targets in three runs.
        # TF_C(+): 5 targets in three runs (below min targets).
        # TF_D(+): present in two runs only (below min runs).
        runs = []
        for i in range(1, 6):
            rows = []
            a_targets = [f"g{j}" for j in range(1, 13)]
            if i == 1:
                a_targets = a_targets + ["g13", "g1"]
            rows.append(row("A", "+", a_targets, motif=f"m{i}"))
            if i <= 3:
                rows.append(row("A", "-", [f"h{j}" for j in range(1, 11)]))
                rows.append(row("B", "-", [f"b{j}" for j in range(1, 11)]))
                rows.append(row("C", "+", [f"c{j}" for j in range(1, 6)]))
            if i <= 2:
                rows.append(row("D", "+", [f"d{j}" for j in range(1, 13)]))
            path = tmp / f"ctx_{i}.csv"
            write_ctx(path, rows)
            runs.append(str(path))

        out_csv = tmp / "consensus.csv"
        subprocess.run(
            [
                sys.executable,
                str(SCRIPT),
                "--ctx",
                *runs,
                "--labels",
                "r1", "r2", "r3", "r4", "r5",
                "--min-runs", "3",
                "--min-targets", "10",
                "--out-gmt", str(tmp / "consensus.gmt"),
                "--out-table", str(out_csv),
                "--out-support", str(tmp / "support.csv"),
                "--out-summary", str(tmp / "summary.txt"),
            ],
            check=True,
            capture_output=True,
            text=True,
        )

        with open(out_csv) as handle:
            table = {r["regulon"]: r for r in csv.DictReader(handle)}

        assert "A(+)" in table, table.keys()
        assert "A(-)" in table, table.keys()
        assert "B(-)" in table, table.keys()
        assert "C(+)" not in table, "minimum-target rule failed"
        assert "D(+)" not in table, "minimum-run rule failed"

        a_plus = table["A(+)"]
        assert a_plus["runs_present"] == "5"
        assert int(a_plus["n_targets"]) == 12, a_plus["n_targets"]
        targets = set(a_plus["targets"].split(";"))
        assert "g13" not in targets, "target seen in one run should be dropped"
        assert len(targets) == 12, "duplicate target inflated the set"

        b = table["B(-)"]
        assert b["sign"] == "-"
        assert b["runs_present"] == "3"
        assert int(b["n_targets"]) == 10

        a_minus = table["A(-)"]
        assert a_minus["sign"] == "-"
        assert set(a_minus["targets"].split(";")) == {f"h{j}" for j in range(1, 11)}

        summary = (tmp / "summary.txt").read_text()
        assert "consensus_regulons=3" in summary, summary

        print("test_consensus: 8 assertions passed")


if __name__ == "__main__":
    main()
