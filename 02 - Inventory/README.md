# MaxFresh 125 g | Inventory Management Analytics
IBA Karachi · MGT-353 · Portfolio Milestone 2 · COLG (Colgate-Palmolive Pakistan)

**Illustrative model built from public information and synthetic data. Not company internal data.**

## Start here
Open `04_Documentation/Management_Recommendation.pdf`, then `MaxFresh_Inventory_Analytics.xlsx` and `03_Dashboards/MaxFresh_Dashboards.html` (offline browser). Three tabs, historical period/site/class selectors, and network-wide scenario selector. PNG exports are included.

**Status: complete analytical candidate, not student-certified submission.** Original frozen Milestone 1 v3 CSV was not provided; the replacement demand proxy is newly generated, not claimed as exact M1. BOM candidate `1.0-candidate` retains original quantities and IDs, corrects unit-basis labels and distinguishes loss-adjusted input. Student must review and explicitly approve, confirm public sources, independently check calculations, run code and insert actual GitHub URL in this README and recommendation. The original workbook and dialogue remain as draft evidence. Instructor's cover date is 30 Nov 2026, Section 7 says 10 Dec 2026; confirm.

## Reproduce
Python 3.11+; from extracted directory:
```sh
pip install -r requirements.txt
python prepare_bom.py
python run_analysis.py
python build_dashboards.py
python build_workbook.py  # requires artifact_tool, included in ChatGPT environment; existing xlsx provided
python package.py
```
`run_analysis.py` produces all transactional CSVs and policy/scenario/validation tables, using NumPy RNG seed 42. If authentic frozen M1 CSV is available, place it as `m1_frozen.csv` in root (columns per original M1, exact dates). This uses its shipment volume as a gross-demand proxy; real unconstrained demand is unknown. Rerun outputs, update memo and screenshots, and review results; do not merely change the source label. Browser export and Excel rendering are convenience outputs; CSV/Python analytical core does not require artifact_tool. No network access required for simulation. 

## Layout
- `00_BOM`: normalized BOM candidate, draft workbook/dialogue, original generator, assumptions and verification checklist, cost and monthly requirements, process map.
- `01_Data`: full normalized CSVs, 30,576 daily SKU-location observations (28 × 1,092), 156 weekly proxy rows, 1,721 orders, receipts, exceptions, production and dashboard fact.
- `02_Analysis`: policy statistics, 16 paired scenario outputs, validation report and KPI catalogue.
- `03_Dashboards`: self-contained HTML and three PNG exports.
- `04_Documentation`: two-page recommendation, workflow, data dictionary, ERD and integrity log.

## Scope and distinction
Five regional DCs, plant FG warehouse, 18 purchased materials, four equipment-linked spares; water produced on site. All orders, customers, locations beyond publicly reported plant locations, policies and operational quantities are modeled, not observed. Internal transfers do not count as sales. Unit-cost valuation is assumed direct materials + PKR 35 conversion for FG; PKR 100 per lost sale is a scenario penalty, not profit or verified margin. Service level used in safety stock is cycle service; reported fill rate is a different metric. Inventory value excludes goods in transit; costs omit purchase cost, revenue, tax, financing and capital investment. 

Repository URL: **[Student must insert actual public GitHub repository URL here]**. Upload extracted folder contents to public repo (no credentials). Submit one ZIP plus GitHub URL on LMS, as required by brief. Do not claim Power Query or native Excel slicers were executed: formula workbook and offline interactive dashboard are supplied; see workflow to complete native Excel steps if instructor requires them.

## Final technical additions
- `independent_audit.py` and `02_Analysis/independent_audit.csv`: 370 independent raw-data, BOM, scenario and cached workbook checks passed on the supplied outputs. Run after generation; workbook must match the data.
- `02_Analysis/Power_Query/`: ready-to-paste typed M queries, checked join design and DAX measures. Native Excel execution and slicers still require desktop Excel; do not claim they were created.
- `Reproduce_in_Colab.ipynb`: upload ZIP, run generator and audit, inspect outputs.
- `00_BOM/PUBLIC_EVIDENCE_ADDENDUM.md`: confirmed FY2025 gross vs net turnover and FY2026 financial anchors; full PSX reports not accessible in this verification pass.
- `04_Documentation/FINAL_SUBMISSION_CHECKLIST.md`: remaining student/account actions only. Run `python build_memo.py` as part of reproduction.
