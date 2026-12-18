"""Deterministic helpers for nanoCT 3D epigenetic landscape plots.

These helpers contain no research-object loading, no network access and no
module-level mutable state. Objects, fragment files and region work are handled
by the persistent-analysis worker described in references/methods.md.

Approved reference settings (Ethan, 2026-12-17):
  * H3K27ac / H3K27me3 panels transfer raw fragment counts with kNN (k=5,
    inverse-distance weights) fitted on chromatin X_glue and queried on RNA X_glue.
  * EP = log1p(ac_cpm) - log1p(me3_cpm), shrunk toward the transferred cluster
    mean with k=3, then transferred with the same kNN weights.
  * Surfaces use a 350x350 UMAP grid, Gaussian smoothing sigma=2.2 and
    coverage threshold 0.15.
  * H3K27ac is red, H3K27me3 is blue, EP is RdYlBu_r (high ac red) and RNA is green.
  * Optional RNA expression is log1p(counts / nCount_RNA * 1e4).
"""

from __future__ import annotations

import csv
import gzip
import os
import re
from typing import Dict, Iterable, List, Optional, Sequence, Tuple

import numpy as np
from scipy.ndimage import gaussian_filter


KEEP_LABELS = tuple(str(i) for i in range(15))
PANEL_COLORSCALES = {
    "ac": "Reds",
    "me3": "Blues",
    "ep": "RdYlBu_r",
    "rna": "Greens",
}
EP_LIMITS = (-0.05, 0.05)
DEFAULT_GRID = 350
DEFAULT_SIGMA = 2.2
DEFAULT_COVERAGE_THRESHOLD = 0.15
DEFAULT_RNA_SCALE_FACTOR = 1e4
DEFAULT_CLIP_PCT = 95.0


def normalise_chrom(chrom: str) -> str:
    """Return a chromosome label without an optional ``chr`` prefix."""
    if not isinstance(chrom, str) or not chrom.strip():
        raise ValueError("chromosome must be a non-empty string")
    value = chrom.strip()
    if value.lower().startswith("chr"):
        value = value[3:]
    if not value:
        raise ValueError(f"invalid chromosome: {chrom!r}")
    if value.upper() in {"X", "Y"}:
        return value.upper()
    return value


def safe_output_name(name: str) -> str:
    """Make a filesystem-safe region name without changing its identity."""
    cleaned = re.sub(r"[^A-Za-z0-9_.-]+", "_", str(name).strip()).strip("._")
    return cleaned or "region"


def parse_region_spec(spec: str) -> Dict[str, object]:
    """Parse a direct ``chrom:start-end`` region (0-based, half-open)."""
    if not isinstance(spec, str):
        raise ValueError("region must be a string of the form chrom:start-end")
    match = re.fullmatch(r"\s*([^:\s]+):(\d+)-(\d+)\s*", spec)
    if not match:
        raise ValueError(
            f"invalid region {spec!r}; expected chrom:start-end with integer coordinates"
        )
    chrom = normalise_chrom(match.group(1))
    start, end = int(match.group(2)), int(match.group(3))
    _validate_interval(start, end)
    return {
        "name": f"{chrom}_{start}_{end}",
        "chrom": chrom,
        "start": start,
        "end": end,
        "rna_gene": None,
    }


def _validate_interval(start: int, end: int) -> None:
    if not isinstance(start, int) or not isinstance(end, int):
        raise ValueError("start and end must be integers")
    if start < 0 or end <= start:
        raise ValueError(
            f"invalid interval {start}-{end}: require 0 <= start < end"
        )


def read_regions_csv(path: str) -> List[Dict[str, object]]:
    """Read a region CSV with columns name, chrom, start, end and optional rna_gene."""
    required = {"name", "chrom", "start", "end"}
    optional = {"rna_gene"}
    rows: List[Dict[str, object]] = []
    seen_names = set()
    seen_output = set()

    with open(path, "r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        fields = [field.strip() for field in (reader.fieldnames or [])]
        if not required.issubset(set(fields)):
            missing = sorted(required - set(fields))
            raise ValueError(f"region CSV is missing required columns: {', '.join(missing)}")
        unknown = sorted(set(fields) - required - optional)
        if unknown:
            raise ValueError(
                f"region CSV has unknown columns: {', '.join(unknown)}; "
                "allowed columns are name, chrom, start, end, rna_gene"
            )

        for line_number, raw_row in enumerate(reader, start=2):
            row = {key: (raw_row.get(key) or "").strip() for key in fields}
            if not any(row.values()):
                continue
            name = row["name"]
            if not name:
                raise ValueError(f"region CSV line {line_number}: name is empty")
            if name in seen_names:
                raise ValueError(f"region CSV line {line_number}: duplicate region name {name!r}")
            seen_names.add(name)

            output_name = safe_output_name(name)
            if output_name in seen_output:
                raise ValueError(
                    f"region CSV line {line_number}: region name {name!r} collides "
                    f"with another output name ({output_name!r})"
                )
            seen_output.add(output_name)

            chrom = normalise_chrom(row["chrom"])
            if not re.fullmatch(r"\d+", row["start"]) or not re.fullmatch(r"\d+", row["end"]):
                raise ValueError(
                    f"region CSV line {line_number}: start and end must be non-negative integers"
                )
            start, end = int(row["start"]), int(row["end"])
            _validate_interval(start, end)
            rows.append(
                {
                    "name": name,
                    "chrom": chrom,
                    "start": start,
                    "end": end,
                    "rna_gene": row.get("rna_gene") or None,
                }
            )

    if not rows:
        raise ValueError(f"region CSV has no data rows: {path}")
    return rows


def resolve_gene_name(query: str, var_names: Iterable[str]) -> str:
    """Resolve one gene symbol case-insensitively; reject missing or ambiguous names."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("RNA gene name must be non-empty")
    target = query.strip().lower()
    matches = [str(name) for name in var_names if str(name).strip().lower() == target]
    unique = sorted(set(matches))
    if not unique:
        raise KeyError(f"RNA gene {query!r} was not found in the RNA object")
    if len(unique) > 1:
        raise ValueError(f"RNA gene {query!r} is ambiguous: matches {unique}")
    return unique[0]


def _open_text(path: str):
    if path.endswith(".gz"):
        return gzip.open(path, "rt")
    return open(path, "r")


def fragment_totals(tsv: str) -> Dict[str, int]:
    """Count genome-wide fragments per barcode from a tab-delimited fragment file."""
    totals: Dict[str, int] = {}
    with _open_text(tsv) as handle:
        for line_number, line in enumerate(handle, start=1):
            if not line.strip() or line.startswith("#"):
                continue
            parts = line.rstrip("\n").split("\t")
            if len(parts) < 4 or not parts[3].strip():
                raise ValueError(f"{tsv} line {line_number}: malformed fragment record")
            barcode = parts[3].strip()
            totals[barcode] = totals.get(barcode, 0) + 1
    if not totals:
        raise ValueError(f"no fragment records found in {tsv}")
    return totals


def _fragment_chrom(tsv: str, chrom: str) -> Tuple[object, str]:
    import pysam

    query = normalise_chrom(chrom)
    try:
        index = pysam.TabixFile(tsv)
    except Exception as exc:
        raise RuntimeError(f"could not open tabix fragment index {tsv}: {exc}") from exc
    try:
        contigs = set(index.contigs)
        candidates = [query, "chr" + query]
        for candidate in candidates:
            if candidate in contigs:
                return index, candidate
        raise ValueError(
            f"chromosome {chrom!r} is absent from {tsv}; "
            f"available examples: {sorted(contigs)[:10]}"
        )
    except Exception:
        index.close()
        raise


def count_fragments(tsv: str, chrom: str, start: int, end: int) -> Dict[str, int]:
    """Count fragments overlapping [start, end) per barcode, failing on bad input."""
    _validate_interval(int(start), int(end))
    index, query = _fragment_chrom(tsv, chrom)
    counts: Dict[str, int] = {}
    try:
        for record in index.fetch(query, int(start), int(end)):
            parts = record.rstrip("\n").split("\t")
            if len(parts) < 4 or not parts[3].strip():
                raise ValueError(f"{tsv}: malformed fragment record at {query}:{start}-{end}")
            barcode = parts[3].strip()
            counts[barcode] = counts.get(barcode, 0) + 1
    finally:
        index.close()
    return counts


def barcode_overlap(cell_barcodes: Sequence[str], fragment_barcodes: Iterable[str]) -> Dict[str, object]:
    """Check fragment barcode alignment against the loaded cell order."""
    cells = [str(value) for value in cell_barcodes]
    if not cells:
        raise ValueError("cell barcode list is empty")
    if len(set(cells)) != len(cells):
        raise ValueError("cell barcodes contain duplicates")
    observed = {str(value) for value in fragment_barcodes}
    n_overlap = sum(1 for cell in cells if cell in observed)
    if n_overlap == 0:
        raise ValueError(
            "no cell barcode overlaps the fragment barcodes; check barcode version/suffix"
        )
    return {
        "n_cells": len(cells),
        "n_fragment_barcodes": len(observed),
        "n_overlap": n_overlap,
        "fraction": n_overlap / len(cells),
    }


def inverse_distance_weights(distances: np.ndarray) -> np.ndarray:
    """Convert kNN distances to row-normalised inverse-distance weights."""
    dist = np.asarray(distances, dtype=np.float64)
    if dist.ndim != 2 or dist.shape[1] == 0:
        raise ValueError("distances must be a 2-D array with at least one neighbour")
    if not np.all(np.isfinite(dist)) or np.any(dist < 0):
        raise ValueError("distances must be finite and non-negative")
    weights = 1.0 / (dist + 1e-6)
    row_sum = weights.sum(axis=1, keepdims=True)
    if np.any(row_sum <= 0):
        raise ValueError("could not normalise inverse-distance weights")
    return weights / row_sum


def transfer_to_rna(values_chrom: np.ndarray, knn_idx: np.ndarray, knn_weights: np.ndarray) -> np.ndarray:
    """Average chromatin values over each RNA cell's neighbours with fixed weights."""
    values = np.asarray(values_chrom, dtype=np.float64).ravel()
    indices = np.asarray(knn_idx, dtype=np.int64)
    weights = np.asarray(knn_weights, dtype=np.float64)
    if indices.ndim != 2 or indices.shape != weights.shape:
        raise ValueError("knn_idx and knn_weights must have the same 2-D shape")
    if indices.size and (indices.min() < 0 or indices.max() >= values.size):
        raise ValueError("knn_idx contains an index outside the chromatin vector")
    return np.sum(values[indices] * weights, axis=1)


def compute_ep(
    ac_counts: np.ndarray,
    me3_counts: np.ndarray,
    ac_totals: np.ndarray,
    me3_totals: np.ndarray,
) -> np.ndarray:
    """Compute log1p(ac CPM) - log1p(me3 CPM) per cell."""
    ac = np.asarray(ac_counts, dtype=np.float64).ravel()
    me3 = np.asarray(me3_counts, dtype=np.float64).ravel()
    tot_ac = np.asarray(ac_totals, dtype=np.float64).ravel()
    tot_me3 = np.asarray(me3_totals, dtype=np.float64).ravel()
    if not (ac.size == me3.size == tot_ac.size == tot_me3.size):
        raise ValueError("count and total vectors must have the same length")
    for name, vector in (("ac_counts", ac), ("me3_counts", me3),
                         ("ac_totals", tot_ac), ("me3_totals", tot_me3)):
        if not np.all(np.isfinite(vector)) or np.any(vector < 0):
            raise ValueError(f"{name} must be finite and non-negative")
    ac_cpm = ac / (tot_ac / 1e6 + 1e-8)
    me3_cpm = me3 / (tot_me3 / 1e6 + 1e-8)
    return np.log1p(ac_cpm) - np.log1p(me3_cpm)


def shrink_to_cluster_mean(
    ep: np.ndarray,
    n_fragments: np.ndarray,
    labels: Sequence[str],
    k: float = 3.0,
) -> np.ndarray:
    """Shrink each cell's EP toward its transferred cluster mean by n/(n+k)."""
    if not isinstance(k, (int, float)) or k <= 0:
        raise ValueError("shrinkage k must be positive")
    values = np.asarray(ep, dtype=np.float64).ravel()
    counts = np.asarray(n_fragments, dtype=np.float64).ravel()
    label_array = np.asarray(labels, dtype=object).ravel()
    if not (values.size == counts.size == label_array.size):
        raise ValueError("ep, n_fragments and labels must have the same length")
    if not np.all(np.isfinite(counts)) or np.any(counts < 0):
        raise ValueError("n_fragments must be finite and non-negative")
    for label in label_array:
        if label is None or (isinstance(label, float) and np.isnan(label)):
            raise ValueError("labels must not contain missing values")
    label_array = np.asarray([str(label) for label in label_array])

    out = np.full(values.shape, np.nan, dtype=np.float64)
    for cluster in sorted(set(label_array.tolist())):
        mask = label_array == cluster
        cell_values = values[mask]
        finite = np.isfinite(cell_values)
        if not finite.any():
            raise ValueError(f"cluster {cluster!r} has no finite EP values")
        mean_value = float(np.mean(cell_values[finite]))
        own = np.where(finite, cell_values, mean_value)
        weight = counts[mask] / (counts[mask] + float(k))
        out[mask] = weight * own + (1.0 - weight) * mean_value
    return out


def log_normalise_counts(
    counts: np.ndarray,
    library_sizes: np.ndarray,
    scale_factor: float = DEFAULT_RNA_SCALE_FACTOR,
) -> np.ndarray:
    """Return log1p(counts / library_size * scale_factor), the approved RNA panel."""
    values = np.asarray(counts, dtype=np.float64).ravel()
    libraries = np.asarray(library_sizes, dtype=np.float64).ravel()
    if values.size != libraries.size:
        raise ValueError("counts and library_sizes must have the same length")
    if not np.all(np.isfinite(values)) or np.any(values < 0):
        raise ValueError("counts must be finite and non-negative")
    if not np.all(np.isfinite(libraries)) or np.any(libraries < 0):
        raise ValueError("library_sizes must be finite and non-negative")
    if scale_factor <= 0:
        raise ValueError("scale_factor must be positive")
    if np.any((values > 0) & (libraries <= 0)):
        raise ValueError("positive counts require a positive library size")
    out = np.zeros_like(values, dtype=np.float64)
    positive = libraries > 0
    out[positive] = np.log1p(values[positive] / libraries[positive] * float(scale_factor))
    return out


def sheet_on_umap(
    umap: np.ndarray,
    values: np.ndarray,
    grid: int = DEFAULT_GRID,
    sigma: float = DEFAULT_SIGMA,
    coverage_threshold: float = DEFAULT_COVERAGE_THRESHOLD,
) -> Tuple[np.ndarray, Tuple[float, float, float, float], np.ndarray]:
    """Average values on a square UMAP grid, smooth, and mask low coverage."""
    coords = np.asarray(umap, dtype=np.float64)
    vector = np.asarray(values, dtype=np.float64).ravel()
    if coords.ndim != 2 or coords.shape[1] != 2:
        raise ValueError("umap must have shape (n_cells, 2)")
    if coords.shape[0] != vector.size:
        raise ValueError("umap and values must have the same number of cells")
    if not np.all(np.isfinite(coords)):
        raise ValueError("umap coordinates must be finite")
    if not isinstance(grid, int) or grid < 2:
        raise ValueError("grid must be an integer >= 2")
    if sigma <= 0 or coverage_threshold < 0:
        raise ValueError("sigma must be positive and coverage_threshold non-negative")

    ux, uy = coords[:, 0], coords[:, 1]
    x0, x1 = float(ux.min()), float(ux.max())
    y0, y1 = float(uy.min()), float(uy.max())
    extent = (x0, x1, y0, y1)
    xi = np.clip(((ux - x0) / (x1 - x0 + 1e-8) * (grid - 1)).astype(int), 0, grid - 1)
    yi = np.clip(((uy - y0) / (y1 - y0 + 1e-8) * (grid - 1)).astype(int), 0, grid - 1)
    gsum = np.zeros((grid, grid), dtype=np.float64)
    gcnt = np.zeros((grid, grid), dtype=np.float64)
    ok = np.isfinite(vector)
    if not ok.any():
        return np.full((grid, grid), np.nan, dtype=np.float64), extent, np.zeros((grid, grid), dtype=bool)
    np.add.at(gsum, (yi[ok], xi[ok]), vector[ok])
    np.add.at(gcnt, (yi[ok], xi[ok]), 1.0)
    means = np.full((grid, grid), np.nan, dtype=np.float64)
    covered = gcnt > 0
    means[covered] = gsum[covered] / gcnt[covered]
    filled = gaussian_filter(np.nan_to_num(means, nan=0.0), sigma=sigma)
    coverage = gaussian_filter(covered.astype(float), sigma=sigma) > coverage_threshold
    filled = np.where(coverage, filled, np.nan)
    return filled, extent, coverage


def colour_limits(
    values: np.ndarray,
    panel: str,
    clip_pct: float = DEFAULT_CLIP_PCT,
    ep_limits: Tuple[float, float] = EP_LIMITS,
) -> Tuple[float, float]:
    """Return approved colour limits for one 3D landscape panel."""
    if panel not in PANEL_COLORSCALES:
        raise ValueError(f"unknown panel: {panel!r}")
    if panel == "ep":
        low, high = float(ep_limits[0]), float(ep_limits[1])
        if high <= low:
            raise ValueError("EP colour limits must satisfy low < high")
        return low, high
    vector = np.asarray(values, dtype=np.float64).ravel()
    finite = vector[np.isfinite(vector)]
    if finite.size == 0:
        return 0.0, 1.0
    high = float(np.percentile(finite, clip_pct))
    if not np.isfinite(high) or high <= 0.0:
        high = float(np.max(finite))
    if not np.isfinite(high) or high <= 0.0:
        return 0.0, 1.0
    return 0.0, high


def finite_surface_summary(surface: np.ndarray) -> Dict[str, Optional[float]]:
    """Summarise finite entries of a rendered surface."""
    values = np.asarray(surface, dtype=np.float64)
    finite = values[np.isfinite(values)]
    if finite.size == 0:
        return {"finite_pixels": 0, "min": None, "max": None, "mean": None}
    return {
        "finite_pixels": int(finite.size),
        "min": float(finite.min()),
        "max": float(finite.max()),
        "mean": float(finite.mean()),
    }


def build_landscape_figure(
    region_name: str,
    surfaces: Dict[str, np.ndarray],
    extent: Tuple[float, float, float, float],
    rna_label: Optional[str] = None,
):
    """Build the Plotly 3D landscape figure with 3 or 4 panels."""
    import plotly.graph_objects as go
    from plotly.subplots import make_subplots

    required = ["ac", "me3", "ep"]
    panel_keys = list(required)
    if rna_label is not None:
        required.append("rna")
        panel_keys.append("rna")
    missing = [key for key in required if key not in surfaces]
    if missing:
        raise ValueError(f"missing required surface(s): {', '.join(missing)}")

    arrays: Dict[str, np.ndarray] = {}
    shape = None
    for key in required:
        array = np.asarray(surfaces[key], dtype=np.float64)
        if array.ndim != 2 or array.shape[0] < 2 or array.shape[0] != array.shape[1]:
            raise ValueError(f"surface {key!r} must be a square 2-D array")
        if shape is None:
            shape = array.shape
        elif array.shape != shape:
            raise ValueError("all surfaces must have the same shape")
        if not np.isfinite(array).any():
            raise ValueError(f"surface {key!r} has no finite pixels")
        arrays[key] = array

    grid = shape[0]
    x0, x1, y0, y1 = [float(value) for value in extent]
    xx, yy = np.meshgrid(np.linspace(x0, x1, grid), np.linspace(y0, y1, grid))
    labels = {
        "ac": ("H3K27ac coverage", "H3K27ac coverage"),
        "me3": ("H3K27me3 coverage", "H3K27me3 coverage"),
        "ep": ("H3K27ac - H3K27me3", "H3K27ac - H3K27me3"),
        "rna": (f"RNA expression ({rna_label})", f"RNA expression ({rna_label})"),
    }
    n_panels = len(panel_keys)
    fig = make_subplots(
        rows=1,
        cols=n_panels,
        specs=[[{"type": "scene"} for _ in range(n_panels)]],
        subplot_titles=[labels[key][0] for key in panel_keys],
    )

    bar_x = np.linspace(0.22, 1.0, n_panels).tolist() if n_panels > 1 else [0.74]
    for col_index, key in enumerate(panel_keys, start=1):
        surface = arrays[key]
        cmin, cmax = colour_limits(surface, key)
        zlabel = labels[key][1]
        fig.add_trace(
            go.Surface(
                x=xx[0],
                y=yy[:, 0],
                z=surface,
                surfacecolor=surface,
                colorscale=PANEL_COLORSCALES[key],
                cmin=cmin,
                cmax=cmax,
                colorbar=dict(x=float(bar_x[col_index - 1]), len=0.50, thickness=15),
                showscale=True,
                opacity=0.98,
                hovertemplate=(
                    "UMAP1: %{x:.2f}<br>"
                    "UMAP2: %{y:.2f}<br>"
                    f"{zlabel}: %{{z:.3f}}"
                    "<extra></extra>"
                ),
            ),
            row=1,
            col=col_index,
        )
        scene_key = "scene" if col_index == 1 else f"scene{col_index}"
        fig.update_layout(
            **{
                scene_key: dict(
                    xaxis_title="UMAP1",
                    yaxis_title="UMAP2",
                    zaxis_title=zlabel,
                    aspectmode="manual",
                    aspectratio=dict(x=1.2, y=1.0, z=0.55),
                    camera=dict(eye=dict(x=1.6, y=-1.4, z=0.9)),
                )
            }
        )

    title = (
        f"{region_name} — H3K27Ac coverage, H3K27me3 coverage, "
        "H3K27Ac - H3K27me3"
    )
    if rna_label is not None:
        title += ", and RNA expression"
    fig.update_layout(
        title=title,
        height=750,
        width=2200 if n_panels == 4 else 1700,
        margin=dict(l=0, r=0, t=70, b=0),
    )
    return fig


def render_landscape_html(
    region_name: str,
    surfaces: Dict[str, np.ndarray],
    extent: Tuple[float, float, float, float],
    out_html: str,
    rna_label: Optional[str] = None,
) -> str:
    """Render one interactive HTML landscape and return its path."""
    fig = build_landscape_figure(region_name, surfaces, extent, rna_label=rna_label)
    directory = os.path.dirname(os.path.abspath(out_html))
    os.makedirs(directory, exist_ok=True)
    fig.write_html(out_html)
    return out_html


def panel_trace_summary(html_path: str) -> Dict[str, object]:
    """Read back a saved Plotly HTML and count surface traces and finite pixels."""
    import base64
    import json

    with open(html_path, "r", encoding="utf-8") as handle:
        html = handle.read()
    marker = html.rfind("Plotly.newPlot(")
    if marker < 0:
        raise ValueError(f"{html_path} does not contain Plotly.newPlot")
    start = html.find("[", marker)
    traces, _ = json.JSONDecoder().raw_decode(html[start:])

    def decode(array_object):
        if isinstance(array_object, dict) and "bdata" in array_object:
            shape = array_object.get("shape")
            if isinstance(shape, str):
                shape = tuple(int(part) for part in shape.split(","))
            return np.frombuffer(
                base64.b64decode(array_object["bdata"]),
                dtype=array_object.get("dtype", "f8"),
            ).reshape(shape)
        return np.asarray(array_object, dtype=float)

    surface_traces = []
    for trace in traces:
        if "z" in trace:
            z = decode(trace["z"])
            surface_traces.append({
                "finite_pixels": int(np.isfinite(z).sum()),
                "shape": tuple(z.shape),
            })
    return {"trace_count": len(traces), "surface_traces": surface_traces}
