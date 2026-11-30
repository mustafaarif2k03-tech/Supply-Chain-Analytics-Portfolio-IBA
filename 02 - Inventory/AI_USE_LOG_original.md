# AI-use and correction log: 00_BOM (Milestone 2)

*Illustrative model built from public information and synthetic data. Not company internal data.*

| # | What the AI did | What was checked or corrected | Student action still needed |
|---|---|---|---|
| 1 | Ran the BOM discovery prompt (Phases A to E) for Colgate-Palmolive (Pakistan), MaxFresh Red Gel 125 g, using web searches and one fetched PSX report (E01). | Sources are listed in evidence_register.csv with what each supports and its limits. Only E01 was read in full; E02 and E05 were seen in search excerpts only. | Open E02 and E05 and confirm; re-check E01 page numbers. |
| 2 | Wrote the draft formulation, pack quantities, yields, costs, machines and MRO list. | All are tagged ASSUMED unless a public source supports them. The ingredient list comes from a Saudi proxy label (E03), not the Pakistan label. | Verify the ten items in the Verify_10 sheet. |
| 3 | **Error found:** the first validation test for compounding yield used a wrong expected band (130 to 135 kg) and failed. | The BOM arithmetic was right: ingredients 129.67 kg versus paste net 129.08 kg is an implied yield of 99.54%. The test was rewritten to check the implied yield lies between 98.5% and 100%. The BOM was not changed to pass the test. | Understand why gross, net and yield differ. |
| 4 | **Cross-milestone flags raised by the AI:** (a) Milestone 1 price (PKR 255 to 348) is above the Pakistan retail list price of Rs 325 (E04); (b) the revenue anchor PKR 156.69 bn fits FY2025 gross turnover, while an FY2026 annual report now exists; (c) an earlier assumption of a 31 December fiscal year was wrong (it is 30 June) and was corrected in Milestone 1. | Not silently changed. Milestone 1 data stays frozen. Milestone 2 uses its own price basis (assumption A27). | Decide how to disclose (a) and (b) in your report. |
| 5 | Explosion and monthly requirements built with live Excel formulas. | Recalculated and compared with Python: material cost PKR 89,548.42 per 1,000 tubes in both. | Be able to explain the three-step roll-up: gross, net with yield, cost. |
