"""Synthetic tests for the nanoCT 3D epigenetic landscape helpers.

No research objects, network or Slurm allocation are used. The only external
files are tiny synthetic CSV/fragment fixtures in a temporary directory.
"""

from __future__ import annotations

import csv
import gzip
import os
import sys
import tempfile
import unittest

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.abspath(os.path.join(HERE, "..", "scripts"))
if SCRIPTS not in sys.path:
    sys.path.insert(0, SCRIPTS)

import landscape_3d as l3d  # noqa: E402


class RegionParsingTests(unittest.TestCase):
    def test_parse_direct_region_normalises_chr_prefix(self):
        row = l3d.parse_region_spec("chr2L:8822257-8822506")
        self.assertEqual(row["chrom"], "2L")
        self.assertEqual(row["name"], "2L_8822257_8822506")
        self.assertEqual((row["start"], row["end"]), (8822257, 8822506))
        self.assertIsNone(row["rna_gene"])

    def test_parse_direct_region_rejects_bad_syntax_and_intervals(self):
        for spec in ("2L:10-10", "2L:11-10", "2L:-1-10", "2L:1.0-2", "2L", "2L:1-"):
            with self.subTest(spec=spec):
                with self.assertRaises(ValueError):
                    l3d.parse_region_spec(spec)

    def test_csv_reads_optional_rna_gene_and_normalises_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "regions.csv")
            with open(path, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["name", "chrom", "start", "end", "rna_gene"])
                writer.writerow(["scrt", "chr3L", "100", "200", "scrt"])
                writer.writerow(["plain", "2L", "50", "60", ""])
            rows = l3d.read_regions_csv(path)
            self.assertEqual([row["name"] for row in rows], ["scrt", "plain"])
            self.assertEqual(rows[0]["chrom"], "3L")
            self.assertEqual(rows[0]["rna_gene"], "scrt")
            self.assertIsNone(rows[1]["rna_gene"])

    def test_csv_rejects_duplicate_names_and_unknown_columns(self):
        with tempfile.TemporaryDirectory() as tmp:
            duplicate = os.path.join(tmp, "duplicate.csv")
            with open(duplicate, "w", newline="", encoding="utf-8") as handle:
                writer = csv.writer(handle)
                writer.writerow(["name", "chrom", "start", "end"])
                writer.writerow(["same", "2L", "1", "2"])
                writer.writerow(["same", "2L", "3", "4"])
            with self.assertRaisesRegex(ValueError, "duplicate region name"):
                l3d.read_regions_csv(duplicate)

            unknown = os.path.join(tmp, "unknown.csv")
            with open(unknown, "w", newline="", encoding="utf-8") as handle:
                handle.write("name,chrom,start,end,gene\n")
                handle.write("x,2L,1,2,nvy\n")
            with self.assertRaisesRegex(ValueError, "unknown columns"):
                l3d.read_regions_csv(unknown)

    def test_csv_rejects_non_integer_coordinate(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "bad.csv")
            with open(path, "w", newline="", encoding="utf-8") as handle:
                handle.write("name,chrom,start,end\n")
                handle.write("x,2L,1.0,2\n")
            with self.assertRaisesRegex(ValueError, "non-negative integers"):
                l3d.read_regions_csv(path)


class FragmentAndBarcodeTests(unittest.TestCase):
    def _make_fragment_index(self, directory):
        import pysam

        plain = os.path.join(directory, "fragments.tsv")
        gz = plain + ".gz"
        with open(plain, "w", encoding="utf-8") as handle:
            handle.write("# synthetic fragments\n")
            handle.write("2L\t100\t200\tbc1\t1\t+\n")
            handle.write("2L\t150\t250\tbc2\t1\t-\n")
            handle.write("2L\t300\t400\tbc1\t1\t+\n")
            handle.write("3R\t10\t20\tbc3\t1\t+\n")
        pysam.tabix_compress(plain, gz, force=True)
        pysam.tabix_index(gz, seq_col=0, start_col=1, end_col=2, force=True, keep_original=True)
        return gz

    def test_fragment_count_handles_chr_prefix_and_zero_intervals(self):
        with tempfile.TemporaryDirectory() as tmp:
            fragments = self._make_fragment_index(tmp)
            counts = l3d.count_fragments(fragments, "chr2L", 100, 250)
            self.assertEqual(counts, {"bc1": 1, "bc2": 1})
            self.assertEqual(l3d.count_fragments(fragments, "2L", 500, 600), {})

    def test_fragment_count_rejects_missing_chromosome(self):
        with tempfile.TemporaryDirectory() as tmp:
            fragments = self._make_fragment_index(tmp)
            with self.assertRaisesRegex(ValueError, "absent from"):
                l3d.count_fragments(fragments, "4", 1, 2)

    def test_fragment_totals_skip_headers_and_malformed_lines_fail(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, "fragments.tsv.gz")
            with gzip.open(path, "wt", encoding="utf-8") as handle:
                handle.write("#header\n")
                handle.write("2L\t3\t4\tbc2\t1\t+\n")
                handle.write("2L\t1\t2\tbc1\t1\t+\n")
                handle.write("2L\t5\t6\tbc2\t1\t+\n")
            self.assertEqual(l3d.fragment_totals(path), {"bc1": 1, "bc2": 2})

            bad = os.path.join(tmp, "bad.tsv.gz")
            with gzip.open(bad, "wt", encoding="utf-8") as handle:
                handle.write("2L\t1\n")
            with self.assertRaisesRegex(ValueError, "malformed fragment"):
                l3d.fragment_totals(bad)

    def test_barcode_overlap_rejects_zero_overlap_and_duplicates(self):
        report = l3d.barcode_overlap(["a", "b", "c"], ["a", "b", "z"])
        self.assertEqual(report["n_overlap"], 2)
        self.assertAlmostEqual(report["fraction"], 2 / 3)
        with self.assertRaisesRegex(ValueError, "no cell barcode overlaps"):
            l3d.barcode_overlap(["a"], ["z"])
        with self.assertRaisesRegex(ValueError, "duplicates"):
            l3d.barcode_overlap(["a", "a"], ["a"])


class SignalMathTests(unittest.TestCase):
    def test_compute_ep_direction_and_zero(self):
        ep = l3d.compute_ep(
            np.array([100.0, 0.0, 0.0]),
            np.array([0.0, 100.0, 0.0]),
            np.array([1e6, 1e6, 1e6]),
            np.array([1e6, 1e6, 1e6]),
        )
        self.assertGreater(ep[0], 0)
        self.assertLess(ep[1], 0)
        self.assertEqual(ep[2], 0.0)
        self.assertAlmostEqual(ep[0], np.log1p(100.0))
        self.assertAlmostEqual(ep[1], -np.log1p(100.0))

    def test_compute_ep_rejects_negative_or_mismatched_inputs(self):
        with self.assertRaises(ValueError):
            l3d.compute_ep([1], [1], [1], [1, 2])
        with self.assertRaises(ValueError):
            l3d.compute_ep([-1], [1], [1], [1])

    def test_shrink_to_cluster_mean_zero_count_and_order_invariant(self):
        ep = np.array([1.0, 2.0, 3.0, 4.0])
        n = np.array([0.0, 30.0, 0.0, 3.0])
        labels = ["A", "A", "B", "B"]
        shrunk = l3d.shrink_to_cluster_mean(ep, n, labels, k=3.0)
        self.assertAlmostEqual(shrunk[0], 1.5)
        self.assertAlmostEqual(shrunk[1], (30.0 / 33.0) * 2.0 + (3.0 / 33.0) * 1.5)
        self.assertAlmostEqual(shrunk[2], 3.5)
        self.assertAlmostEqual(shrunk[3], 3.75)

        order = np.array([2, 0, 3, 1])
        shuffled = l3d.shrink_to_cluster_mean(ep[order], n[order], np.array(labels)[order], k=3.0)
        restored = np.empty_like(shuffled)
        restored[order] = shuffled
        np.testing.assert_allclose(restored, shrunk)

    def test_shrink_to_cluster_mean_rejects_all_nan_cluster(self):
        with self.assertRaisesRegex(ValueError, "no finite EP"):
            l3d.shrink_to_cluster_mean([np.nan], [1.0], ["A"])

    def test_knn_inverse_distance_weights_and_transfer(self):
        distances = np.array([[1.0, 2.0], [0.0, 10.0]])
        weights = l3d.inverse_distance_weights(distances)
        np.testing.assert_allclose(weights.sum(axis=1), np.ones(2))
        self.assertGreater(weights[0, 0], weights[0, 1])
        self.assertGreater(weights[1, 0], 0.999)

        query = np.array([0.0, 10.0, 20.0])
        idx = np.array([[0, 1], [1, 2], [0, 2]])
        w = np.array([[0.25, 0.75], [0.5, 0.5], [1.0, 0.0]])
        transferred = l3d.transfer_to_rna(query, idx, w)
        np.testing.assert_allclose(transferred, [7.5, 15.0, 0.0])

    def test_rna_log_normalisation_and_gene_resolution(self):
        scaled = l3d.log_normalise_counts([1.0, 2.0, 0.0], [100.0, 200.0, 100.0])
        self.assertAlmostEqual(scaled[0], np.log1p(100.0))
        self.assertAlmostEqual(scaled[1], np.log1p(100.0))
        self.assertEqual(scaled[2], 0.0)
        with self.assertRaisesRegex(ValueError, "positive library"):
            l3d.log_normalise_counts([1.0], [0.0])
        self.assertEqual(l3d.resolve_gene_name("soxN", ["SoxN", "nvy"]), "SoxN")
        with self.assertRaises(KeyError):
            l3d.resolve_gene_name("absent", ["SoxN", "nvy"])
        with self.assertRaisesRegex(ValueError, "ambiguous"):
            l3d.resolve_gene_name("soxn", ["SoxN", "soxn"])


class SurfaceAndPlotTests(unittest.TestCase):
    def test_sheet_recovers_bump_and_masks_uncovered_corner(self):
        rng = np.random.default_rng(0)
        left = rng.normal(loc=(0.0, 0.0), scale=0.08, size=(400, 2))
        right = rng.normal(loc=(4.0, 0.0), scale=0.08, size=(400, 2))
        umap = np.vstack([left, right])
        values = np.concatenate([np.full(400, 5.0), np.zeros(400)])
        surface, extent, coverage = l3d.sheet_on_umap(umap, values, grid=60, sigma=1.5)
        self.assertEqual(surface.shape, (60, 60))
        self.assertEqual(extent[0], float(umap[:, 0].min()))
        finite = np.isfinite(surface)
        self.assertGreater(finite.sum(), 0)
        self.assertTrue(coverage[30, 1])
        self.assertTrue(coverage[30, 58])
        self.assertFalse(coverage[-1, -1])

        peak_row, peak_col = np.unravel_index(np.nanargmax(surface), surface.shape)
        x_at_peak = np.linspace(extent[0], extent[1], 60)[peak_col]
        self.assertLess(x_at_peak, 1.0)

    def test_sheet_all_nan_returns_empty_surface(self):
        umap = np.array([[0.0, 0.0], [1.0, 1.0]])
        surface, _, coverage = l3d.sheet_on_umap(
            umap, np.array([np.nan, np.nan]), grid=20, sigma=1.5
        )
        self.assertTrue(np.isnan(surface).all())
        self.assertFalse(coverage.any())

    def test_colour_scales_place_high_ac_signal_on_red(self):
        from plotly import colors as pc

        self.assertEqual(l3d.PANEL_COLORSCALES["ac"], "Reds")
        self.assertEqual(l3d.PANEL_COLORSCALES["me3"], "Blues")
        self.assertEqual(l3d.PANEL_COLORSCALES["ep"], "RdYlBu_r")
        self.assertEqual(l3d.PANEL_COLORSCALES["rna"], "Greens")

        def rgb(text):
            numbers = [int(part) for part in text[text.find("(") + 1:text.find(")")].split(",")]
            return numbers[:3]

        ep_scale = pc.diverging.RdYlBu_r
        low_rgb, high_rgb = rgb(ep_scale[0]), rgb(ep_scale[-1])
        self.assertGreater(high_rgb[0], high_rgb[2])
        self.assertGreater(low_rgb[2], low_rgb[0])
        red_high = rgb(pc.sequential.Reds[-1])
        blue_high = rgb(pc.sequential.Blues[-1])
        green_high = rgb(pc.sequential.Greens[-1])
        self.assertGreater(red_high[0], red_high[2])
        self.assertGreater(blue_high[2], blue_high[0])
        self.assertGreater(green_high[1], green_high[0])

    def test_colour_limits_keep_fixed_ep_range_and_quantile_coverage(self):
        values = np.arange(101, dtype=float)
        self.assertEqual(l3d.colour_limits(values, "ep"), (-0.05, 0.05))
        low, high = l3d.colour_limits(values, "ac")
        self.assertEqual(low, 0.0)
        self.assertAlmostEqual(high, 95.0)
        self.assertEqual(l3d.colour_limits([0.0, 0.0], "me3"), (0.0, 1.0))

    def test_html_has_three_or_four_surfaces_and_round_trips(self):
        base = np.arange(1.0, 145.0).reshape(12, 12)
        surfaces = {"ac": base, "me3": base[::-1].copy(), "ep": base - 72.0}
        extent = (0.0, 4.0, 0.0, 4.0)
        fig3 = l3d.build_landscape_figure("region", surfaces, extent)
        self.assertEqual(len(fig3.data), 3)
        self.assertEqual(fig3.data[2].colorscale[0][1], "rgb(49,54,149)")
        self.assertEqual(fig3.data[2].colorscale[-1][1], "rgb(165,0,38)")

        with tempfile.TemporaryDirectory() as tmp:
            out3 = os.path.join(tmp, "three.html")
            l3d.render_landscape_html("region", surfaces, extent, out3)
            summary3 = l3d.panel_trace_summary(out3)
            self.assertEqual(summary3["trace_count"], 3)
            self.assertEqual([item["finite_pixels"] for item in summary3["surface_traces"]],
                             [144, 144, 144])

            with_rna = dict(surfaces)
            with_rna["rna"] = base / 10.0
            out4 = os.path.join(tmp, "four.html")
            l3d.render_landscape_html("region", with_rna, extent, out4, rna_label="SoxN")
            summary4 = l3d.panel_trace_summary(out4)
            self.assertEqual(summary4["trace_count"], 4)
            self.assertEqual(len(summary4["surface_traces"]), 4)

    def test_html_rejects_empty_surface_instead_of_placeholder(self):
        surfaces = {
            "ac": np.ones((4, 4)),
            "me3": np.ones((4, 4)),
            "ep": np.ones((4, 4)),
            "rna": np.full((4, 4), np.nan),
        }
        with self.assertRaisesRegex(ValueError, "no finite pixels"):
            l3d.build_landscape_figure("region", surfaces, (0, 1, 0, 1), rna_label="SoxN")


if __name__ == "__main__":
    unittest.main(verbosity=2)
