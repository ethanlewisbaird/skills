#!/usr/bin/env python3
"""Audit project directories for avoidable storage risk.

Reports files above a size threshold, files sharing a size (candidate
duplicates), project READMEs with no canonical/central-object declaration, and
stale path strings in text files.  Read-only; never changes project files.
"""

import argparse
import json
import os
import re
import sys
from collections import defaultdict

CANONICAL_RE = re.compile(
    r"(?i)(accepted\s+central\s+object|canonical\s+object|accepted\s+primary|"
    r"accepted\s+central|final\s+object|accepted\s+object)"
)
TEXT_EXTENSIONS = {".md", ".txt", ".csv", ".tsv", ".json", ".yaml", ".yml",
                   ".R", ".r", ".py", ".sh", ".sbatch", ".ipynb"}


def walk_files(root):
    for dirpath, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [d for d in dirnames if d != ".git"]
        for name in filenames:
            path = os.path.join(dirpath, name)
            if os.path.islink(path):
                continue
            if os.path.isfile(path):
                yield path


def audit(root, large_bytes, stale_patterns):
    findings = {
        "root": str(root),
        "large_files": [],
        "size_duplicate_groups": [],
        "missing_canonical_readme": False,
        "stale_path_hits": [],
    }
    by_size = defaultdict(list)
    for path in walk_files(root):
        size = os.path.getsize(path)
        if size >= large_bytes:
            findings["large_files"].append({"path": path, "bytes": size})
            by_size[size].append(path)
    findings["large_files"].sort(key=lambda x: (-x["bytes"], x["path"]))
    findings["size_duplicate_groups"] = [
        {"bytes": size, "paths": sorted(paths)}
        for size, paths in sorted(by_size.items(), reverse=True)
        if len(paths) > 1
    ]
    readme = os.path.join(root, "README.md")
    if not os.path.isfile(readme):
        findings["missing_canonical_readme"] = True
    else:
        text = open(readme, encoding="utf-8", errors="replace").read()
        findings["missing_canonical_readme"] = not bool(CANONICAL_RE.search(text))
    for path in walk_files(root):
        if os.path.splitext(path)[1].lower() not in TEXT_EXTENSIONS:
            continue
        try:
            with open(path, encoding="utf-8", errors="replace") as fh:
                hits = []
                for lineno, line in enumerate(fh, 1):
                    if any(pattern in line for pattern in stale_patterns):
                        hits.append(lineno)
            if hits:
                findings["stale_path_hits"].append({"path": path, "lines": hits[:20],
                                                    "count": len(hits)})
        except OSError:
            continue
    return findings


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("roots", nargs="+", help="project root directories to audit")
    parser.add_argument("--large-mib", type=int, default=1024)
    parser.add_argument("--stale-pattern", action="append", default=[])
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--fail-on-findings", action="store_true")
    args = parser.parse_args(argv)
    large_bytes = args.large_mib * 1024 * 1024
    results = [audit(root, large_bytes, args.stale_pattern) for root in args.roots]
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for result in results:
            print(f"ROOT {result['root']}")
            print(f"  LARGE_FILES count={len(result['large_files'])}")
            for item in result["large_files"]:
                print(f"  {item['bytes']}\t{item['path']}")
            print(f"  SIZE_DUPLICATE_GROUPS count={len(result['size_duplicate_groups'])}")
            for group in result["size_duplicate_groups"]:
                print(f"  {group['bytes']}\t" + "\t".join(group["paths"]))
            print(f"  MISSING_CANONICAL_README {int(result['missing_canonical_readme'])}")
            print(f"  STALE_PATH_HITS files={len(result['stale_path_hits'])}")
            for hit in result["stale_path_hits"]:
                print(f"  {hit['path']}\tlines={hit['lines']}")
    if args.fail_on_findings:
        for result in results:
            if (result["large_files"] or result["size_duplicate_groups"]
                    or result["missing_canonical_readme"] or result["stale_path_hits"]):
                return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
