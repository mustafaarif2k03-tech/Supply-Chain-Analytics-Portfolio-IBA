# BOM candidate review and assumptions
Illustrative model built from public information and synthetic data. Not company internal data.

Version 0.9 draft preserved; candidate 1.0 keeps the formula quantities and IDs unchanged. `gross_usage` in legacy CSV means physical/theoretical usage; `net_requirement` means loss-adjusted input, not finished output. Added explicit aliases. Header basis corrected to one tube and one kg paste. Routing yields are descriptive and NOT multiplied again; BOM losses are sole consumption authority. Four alternatives excluded until qualified. 11 ingredients, 8 packaging/consumables, 15 equipment entries and 22 MRO entries retained. Water is internally produced and measured separately. All formulation, process, cost, MOQ and lead ranges are assumptions (see original workbook Assumptions, Verify_10 and normalized masters). The process diagram supplied with original draft is illustrative, retained for evidence; its 98% fill yield is unchanged.

## Ten student checks (not certified)
1. Verify plant assignment: Kotri assumed; exact SKU site not public.
2. Photograph Pakistani pack; proxy Saudi label is not proof of local formula or 1450 ppm fluoride.
3. Confirm pack and shipper configuration: 72 tubes/case, 60 cases/pallet assumed.
4. Confirm tube/cap material and whether caps are procured separately.
5. Verify FY2025 gross turnover anchor and public report/page references (E01-E08); E02/E05 only excerpts in prior history.
6. M1 price basis differs from retail evidence; M2 cost model does not use synthetic retail price. Verify true ex-factory, margin and penalty.
7. Verify each supplier quotation and cost ranges in material master.
8. Verify 98% fill yield and ingredient-specific losses; no extra routing yield applied.
9. Verify supplier locations, lead time, MOQ, disruption exposure and alternate qualification.
10. Verify equipment rates, shifts, maintenance records and installed line count. Capacity assumption: 90,000 saleable tubes/day, 6 days/week; 100 cartons/min × 20 operating hours × 0.8 uptime = 96,000 theoretical; 90,000 conservative. Dispensing assumed two parallel 2,000 kg/shift stations and three shifts; mixer assumed five 2,500 kg batches/day, premix split batches. These are scenario assumptions, not verified equipment facts. Lower actual capacity invalidates this model.

## Simulation-specific assumptions (low / base / high)
| Parameter | Low / base / high | Rationale |
|---|---|---|
| Daily productive capacity | 75k / 90k / 96k tubes | cartoning, batch constraints; not verified |
| FG conversion cost | 20 / 35 / 50 PKR/tube | illustrative conversion beyond material cost |
| Customer shortage penalty | 10 / 100 / 150 PKR/tube | non-recoverable contribution/service impact proxy |
| Annual holding rate | 16% / 20–22% / 26% | financing/handling assumption; storage added separately |
| Regional shares KHI/LHE/ISB/MUL/PEW | ±5 pp / 34,27,16,13,10% / ±5 pp | general trade proxy; normalized shares |
| Lead time variation | 10% / 20% / 30% of base days | synthetic supplier variability; DC 1 day assumed |
| Order costs | 0.8× / 12–50k external, 15k transfer, 25k production / 1.2× | administrative/setup proxy |
| Shelf life | material-specific, original master; FG 36 months | assumed; age alert at min(180 days,75% shelf life) |
| Service target | 90 / 95 / 98% | assumed cycle service, by criticality |
| Initial stock | initial ROP + half lot, cap 65% (MRO explicit) | warm-up; no future information |

Student approval/sign-off: __________________ Date: __________. Approve only after checking assumptions and rerunning. Current analysis is a conditional candidate, not approved v1.0.
