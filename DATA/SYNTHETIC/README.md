# Procurement Analytics — MGT-353 (V3 lab)

**Status: reference and automation package; NOT a completed submission.**

This is the separate instructor-issued 10,000-line procure-to-pay lab, not the Colgate MaxFresh portfolio. The guide explicitly requires the original `P2P_10000_Lines.csv` (10,000 rows, 130 fields), `Supplier_Master.csv` (80 rows, 9 fields) and instructor `p2p_answer_key.py`. None of these files was supplied in this chat or located in accessible files. No rows have been invented and no raw-data validation is claimed. The instructor's published expected-result aggregates are reproduced as a clearly labelled reference, with excerpts where the guide shows only the top ten. The Python script is our own independent verifier, not the instructor's script.

## Package contents
- `reference/Procurement_Reference_Only.xlsx`: 13 expected-result analysis sheets, CONTROL benchmarks, formula KPI cards, three dashboard layouts, chart-data extracts, validation and AI audit logs. This contains aggregate data only; no DATA table, native queries, PivotTables or slicers. **Do not submit as a completed lab.**
- `reference/guide_tables.json`: structured guide benchmarks (slides 172–201); partial tables explicitly identified in workbook.
- `reference/*_reference.png`: rendered reference visualizations, not screenshots of an executed Excel workbook.
- `Findings_Note.pdf`: provisional one-page findings based on instructor benchmarks, not independent row-level results.
- `verify_p2p.py`: independent CSV verifier, group calculations, guide comparisons, SHA-256 hashes, optional Excel answer-key export. It stops if input files are missing.
- `build_excel_windows.py`: optional local Windows Excel automation for real Power Query, native pivots, chart sources, slicer attempts and KPI formulas. Syntax checked, not executed against Excel here. Excel COM compatibility, pivot filter settings, chart behavior and slicer connections need review.
- `Power_Query/`: six standalone M recipes, not connected to the reference workbook.
- `Task_Completion_Register.csv`: all 33 tasks and outstanding acceptance tests.
- `requirements.txt`: optional dependencies for local execution.

## How to produce the actual submission from the original course data
1. Place the instructor's two original CSVs in this folder. Do not edit the CSVs. Obtain `p2p_answer_key.py` from the instructor separately if required.
2. Run `python -m pip install xlsxwriter` then `python verify_p2p.py`. Inspect `computed/CONTROL.csv`, `VALIDATION_LOG.csv`, `KPI_Expected.csv`, `GUIDE_COMPARISON.csv`, and `audit.json`; the optional Excel answer key is also generated. The guide's published percentages and average days are rounded, so tolerances differ by metric. Investigate every discrepancy before submitting.
3. Windows desktop Excel: install `pywin32` (`python -m pip install pywin32`), then `python build_excel_windows.py`. It creates `Team_Procurement_Analytics.xlsx` if the native queries load successfully. If the Excel build rejects the Mashup connection or slicer API, use the supplied M recipes and the instructor's manual steps instead. Mac users should use the M recipes and the guide's native PivotTable/chart steps. Replace `REPLACE_WITH_ABSOLUTE_FOLDER_PATH` in each source query with the real folder, adjusting the path separator for Windows if necessary; create Supplier_Master, then P2P_Lines, then the four CHECK references. Load P2P_Lines to DATA as table tblP2P, leave CHECK queries connection-only. Refer to the guide for full native pivot formatting, top-10 chart filters, and report connections.
4. Run the instructor's original answer-key script separately in Colab (Task 31), compare every measure to the Excel workbook and our independent outputs. Check all-pivot totals and the individual displayed groups. Complete the owner and review date fields in validation and AI audit logs.
5. Test each Plant slicer, reset to All, confirm the intended charts move; label KPI cards all-plants. Save, close, reopen, Refresh All, confirm CONTROL B4 still matches. Capture actual three Excel dashboard PNGs and actual Python output screenshot; the reference PNGs are not substitutes. Have a classmate perform the handover test. Update the findings note if the raw results disagree and submit according to Task 33.

## Key limitations
- The 23 Nov 2026 overdue flag treats any recorded payment date as paid, even when it occurs after cutoff. It is the course definition, not a true as-of financial balance.
- OTIF is the mean of all line flags, including 858 unreceived lines as zeros. Delay averages exclude missing receipt dates. Mixed-UOM quantities are lab arithmetic only.
- First/last months are partial; do not infer a spending collapse from them. Procurement line values are not necessarily payments or inventory values.
- In the reference workbook, missing detailed aggregates are not fabricated; User Department substitutes the published top department-item pairs and low-OTIF supplier excerpt for unavailable full item/department delay/defect aggregates. The native build uses the actual fields requested by the guide when available.
