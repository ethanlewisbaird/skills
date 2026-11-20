"""Synthetic checks for Markdown report structure, captions, citations and links."""

import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from check_report import audit_report


VALID = """# Expression rises after treatment

## Summary

The study asked whether treatment changes expression. Treated and control cells
were compared, and expression was 2.1-fold higher in treated cells. One pool per
group limits replication.

## Results

### Treated cells express more of the marker

The comparison separates treatment from handling. Treated and control cells were
compared (10 per group; Table 1). Expression rose 2.1-fold in treated cells
(Figure 1), with complete separation of the group ranges.

![Expression by group](plot.jpeg)

**Figure 1.** Marker expression by group (n = 10 cells per group). Points are cells;
the bar is the group median.

**Table 1.** Cells per group.

| Group | Cells |
| --- | ---: |
| Treated | 10 |
| Control | 10 |

## Limitations

One biological pool per group limits replication, so the comparison cannot separate
treatment from pool.

## Methods

### Data and samples

Counts from ten cells per group were processed.
"""


class ReportChecks(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.path = self.root / "analysis.md"
        # The checker verifies file existence, not raster decoding.
        (self.root / "plot.jpeg").write_bytes(b"fixture")
        (self.root / "child.md").write_text("# Child\n\nText.\n")

    def check(self, text, **limits):
        self.path.write_text(text)
        return audit_report(self.path, **limits)

    def test_valid_report_passes(self):
        report = self.check(VALID)
        self.assertTrue(report["passed"], report["issues"])
        self.assertEqual(report["figures"], 1)
        self.assertEqual(report["tables"], 1)
        self.assertEqual(report["displays"], 2)
        self.assertGreater(report["words"], 0)

    def test_required_sections_and_order(self):
        without_methods = VALID.split("## Methods")[0]
        self.assertFalse(self.check(without_methods)["passed"])
        swapped = VALID.replace("## Limitations", "## Temporary").replace(
            "## Methods", "## Limitations").replace("## Temporary", "## Methods")
        self.assertFalse(self.check(swapped)["passed"])
        duplicate = VALID.replace("## Results", "## Summary\n\nAgain.\n\n## Results")
        self.assertFalse(self.check(duplicate)["passed"])
        empty = VALID.split("### Data and samples")[0] + "### Data and samples\n"
        self.assertFalse(self.check(empty)["passed"])

    def test_one_h1(self):
        result = self.check(VALID + "\n# A second title\n")
        self.assertFalse(result["passed"])
        self.assertTrue(any("exactly one H1" in issue for issue in result["issues"]))

    def test_words_exclude_references_and_fenced_code(self):
        baseline = self.check(VALID)["words"]
        additions = (
            "\n```text\n"
            "## Methods\n"
            "many code words that are not prose and must not count\n"
            "```\n"
            "\n## References\n\n"
            "Many reference words that are excluded from the report budget.\n"
        )
        result = self.check(VALID + additions)
        self.assertEqual(result["words"], baseline)
        self.assertTrue(result["passed"], result["issues"])

    def test_word_ceiling_and_override(self):
        baseline = self.check(VALID)["words"]
        self.assertTrue(self.check(VALID, max_words=baseline)["passed"])
        self.assertFalse(self.check(VALID, max_words=baseline - 1)["passed"])

    def test_figure_caption_pairing_and_numbering(self):
        no_caption = VALID.replace(
            "\n**Figure 1.** Marker expression by group (n = 10 cells per group). "
            "Points are cells;\nthe bar is the group median.\n", "\n")
        self.assertFalse(self.check(no_caption)["passed"])
        wrong_number = VALID.replace("**Figure 1.**", "**Figure 2.**")
        self.assertFalse(self.check(wrong_number)["passed"])
        empty_alt = VALID.replace("![Expression by group]", "![]")
        self.assertFalse(self.check(empty_alt)["passed"])
        two_on_a_line = VALID.replace(
            "![Expression by group](plot.jpeg)",
            "![Expression by group](plot.jpeg) ![Second](plot.jpeg)")
        self.assertFalse(self.check(two_on_a_line)["passed"])
        (self.root / "plot.jpeg").unlink()
        self.assertFalse(self.check(VALID)["passed"])

    def test_figure_must_be_cited_in_results(self):
        uncited = VALID.replace("(Figure 1)", "")
        self.assertFalse(self.check(uncited)["passed"])
        extra_citation = VALID.replace("(Figure 1)", "(Figure 1; Figure 2)")
        self.assertFalse(self.check(extra_citation)["passed"])
        methods_only = VALID.replace("(Figure 1)", "").replace(
            "Counts from ten cells", "Figure 1 shows the result. Counts from ten cells")
        self.assertFalse(self.check(methods_only)["passed"])

    def test_citation_order(self):
        report = VALID.replace(
            "![Expression by group](plot.jpeg)\n\n**Figure 1.** Marker expression by "
            "group (n = 10 cells per group). Points are cells;\nthe bar is the group median.",
            "![First](plot.jpeg)\n\n**Figure 1.** First display.\n\n"
            "![Second](plot.jpeg)\n\n**Figure 2.** Second display.")
        report = report.replace("(Figure 1)", "(Figure 2; Figure 1)")
        self.assertFalse(self.check(report)["passed"])

    def test_table_caption_and_count(self):
        no_caption = VALID.replace("**Table 1.** Cells per group.\n\n", "")
        self.assertFalse(self.check(no_caption)["passed"])
        caption_below = VALID.replace(
            "**Table 1.** Cells per group.\n\n| Group | Cells |\n| --- | ---: |\n"
            "| Treated | 10 |\n| Control | 10 |",
            "| Group | Cells |\n| --- | ---: |\n| Treated | 10 |\n| Control | 10 |\n\n"
            "**Table 1.** Cells per group.")
        self.assertFalse(self.check(caption_below)["passed"])

    def test_display_ceiling_and_override(self):
        tables = []
        citations = []
        for number in range(2, 10):
            citations.append(f"Table {number}")
            tables.append(
                f"**Table {number}.** Extra table {number}.\n\n"
                f"| Group | Cells |\n| --- | ---: |\n| A | {number} |\n")
        report = VALID.replace("(10 per group; Table 1)",
                               "(10 per group; Table 1; " + "; ".join(citations) + ")")
        report = report.replace("## Limitations", "\n".join(tables) + "\n## Limitations")
        self.assertEqual(self.check(report)["displays"], 10)
        self.assertTrue(self.check(report)["passed"])
        extra = report.replace(
            "## Limitations",
            "**Table 10.** One too many.\n\n| Group | Cells |\n| --- | ---: |\n| A | 10 |\n\n"
            "## Limitations").replace("Table 9)", "Table 9; Table 10)")
        self.assertEqual(self.check(extra)["displays"], 11)
        self.assertFalse(self.check(extra)["passed"])
        self.assertTrue(self.check(extra, max_displays=11)["passed"])

    def test_local_links_images_and_external_scope(self):
        good = VALID.replace(
            "Counts from ten cells per group were processed.",
            "Counts from ten cells per group were processed. See [the child report]"
            "(child.md) and [this section](#results).")
        result = self.check(good)
        self.assertTrue(result["passed"], result["issues"])
        self.assertEqual(result["local_targets_checked"], 2)
        self.assertEqual(result["anchors_skipped"], ["#results"])
        external = good + "\nAn [external source](https://invalid.example/no-network).\n"
        result = self.check(external)
        self.assertTrue(result["passed"], result["issues"])
        self.assertEqual(result["nonlocal_targets_skipped"], 1)
        broken = good.replace("child.md", "missing.md")
        self.assertFalse(self.check(broken)["passed"])
        file_url = good.replace("child.md", (self.root / "child.md").as_uri())
        self.assertFalse(self.check(file_url)["passed"])

    def test_html_data_uris_and_placeholders(self):
        for addition in (
            "\n<figure><img src=\"plot.jpeg\" alt=\"X\"></figure>\n",
            "\n<div class=\"note\">Text</div>\n",
            "\n![Embedded](data:image/jpeg;base64,AAAA)\n",
            "\n{{ summary }}\n",
            "\nTODO write this\n",
        ):
            with self.subTest(addition=addition):
                self.assertFalse(self.check(VALID + addition)["passed"])

    def test_front_matter_and_fenced_headings_are_ignored(self):
        text = "---\ntitle: Draft\n---\n\n" + VALID + "\n```markdown\n## Methods\n```\n"
        result = self.check(text)
        self.assertTrue(result["passed"], result["issues"])
        self.assertEqual(result["sections"].count("Methods"), 1)

    def test_cli_json_status_and_read_only_behavior(self):
        script = Path(__file__).with_name("check_report.py")
        cases = ((VALID, 0), (VALID.replace("(Figure 1)", ""), 1))
        for text, expected_status in cases:
            self.path.write_text(text)
            original = self.path.read_bytes()
            result = subprocess.run(
                [sys.executable, str(script), str(self.path), "--json"],
                capture_output=True, text=True)
            self.assertEqual(result.returncode, expected_status, result.stderr)
            payload = json.loads(result.stdout)
            self.assertEqual(payload["passed"], expected_status == 0)
            self.assertIn("checker_sha256", payload)
            self.assertEqual(original, self.path.read_bytes())


if __name__ == "__main__":
    unittest.main()
