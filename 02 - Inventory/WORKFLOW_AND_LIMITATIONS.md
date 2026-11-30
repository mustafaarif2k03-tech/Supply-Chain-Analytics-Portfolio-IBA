# Workflow, controls and limitations
Illustrative model built from public information and synthetic data. Not company internal data.

## Power Query and Excel steps (student execution required)
1. Extract ZIP. Excel Data > Get Data > From Text/CSV; import `dashboard_fact.csv`, `costs_and_policy.csv`, `replenishment_orders.csv`, `order_receipts.csv`, `production_daily.csv`, `inventory_analytics.csv`, `scenario_results.csv`, `sites_and_locations.csv`. Load as connection only and Add to Data Model. `dashboard_fact` is already joined at date × item-location grain. Change `date`, order/receipt dates to Date; key/sku/location/UOM to Text; quantities/costs to Decimal Number; flags to Whole Number. Keep blank actual receipt and lead times on open orders, and undefined fill rates on non-DCs. Never zero-fill missing leads. Remove duplicates only after inspecting key violations; the supplied unique-grain check passes.
2. Create DimItem from costs_and_policy (unique key), DimSite (unique location), DimDate (unique date), DimOrder (unique order_id). Relationships 1:* from dimensions to facts. `order_receipts` has many receipts per order; do not join order quantity to every receipt and sum. Aggregate receipts by order first, or use separate facts. Do not join production to each item-day and sum production; join at date aggregate only. For BOM consumption join direct item to component ID, excluding alternates and separately handling SFG/water. No many-to-many join of BOM rows with all locations.
3. Refresh. Build PivotTables by material class, site, month. Insert slicers for site, class and date; Report Connections to relevant pivots. For DC fill measure: DIVIDE(SUM fulfilled for DCs,SUM gross for DCs). Use average of daily summed inventory value (not sum of daily snapshots). Site/role measures: see KPI catalogue. Use formula columns in supplied workbook to check DLT, SS, ROP, EOQ and BOM cost; compare Python differences near zero.
4. Save actual Excel Power Query query steps and slicers if instructor specifically requires native Excel. This environment produced a formula workbook and tested offline HTML interactive dashboard; did not execute desktop Power Query or native slicers. Dashboard filters are not represented as Excel slicers. 

## ERD / grain
```mermaid
erDiagram
    SITE ||--o{ ITEM_LOCATION : hosts
    ITEM_LOCATION ||--o{ DAILY_FACT : identifies
    ITEM_LOCATION ||--o{ ORDER : requests
    ORDER ||--o{ ORDER_RECEIPT : receives
    ITEM_LOCATION ||--o{ EXCEPTION : experiences
    PRODUCT ||--o{ BOM_LINE : parent
    MATERIAL ||--o{ BOM_LINE : component
    EQUIPMENT ||--o{ EQUIPMENT_MATERIAL_LINK : consumes
    MATERIAL ||--o{ EQUIPMENT_MATERIAL_LINK : spare
    DATE ||--o{ DAILY_FACT : observes
    DATE ||--o{ PRODUCTION : records
```
Key `item_location.key` identifies plant FG, each DC FG or component/spare at Kotri. Daily fact joins by date/key; separate receipt events by order_id/receipt_date; production one date. `product_and_bom` grain parent/component/version; multiple levels never aggregate as independent finished output.

## Method and assumptions
Training first 728 days, test final 364. Baseline policy set before simulation using assumed volume, lead, MOQ and buffer; train estimates mean/sample SD on gross requirements and observed completed orders (final receipt). Order lead excludes open cases; potential censoring noted. Fixed lead uses sqrt(L)*sd; variable lead assumes independent daily demand and lead time; normal cycle-service Z via inverse standard normal. Compute unrounded EOQ then MOQ and pack rounding, cap by capacity; actual ordered qty capped by available inventory position headroom. Plant production trigger overrides naive EOQ; capacity bound and material availability constrain output. MRO min/max criticality override. Demand/lead times may be correlated during events, so normal formulas diagnostic, not guarantees. Compare paired test simulations from identical end-training state with common exogenous demand, maintenance and indexed delay draws. Changes in order timing cause different realized delays (not identical order-by-order random draws). No tuning using test actuals. Scenarios: lengthen sampled lead 30%, expand deviations around assumed daily means 25%, vary service Z for 90/95/98 (baseline unchanged), raise holding 20% and re-round EOQ, imported supplier lead +30 days for orders during 60-day shock and 14-day 25% capacity reduction. Model does not claim exact real company service or optimal mathematical solution. Scenario comparison reports test totals, not annual extrapolated savings.

## Known limitations
Original M1 v3 CSV missing; 156-week replacement proxy approximates reported mean/std and promo count but not exact values or original frozen hash. Demand proxy is treated as gross requests; historical shipped volumes cannot identify true lost sales. BOM source is an overseas label proxy; supplier names, quantities, site allocation and all transactions are synthetic. Initial stock and lead costs assumed; no explicit supplier payment terms, actual contribution margin or inbound in-transit valuation. On-hand inventory value is a proxy for working capital, not total net working capital. No explicit purchase costs in relevant-cost objective because it evaluates inventory policies; cost difference is modeled penalty savings, not realized earnings. Transfer and RM consumption are internal, never counted as retail sales. FG/pack quantities may be fractional in damage or bulk equivalent accounting; order lots rounded. Aging uses receipt-order FIFO approximation, preserves lot birth dates on transfers; no separate lot master exported. Expiry and damage flags may be zero/rare; no fabricated counts. Allocated stock zero (no reservation logic); customer lost sales not backordered; plant pending requests are backorders. Emergency purchases and cycle-count variance not explicitly simulated. No procurement quotation workflow required for M2 beyond order records; PR/PO IDs synthetic. No actual internal company data. No student sign-off, public source re-verification, GitHub creation or LMS upload performed.
