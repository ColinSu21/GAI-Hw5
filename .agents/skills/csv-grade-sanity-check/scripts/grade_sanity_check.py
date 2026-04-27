#!/usr/bin/env python3
"""
Grade CSV sanity checker.

Checks:
- required column presence
- missing values by column
- numeric parse errors in score columns
- out-of-range scores
- IQR outliers
- duplicate IDs (optional)
"""

from __future__ import annotations

import argparse
import csv
import math
from collections import Counter
from pathlib import Path
from typing import Dict, List, Sequence, Tuple


def parse_list_arg(value: str | None) -> List[str]:
    if not value:
        return []
    return [x.strip() for x in value.split(",") if x.strip()]


def is_missing(value: str | None) -> bool:
    if value is None:
        return True
    return value.strip() == ""


def try_float(value: str | None) -> Tuple[bool, float | None]:
    if value is None:
        return False, None
    txt = value.strip()
    if txt == "":
        return False, None
    try:
        return True, float(txt)
    except ValueError:
        return False, None


def percentile(sorted_vals: Sequence[float], p: float) -> float:
    if not sorted_vals:
        return float("nan")
    if len(sorted_vals) == 1:
        return sorted_vals[0]
    k = (len(sorted_vals) - 1) * p
    f = math.floor(k)
    c = math.ceil(k)
    if f == c:
        return sorted_vals[int(k)]
    d0 = sorted_vals[f] * (c - k)
    d1 = sorted_vals[c] * (k - f)
    return d0 + d1


def detect_score_columns(rows: List[Dict[str, str]], headers: List[str], id_col: str) -> List[str]:
    candidates: List[str] = []
    for h in headers:
        if h == id_col:
            continue
        total_non_missing = 0
        numeric_count = 0
        for r in rows:
            v = r.get(h, "")
            if is_missing(v):
                continue
            total_non_missing += 1
            ok, _ = try_float(v)
            if ok:
                numeric_count += 1
        if total_non_missing == 0:
            continue
        if numeric_count / total_non_missing >= 0.8:
            candidates.append(h)
    return candidates


def format_pct(n: int, d: int) -> str:
    if d == 0:
        return "0.0%"
    return f"{(100.0 * n / d):.1f}%"


def build_report(
    csv_path: Path,
    headers: List[str],
    rows: List[Dict[str, str]],
    required_cols: List[str],
    score_cols: List[str],
    id_col: str,
    max_score: float,
) -> str:
    row_count = len(rows)
    header_set = set(headers)

    missing_required = [c for c in required_cols if c not in header_set]

    missing_by_col: Dict[str, int] = {}
    for h in headers:
        missing_by_col[h] = sum(1 for r in rows if is_missing(r.get(h)))

    duplicate_ids: List[Tuple[str, int]] = []
    if id_col in header_set:
        counter = Counter()
        for r in rows:
            sid = (r.get(id_col) or "").strip()
            if sid:
                counter[sid] += 1
        duplicate_ids = [(sid, n) for sid, n in counter.items() if n > 1]
        duplicate_ids.sort(key=lambda x: (-x[1], x[0]))

    non_numeric_counts: Dict[str, int] = {}
    out_of_range_counts: Dict[str, int] = {}
    outlier_counts: Dict[str, int] = {}

    for c in score_cols:
        values: List[float] = []
        non_numeric = 0
        out_of_range = 0

        for r in rows:
            raw = r.get(c, "")
            if is_missing(raw):
                continue
            ok, num = try_float(raw)
            if not ok or num is None:
                non_numeric += 1
                continue
            values.append(num)
            if num < 0 or num > max_score:
                out_of_range += 1

        non_numeric_counts[c] = non_numeric
        out_of_range_counts[c] = out_of_range

        if len(values) >= 4:
            sorted_vals = sorted(values)
            q1 = percentile(sorted_vals, 0.25)
            q3 = percentile(sorted_vals, 0.75)
            iqr = q3 - q1
            if iqr == 0:
                outlier_counts[c] = 0
            else:
                lo = q1 - 1.5 * iqr
                hi = q3 + 1.5 * iqr
                outlier_counts[c] = sum(1 for v in values if v < lo or v > hi)
        else:
            outlier_counts[c] = 0

    total_missing = sum(missing_by_col.values())
    total_non_numeric = sum(non_numeric_counts.values())
    total_out_of_range = sum(out_of_range_counts.values())
    total_outliers = sum(outlier_counts.values())

    severity = "low"
    if missing_required or total_out_of_range > 0:
        severity = "high"
    elif total_non_numeric > 0 or total_missing > 0 or total_outliers > 0:
        severity = "medium"

    lines: List[str] = []
    lines.append("# Grade CSV Sanity Report")
    lines.append("")
    lines.append(f"- File: `{csv_path}`")
    lines.append(f"- Rows: `{row_count}`")
    lines.append(f"- Columns: `{len(headers)}`")
    lines.append(f"- Score columns audited: `{', '.join(score_cols) if score_cols else '(none)'}`")
    lines.append(f"- Overall severity: **{severity.upper()}**")
    lines.append("")

    lines.append("## 1) Schema checks")
    if missing_required:
        lines.append(f"- Missing required columns: `{', '.join(missing_required)}`")
    else:
        lines.append("- Required columns: OK")
    lines.append("")

    lines.append("## 2) Missing values by column")
    lines.append("| Column | Missing | Missing % |")
    lines.append("|---|---:|---:|")
    for h in headers:
        m = missing_by_col[h]
        lines.append(f"| `{h}` | {m} | {format_pct(m, row_count)} |")
    lines.append("")

    lines.append("## 3) Score anomalies")
    if not score_cols:
        lines.append("- No score columns detected/provided; skipped score checks.")
    else:
        lines.append("| Score Column | Non-numeric | Out-of-range | IQR outliers |")
        lines.append("|---|---:|---:|---:|")
        for c in score_cols:
            lines.append(
                f"| `{c}` | {non_numeric_counts[c]} | {out_of_range_counts[c]} | {outlier_counts[c]} |"
            )
    lines.append("")

    lines.append("## 4) Duplicate IDs")
    if id_col in header_set:
        if duplicate_ids:
            lines.append(f"- Found `{len(duplicate_ids)}` duplicated `{id_col}` values:")
            for sid, count in duplicate_ids[:10]:
                lines.append(f"  - `{sid}` appears `{count}` times")
            if len(duplicate_ids) > 10:
                lines.append(f"  - ... and `{len(duplicate_ids) - 10}` more")
        else:
            lines.append(f"- No duplicate `{id_col}` values detected.")
    else:
        lines.append(f"- ID column `{id_col}` not found; duplicate-ID check skipped.")
    lines.append("")

    lines.append("## 5) Recommended next actions")
    if missing_required:
        lines.append("- Add/rename missing required columns before downstream analysis.")
    if total_out_of_range > 0:
        lines.append("- Fix out-of-range scores (must be within valid grading bounds).")
    if total_non_numeric > 0:
        lines.append("- Resolve non-numeric score cells (text, symbols, malformed values).")
    if total_missing > 0:
        lines.append("- Fill or justify missing cells in high-impact columns.")
    if total_outliers > 0:
        lines.append("- Review outliers manually (possible data-entry error or true extreme).")
    if not (missing_required or total_out_of_range or total_non_numeric or total_missing or total_outliers):
        lines.append("- No major issues found. Dataset is ready for most grading workflows.")

    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description="Sanity-check a grade CSV and produce a markdown report.")
    parser.add_argument("csv_path", help="Path to input CSV")
    parser.add_argument("--required-cols", default="", help="Comma-separated required columns")
    parser.add_argument("--score-cols", default="", help="Comma-separated score columns to audit")
    parser.add_argument("--id-col", default="student_id", help="ID column for duplication checks")
    parser.add_argument("--max-score", type=float, default=100.0, help="Maximum valid score")
    parser.add_argument("--output", default="", help="Optional report output path (.md)")
    args = parser.parse_args()

    csv_path = Path(args.csv_path)
    if not csv_path.exists():
        raise SystemExit(f"Input CSV not found: {csv_path}")

    with csv_path.open("r", newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        headers = reader.fieldnames or []
        rows = list(reader)

    if not headers:
        raise SystemExit("CSV appears to have no header row.")

    required_cols = parse_list_arg(args.required_cols)
    explicit_score_cols = parse_list_arg(args.score_cols)
    score_cols = explicit_score_cols or detect_score_columns(rows, headers, args.id_col)

    report = build_report(
        csv_path=csv_path,
        headers=headers,
        rows=rows,
        required_cols=required_cols,
        score_cols=score_cols,
        id_col=args.id_col,
        max_score=args.max_score,
    )

    if args.output:
        out_path = Path(args.output)
        out_path.write_text(report, encoding="utf-8")
    else:
        print(report)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
