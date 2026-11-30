# KPI catalogue
Illustrative model built from public information and synthetic data. Not company internal data.

| KPI | Formula / grain | Filters / exclusions / double-count risk |
|---|---|---|
| Mean demand / SD | mean and sample STDEV.S of gross daily requirement by key, 728 training days | Customer gross demand DC only; plant requests/material planned consumption different meaning; no unit mixing |
| Lead mean / SD | average and sample SD of order-to-final receipt calendar days, closed by cutoff | Exclude open orders; fallback assumed if <2; split receipt lines must not duplicate orders |
| Lead reliability | closed by cutoff with actual lead <= promised / closed sample | By key; incomplete orders excluded, possible censoring |
| DLT, SD_DLT | mean × L; sqrt(L×SD²+mean²×leadSD²) | by key; independent variable lead/demand; fixed L has leadSD=0 |
| Safety stock / ROP | Z×SD_DLT; DLT+SS | Service target CSL; plant and MRO formula diagnostic only; recommended trigger overrides |
| EOQ | sqrt(2 × annual demand × order cost / holding unit/year) | 365 calendar days; holding = unit value × rate + storage; round lot/MOQ/cap; intermittent override |
| Inventory position | closing + on-order − backorders | Daily key; no external customer backorders; plant internal request backlog |
| Customer fill | sum fulfilled / sum gross | DCs only; exclude plant and all inputs; returns not netted from gross fill |
| Lost sales | gross − fulfilled | DCs only; tube units; no RM or transfer lost units |
| Stockout/constraint days | sum stockout_flag | item-days; material flag means availability below planned requirements, not every production shortfall |
| Inventory value | closing qty × unit cost; average daily sum across items | PKR; do not sum dates as stock; excludes pipeline, includes FG conversion; separate internal transfer inventory while in transit |
| Turnover | annualized issue qty / avg daily closing qty by key | Internal material issues/plant transfers not consolidated revenue COGS; report item turnover not pooled physical quantity |
| Days supply | mean closing stock / mean daily gross demand | same item and UOM; zero demand undefined; training gross mean vs full-history stock explicitly |
| ABC | annualized issue value ranked within FG network or purchased/MRO scope, cumulative preceding share 80/95% | FG network includes internal throughput, not combined with material ranking |
| XYZ | SD/mean CV: X <0.5, Y <1, Z otherwise | intermittent MRO Z; CV not sole risk measure |
| Aged stock | sum remaining lots ≥min(180 days,75% shelf life), × unit cost for value | end-of-period snapshot; not synonymous obsolete |
| Production gap | planned − actual finished tubes | production daily, count once; capacity reductions before plan mean gap excludes demand lost to reduced capacity |
| Relevant cost | holding + ordering/setup + external lost units × penalty + expiry value | scenario/test 364 days; no purchase cost, tax, damage writeoff or revenue; no internal shortage penalty duplication |
| Avoided stockout exposure | baseline lost − improved lost; multiply by assumed PKR 100 | same scenario, same initial state; not realized savings |
