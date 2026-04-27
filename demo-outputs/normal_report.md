# Grade CSV Sanity Report

- File: `sample-data/grades_demo.csv`
- Rows: `11`
- Columns: `5`
- Score columns audited: `score`
- Overall severity: **HIGH**

## 1) Schema checks
- Required columns: OK

## 2) Missing values by column
| Column | Missing | Missing % |
|---|---:|---:|
| `student_id` | 0 | 0.0% |
| `name` | 0 | 0.0% |
| `assignment` | 0 | 0.0% |
| `score` | 1 | 9.1% |
| `section` | 0 | 0.0% |

## 3) Score anomalies
| Score Column | Non-numeric | Out-of-range | IQR outliers |
|---|---:|---:|---:|
| `score` | 1 | 2 | 2 |

## 4) Duplicate IDs
- Found `1` duplicated `student_id` values:
  - `1002` appears `2` times

## 5) Recommended next actions
- Fix out-of-range scores (must be within valid grading bounds).
- Resolve non-numeric score cells (text, symbols, malformed values).
- Fill or justify missing cells in high-impact columns.
- Review outliers manually (possible data-entry error or true extreme).
