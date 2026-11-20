#!/usr/bin/env python3
"""Check the mechanical presentation of a Markdown scientific report."""

import argparse
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import unquote, urlsplit


WORDS = re.compile(r"\b\w+(?:[’'-]\w+)*\b")
FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*#*\s*$")
IMAGE = re.compile(r"!\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
LINK = re.compile(r"(?<!!)\[([^\]]*)\]\(\s*([^)\s]+)(?:\s+\"[^\"]*\")?\s*\)")
FIGURE_CAPTION = re.compile(r"^\*\*Figure\s+(\d+)\.\*\*\s*(.+)$")
TABLE_CAPTION = re.compile(r"^\*\*Table\s+(\d+)\.\*\*\s*(.+)$")
TABLE_ROW = re.compile(r"^\s*\|.*\|\s*$")
TABLE_RULE = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*\s*$")
HTML_TAG = re.compile(
    r"</?(?:figure|figcaption|img|table|thead|tbody|tfoot|tr|td|th|div|span|"
    r"style|script|section|article)\b",
    re.I,
)
DATA_URI = re.compile(r"data:[a-z]+/[a-z0-9.+-]+;base64", re.I)
PLACEHOLDERS = re.compile(r"\{\{[^{}\n]+\}\}|\{%[^%\n]+%\}|<%[^%\n]+%>|\b(?:TODO|TBD)\b")
FIGURE_CITE = re.compile(r"\bFigure\s+(\d+)\b")
TABLE_CITE = re.compile(r"\bTable\s+(\d+)\b")
REQUIRED = ("summary", "results", "limitations", "methods")


def read_lines(text):
    """Return (line, in_code) pairs, skipping a YAML front-matter block."""
    raw_lines = text.splitlines()
    start = 0
    if raw_lines and raw_lines[0].strip() == "---":
        for index in range(1, len(raw_lines)):
            if raw_lines[index].strip() == "---":
                start = index + 1
                break
    lines = []
    in_code = False
    for raw in raw_lines[start:]:
        if FENCE.match(raw):
            in_code = not in_code
            lines.append((raw, True))
            continue
        lines.append((raw, in_code))
    return lines


def visible_text(line):
    """Strip syntax that is not visible prose: paths, inline code and heading marks."""
    line = IMAGE.sub("", line)
    line = LINK.sub(r"\1", line)
    line = re.sub(r"`[^`]*`", "", line)
    match = HEADING.match(line)
    if match:
        return match.group(2)
    return line


def headings(lines):
    found = []
    for index, (raw, in_code) in enumerate(lines):
        if in_code:
            continue
        match = HEADING.match(raw)
        if match:
            found.append((index, len(match.group(1)), match.group(2).strip()))
    return found


def section_for(index, found):
    name = "front"
    for heading_index, level, text in found:
        if heading_index > index:
            break
        if level == 2:
            name = text.lower()
    return name


def is_rule(line):
    return bool(TABLE_RULE.fullmatch(line)) and "-" in line and "|" in line


def audit_report(path, max_words=6000, max_displays=10):
    path = Path(path).resolve()
    raw_bytes = path.read_bytes()
    text = raw_bytes.decode("utf-8-sig")
    lines = read_lines(text)
    found = headings(lines)
    issues = []

    h1 = [item for item in found if item[1] == 1]
    if len(h1) != 1:
        issues.append(f"Report needs exactly one H1 title; found {len(h1)}")

    required = {}
    for index, level, title in found:
        key = title.lower()
        if level == 2 and key in REQUIRED:
            required.setdefault(key, []).append(index)
    for key in REQUIRED:
        if key not in required:
            issues.append(f"Missing required section: {key.title()}")
        elif len(required[key]) > 1:
            issues.append(f"Duplicate required section: {key.title()}")
    if all(key in required for key in REQUIRED):
        order = [required[key][0] for key in REQUIRED]
        if order != sorted(order):
            present = [title for _, level, title in found
                       if level == 2 and title.lower() in REQUIRED]
            issues.append("Required sections out of order: " + " -> ".join(present))

    for key in REQUIRED:
        if key not in required:
            continue
        start = required[key][0]
        end = next((index for index, level, _ in found
                    if level == 2 and index > start), len(lines))
        body = " ".join(raw for index, (raw, in_code) in enumerate(lines)
                        if start < index < end and not in_code
                        and not HEADING.match(raw)).strip()
        if not body:
            issues.append(f"Required section is empty: {key.title()}")

    words = 0
    words_by_section = {}
    for index, (raw, in_code) in enumerate(lines):
        if in_code:
            continue
        section = section_for(index, found)
        if section == "references":
            continue
        count = len(WORDS.findall(visible_text(raw)))
        if count:
            words += count
            words_by_section[section] = words_by_section.get(section, 0) + count
    if words > max_words:
        issues.append(f"Word limit exceeded: {words} > {max_words}")

    figures = []
    for index, (raw, in_code) in enumerate(lines):
        if in_code:
            continue
        matches = list(IMAGE.finditer(raw))
        if len(matches) > 1:
            issues.append("Put each image on its own line")
        for match in matches:
            alt, target = match.group(1).strip(), match.group(2)
            figure = {"line": index, "alt": alt, "target": target,
                      "number": None, "caption": None}
            figures.append(figure)
            if not alt:
                issues.append("Figure image needs alt text")
            next_index = next((i for i in range(index + 1, len(lines))
                               if not lines[i][1] and lines[i][0].strip()), None)
            caption = FIGURE_CAPTION.match(lines[next_index][0]) if next_index is not None else None
            if caption is None:
                issues.append(f"Figure {len(figures)} needs a '**Figure N.**' caption paragraph")
            else:
                figure["number"] = int(caption.group(1))
                figure["caption"] = caption.group(2).strip()
                if not figure["caption"]:
                    issues.append(f"Figure {len(figures)} caption text is empty")

    tables = []
    for index, (raw, in_code) in enumerate(lines):
        if in_code or not TABLE_ROW.match(raw):
            continue
        if index + 1 >= len(lines) or lines[index + 1][1] or not is_rule(lines[index + 1][0]):
            continue
        caption_line = next((lines[i][0] for i in range(index - 1, -1, -1)
                             if not lines[i][1] and lines[i][0].strip()), "")
        caption = TABLE_CAPTION.match(caption_line)
        table = {"line": index, "number": None, "caption": None}
        tables.append(table)
        if caption is None:
            issues.append(f"Table {len(tables)} needs a '**Table N.**' caption immediately above it")
        else:
            table["number"] = int(caption.group(1))
            table["caption"] = caption.group(2).strip()
            if not table["caption"]:
                issues.append(f"Table {len(tables)} caption text is empty")

    for label, items in (("Figure", figures), ("Table", tables)):
        numbers = [item["number"] for item in items]
        if numbers != list(range(1, len(items) + 1)):
            shown = ", ".join(str(number) for number in numbers)
            issues.append(f"{label} numbering must run 1..{len(items)}; found {shown}")

    displays = len(figures) + len(tables)
    if displays > max_displays:
        issues.append(f"Display limit exceeded: {displays} > {max_displays}")

    results_start = required.get("results", [None])[0]
    results_end = (next((index for index, level, _ in found
                         if level == 2 and results_start is not None and index > results_start),
                        len(lines)) if results_start is not None else 0)

    def citations(pattern):
        order = []
        for index in range(results_start or 0, results_end):
            raw, in_code = lines[index]
            if in_code:
                continue
            stripped = raw.strip()
            if FIGURE_CAPTION.match(stripped) or TABLE_CAPTION.match(stripped):
                continue
            for match in pattern.finditer(IMAGE.sub("", raw)):
                number = int(match.group(1))
                if number not in order:
                    order.append(number)
        return order

    figure_citations = citations(FIGURE_CITE)
    table_citations = citations(TABLE_CITE)
    for label, items, cited in (("Figure", figures, figure_citations),
                                ("Table", tables, table_citations)):
        known = {item["number"] for item in items if item["number"] is not None}
        for number in known:
            if number not in cited:
                issues.append(f"{label} {number} is never cited in Results")
        for number in cited:
            if number not in known:
                issues.append(f"Results cites missing {label} {number}")
        if cited != sorted(cited):
            issues.append(f"{label} citations are out of order: "
                          + ", ".join(str(number) for number in cited))

    local_targets_checked = 0
    nonlocal_targets_skipped = 0
    anchors_skipped = []

    def check_target(target, kind):
        nonlocal local_targets_checked, nonlocal_targets_skipped
        parts = urlsplit(target)
        if parts.scheme in {"http", "https", "mailto", "tel"}:
            nonlocal_targets_skipped += 1
            return
        if parts.scheme:
            issues.append(f"Use a relative path for {kind}: {target}")
            return
        if not parts.path:
            anchors_skipped.append(target)
            return
        destination = (path.parent / unquote(parts.path)).resolve()
        local_targets_checked += 1
        if not destination.exists():
            issues.append(f"Missing local {kind}: {target}")
        elif parts.fragment and destination.suffix.lower() == ".md":
            anchors_skipped.append(target)

    for index, (raw, in_code) in enumerate(lines):
        if in_code:
            continue
        for match in IMAGE.finditer(raw):
            target = match.group(2)
            if target.lower().startswith("data:"):
                continue
            if urlsplit(target).scheme in {"http", "https"}:
                issues.append(f"Remote image is not supported: {target}")
                continue
            check_target(target, "image")
        for match in LINK.finditer(raw):
            check_target(match.group(2), "link")

    for index, (raw, in_code) in enumerate(lines):
        if in_code:
            continue
        for tag in sorted(set(HTML_TAG.findall(raw))):
            issues.append(f"HTML tag in a Markdown report: {tag}; use Markdown")
        if DATA_URI.search(raw):
            issues.append("Embedded base64 image; link a figure file instead")
        placeholders = PLACEHOLDERS.findall(raw)
        if placeholders:
            issues.append(f"Unresolved template placeholders: {len(placeholders)}")

    return {
        "report": str(path),
        "report_sha256": hashlib.sha256(raw_bytes).hexdigest(),
        "checker_sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
        "passed": not issues,
        "words": words,
        "max_words": max_words,
        "words_by_section": words_by_section,
        "displays": len(figures) + len(tables),
        "max_displays": max_displays,
        "figures": len(figures),
        "tables": len(tables),
        "figure_citations": figure_citations,
        "table_citations": table_citations,
        "sections": [title for _, level, title in found if level == 2],
        "local_targets_checked": local_targets_checked,
        "nonlocal_targets_skipped": nonlocal_targets_skipped,
        "anchors_skipped": anchors_skipped,
        "issues": issues,
    }


def positive_integer(value):
    number = int(value)
    if number <= 0:
        raise argparse.ArgumentTypeError("must be positive")
    return number


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("report", type=Path)
    parser.add_argument("--max-words", type=positive_integer, default=6000)
    parser.add_argument("--max-displays", type=positive_integer, default=10)
    parser.add_argument("--json", action="store_true",
                        help="Print results for an existing validation record")
    args = parser.parse_args()
    try:
        result = audit_report(args.report, args.max_words, args.max_displays)
    except (OSError, UnicodeError, ValueError) as error:
        parser.error(str(error))
    if args.json:
        print(json.dumps(result, indent=2))
    else:
        print(f"{'PASS' if result['passed'] else 'FAIL'} {result['report']}: "
              f"{result['words']}/{args.max_words} words; "
              f"{result['displays']}/{args.max_displays} displays "
              f"({result['figures']} figures, {result['tables']} tables)")
        print(f"Local targets checked: {result['local_targets_checked']}; "
              f"nonlocal skipped: {result['nonlocal_targets_skipped']}; "
              f"anchors unchecked: {len(result['anchors_skipped'])}")
        for issue in result["issues"]:
            print(f"- {issue}")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
