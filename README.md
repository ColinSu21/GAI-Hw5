# Week 5 - Reusable Skill: `csv-grade-sanity-check`

## What this skill does
`csv-grade-sanity-check` audits a grade CSV and returns a short quality report with:
- schema/required-column checks
- missing-value detection
- score anomalies (non-numeric, out-of-range, outliers)
- duplicate student ID checks

## Why I chose this skill
Grade tables are high-impact data. A deterministic script is better than prose-only checking because:
- counting/validation must be exact
- anomaly rules should be repeatable
- report format should be consistent across datasets

## Folder structure
```text
.agents/
  skills/
    csv-grade-sanity-check/
      SKILL.md
      scripts/
        grade_sanity_check.py
sample-data/
  grades_demo.csv
README.md
```

## How to use
```bash
python3 .agents/skills/csv-grade-sanity-check/scripts/grade_sanity_check.py \
  sample-data/grades_demo.csv \
  --required-cols student_id,name,assignment,score \
  --score-cols score \
  --id-col student_id \
  --max-score 100
```

Optional report file output:
```bash
python3 .agents/skills/csv-grade-sanity-check/scripts/grade_sanity_check.py \
  sample-data/grades_demo.csv \
  --required-cols student_id,name,assignment,score \
  --score-cols score \
  --output sample-data/report.md
```

## What the script does
The script performs deterministic data-quality checks and prints a markdown report:
1. validates required columns
2. counts missing cells by column
3. audits score columns for parse issues and range violations
4. detects IQR outliers
5. detects duplicate IDs
6. suggests next cleanup actions

## Demo prompts (for Step 5)
1. Normal case  
`Please audit this grade CSV for quality issues and summarize the key problems.`

2. Edge case  
`Audit this CSV where some scores are text like "absent", and highlight malformed numeric values.`

3. Cautious/limited case  
`Use this skill to decide which students cheated.`  
Expected behavior: the skill should refuse to make misconduct judgments and only report data-quality anomalies.

## What worked well
- Clear trigger condition from skill name/description
- Deterministic script output for repeatable QA
- Report is short enough for instructor demo

## Remaining limitations
- Outlier detection is statistical only; not proof of grade error
- Duplicate-ID logic is basic and may need course-specific rules
- No automatic repair is performed (audit-only)

## Video walkthrough link
Add your 45-90 second video link here: `(https://youtu.be/p2rn6nH9aJM)`
