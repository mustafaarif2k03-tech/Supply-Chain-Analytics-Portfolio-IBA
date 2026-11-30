# Submission checklist
Illustrative model built from public information and synthetic data. Not company internal data.

## Technical package
- Included: original BOM dialogue, draft workbook, candidate v1.0 normalized BOM/Excel tables, process map, MRO links, source and assumption registers, 1,000-unit and monthly explosion.
- Included: 30,576 daily observations, related orders/receipts, supplier/policy tables, reproducible seed-42 script, ERD/data dictionary, scenario outputs, 3 role-specific dashboard exports plus interactive HTML.
- Included: Excel formula workbook, complete Power Query M import expressions and DAX measure definitions, independent raw-data and formula audit (370 checks), two-page management recommendation, AI-use log, Colab launcher.
- Original frozen Milestone 1 CSV unavailable; proxy disclosed. Do not claim exact continuity. If original supplied, use `m1_frozen.csv` and rebuild all dependent results.

## Only account-holder / student actions remain
1. Review evidence, acknowledge unknown exact local formulation and operating assumptions, and record genuine BOM approval in `00_BOM/ASSUMPTIONS_AND_REVIEW.md`. Candidate status is not student approval.
2. Personally run Colab, check three worked calculations and be able to explain the service/working-capital trade-off. The independent machine audit is not evidence of the student's own work.
3. If native Power Query/slicers are required, execute the included M/DAX import kit in Excel desktop and save the workbook. M code provided, not claimed executed in Excel.
4. Create a public GitHub repo, upload contents, replace the repository placeholder in README and management recommendation using actual URL (edit `build_memo.py` and regenerate PDF). Submit the ZIP and URL to LMS. Confirm the inconsistent dates (cover 30 Nov; Section 7 10 Dec).
