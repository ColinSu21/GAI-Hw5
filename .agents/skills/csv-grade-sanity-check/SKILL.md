---
name: csv-grade-sanity-check
description: Validates a grade CSV for schema issues, missing values, score anomalies, and produces a concise quality report. Use when the user asks to audit, sanity-check, or clean student grade tables.
---

# CSV Grade Sanity Check

## When to use this skill
- The user provides or references a grades CSV.
- The user wants data quality checks before analysis or release.
- The task needs deterministic checks (schema, missingness, invalid scores, outliers).

## When NOT to use this skill
- The data is not tabular CSV.
- The user asks for pedagogical interpretation or policy decisions only.
- The user needs advanced predictive modeling instead of quality auditing.

## Expected inputs
- `csv_path`: path to a CSV file with grade records.
- Optional:
  - `--required-cols`: comma-separated required columns.
  - `--score-cols`: comma-separated numeric score columns to audit.
  - `--max-score`: upper bound for valid scores (default `100`).
  - `--id-col`: unique identifier column for duplication checks (default `student_id`).
  - `--output`: write markdown report to a file.

## Step-by-step instructions
1. Confirm the user wants a quality audit of a grade CSV.
2. Run:
   ```bash
   python3 .agents/skills/csv-grade-sanity-check/scripts/grade_sanity_check.py <csv_path> [options]
   ```
3. Review report sections:
   - schema validation
   - missing value summary
   - score anomalies (non-numeric, out-of-range, outliers)
   - duplicate IDs (if `id_col` exists)
4. Return a short actionable summary:
   - key issues
   - severity
   - recommended cleanup steps

## Expected output format
- A concise markdown report with:
  - file overview
  - schema checks
  - missing-value table
  - anomaly list
  - recommended next actions

## Important limitations/checks
- Outlier detection is statistical (IQR-based), not proof of grading error.
- If score columns are not provided, the script auto-detects numeric-like columns.
- The script does not modify the source CSV.
