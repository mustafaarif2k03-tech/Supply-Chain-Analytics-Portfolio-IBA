# Data dictionary
Illustrative model built from public information and synthetic data. Not company internal data.

All operational rows are synthetic or calculated; policy values are assumed. BOM source notes distinguish proxy/assumed inputs. Empty actual leads mean open orders; missing reliability indicates insufficient completed orders.

## costs_and_policy.csv
Grain: item-location key · 28 rows.

| Field | Definition | Type |
|---|---|---|
| key | unique item-location key | object |
| sku | finished product or material ID | object |
| location | site identifier | object |
| material_class | Material class; refer to source table and KPI catalogue. | object |
| uom | physical unit; never sum across units | object |
| unit_value | assumed PKR per UOM | float64 |
| assumed_daily_mean | Assumed daily mean; refer to source table and KPI catalogue. | float64 |
| promised_lead | Promised lead; refer to source table and KPI catalogue. | float64 |
| assumed_lead_sd | Assumed lead sd; refer to source table and KPI catalogue. | float64 |
| MOQ | minimum order quantity in item UOM | float64 |
| lot | order pack multiple in item UOM | float64 |
| order_cost | assumed PKR per order/setup | int64 |
| annual_holding_rate | assumed rate per year | float64 |
| storage_cost_per_unit_year | Storage cost per unit year; refer to source table and KPI catalogue. | float64 |
| shortage_cost_per_unit | assumed penalty PKR per lost DC tube | int64 |
| capacity | assumed item-specific maximum closing stock in UOM | float64 |
| shelf_life_days | Shelf life days; refer to source table and KPI catalogue. | int64 |
| criticality | Criticality; refer to source table and KPI catalogue. | object |
| current_rop | baseline trigger in item UOM | float64 |
| current_Q | baseline order lot in item UOM | float64 |
| review_policy | Review policy; refer to source table and KPI catalogue. | object |
| bom_version | candidate BOM version, not student approved | object |
| provenance | real/assumed/synthetic source description | object |

## dashboard_fact.csv
Grain: date × item-location · 30,576 rows.

| Field | Definition | Type |
|---|---|---|
| date | calendar date | object |
| key | unique item-location key | object |
| sku | finished product or material ID | object |
| location | site identifier | object |
| uom | physical unit; never sum across units | object |
| material_class | Material class; refer to source table and KPI catalogue. | object |
| gross_demand | customer requests at DC; plant transfer requests; planned production input or spare requirements elsewhere | float64 |
| fulfilled_demand | DC sales; plant shipments including backlog; actual input/spare consumption | float64 |
| lost_sales | unfilled customer demand at DC only | float64 |
| returns | resalable DC returns added to adjustments | float64 |
| promotion | synthetic promotion flag, DC only | int64 |
| seasonality | synthetic event stage flag, DC only | int64 |
| stockout_flag | customer shortage or independently constrained input/spare | int64 |
| opening_stock | prior closing on-hand | float64 |
| receipts | physical inflow; production receipt at plant | float64 |
| issues | physical outflow including sales/transfers/consumption | float64 |
| adjustments | returns less damage and expiry | float64 |
| closing_stock | opening + receipts − issues + adjustments | float64 |
| inventory_position | closing + on-order − backorders | float64 |
| allocated_stock | zero; reservations not modeled | float64 |
| on_order | requested but not received quantity | float64 |
| backorders | plant pending transfer orders only | float64 |
| aged_stock | remaining lots past age threshold | float64 |
| expired_qty | removed expired lots | float64 |
| damage_qty | removed damaged stock | float64 |
| order_qty | Order qty; refer to source table and KPI catalogue. | float64 |
| inventory_value | closing × unit cost PKR | float64 |
| bom_consumption | actual direct input quantity from BOM | float64 |
| reorder_alert | position <= current policy trigger | int64 |
| bom_version | candidate BOM version, not student approved | object |

## demand_daily.csv
Grain: date × item-location · 30,576 rows.

| Field | Definition | Type |
|---|---|---|
| date | calendar date | object |
| key | unique item-location key | object |
| sku | finished product or material ID | object |
| location | site identifier | object |
| uom | physical unit; never sum across units | object |
| material_class | Material class; refer to source table and KPI catalogue. | object |
| gross_demand | customer requests at DC; plant transfer requests; planned production input or spare requirements elsewhere | float64 |
| fulfilled_demand | DC sales; plant shipments including backlog; actual input/spare consumption | float64 |
| lost_sales | unfilled customer demand at DC only | float64 |
| returns | resalable DC returns added to adjustments | float64 |
| promotion | synthetic promotion flag, DC only | int64 |
| seasonality | synthetic event stage flag, DC only | int64 |
| stockout_flag | customer shortage or independently constrained input/spare | int64 |
| bom_version | candidate BOM version, not student approved | object |

## exceptions.csv
Grain: date × item × exception event · 1,204 rows.

| Field | Definition | Type |
|---|---|---|
| date | calendar date | object |
| key | unique item-location key | object |
| exception_type | Exception type; refer to source table and KPI catalogue. | object |
| quantity | Quantity; refer to source table and KPI catalogue. | float64 |
| uom | physical unit; never sum across units | object |

## inventory_daily.csv
Grain: date × item-location · 30,576 rows.

| Field | Definition | Type |
|---|---|---|
| date | calendar date | object |
| key | unique item-location key | object |
| sku | finished product or material ID | object |
| location | site identifier | object |
| uom | physical unit; never sum across units | object |
| opening_stock | prior closing on-hand | float64 |
| receipts | physical inflow; production receipt at plant | float64 |
| issues | physical outflow including sales/transfers/consumption | float64 |
| adjustments | returns less damage and expiry | float64 |
| closing_stock | opening + receipts − issues + adjustments | float64 |
| inventory_position | closing + on-order − backorders | float64 |
| allocated_stock | zero; reservations not modeled | float64 |
| on_order | requested but not received quantity | float64 |
| backorders | plant pending transfer orders only | float64 |
| aged_stock | remaining lots past age threshold | float64 |
| expired_qty | removed expired lots | float64 |
| damage_qty | removed damaged stock | float64 |
| order_qty | Order qty; refer to source table and KPI catalogue. | float64 |
| bom_version | candidate BOM version, not student approved | object |

## order_receipts.csv
Grain: receipt event (order_id + date + key; may repeat date) · 2,051 rows.

| Field | Definition | Type |
|---|---|---|
| order_id | Order id; refer to source table and KPI catalogue. | object |
| receipt_date | Receipt date; refer to source table and KPI catalogue. | object |
| key | unique item-location key | object |
| receipt_qty | one receipt event physical quantity | float64 |

## product_and_bom.csv
Grain: parent × component × version · 24 rows.

| Field | Definition | Type |
|---|---|---|
| bom_id | Bom id; refer to source table and KPI catalogue. | object |
| version | Version; refer to source table and KPI catalogue. | object |
| effective_from | Effective from; refer to source table and KPI catalogue. | object |
| parent_sku | Parent sku; refer to source table and KPI catalogue. | object |
| component_id | Component id; refer to source table and KPI catalogue. | object |
| component_name | Component name; refer to source table and KPI catalogue. | object |
| level | Level; refer to source table and KPI catalogue. | int64 |
| component_type | Component type; refer to source table and KPI catalogue. | object |
| quantity_per_parent | Quantity per parent; refer to source table and KPI catalogue. | float64 |
| parent_output_uom | Parent output uom; refer to source table and KPI catalogue. | object |
| component_uom | Component uom; refer to source table and KPI catalogue. | object |
| conversion_factor | Conversion factor; refer to source table and KPI catalogue. | float64 |
| gross_usage | Gross usage; refer to source table and KPI catalogue. | float64 |
| scrap_yield_percent | Scrap yield percent; refer to source table and KPI catalogue. | float64 |
| net_requirement | Net requirement; refer to source table and KPI catalogue. | float64 |
| sourcing_type | Sourcing type; refer to source table and KPI catalogue. | object |
| lead_time_days | Lead time days; refer to source table and KPI catalogue. | int64 |
| unit_cost_PKR | Unit cost pkr; refer to source table and KPI catalogue. | float64 |
| MOQ | minimum order quantity in item UOM | float64 |
| criticality | Criticality; refer to source table and KPI catalogue. | object |
| provenance_tag | Provenance tag; refer to source table and KPI catalogue. | object |
| source_or_assumption | Source or assumption; refer to source table and KPI catalogue. | object |
| low_base_high_range | Low base high range; refer to source table and KPI catalogue. | object |
| is_alternate | Is alternate; refer to source table and KPI catalogue. | int64 |
| alt_group | Alt group; refer to source table and KPI catalogue. | object |
| substitution_ratio | Substitution ratio; refer to source table and KPI catalogue. | float64 |
| physical_usage_per_parent | Physical usage per parent; refer to source table and KPI catalogue. | float64 |
| loss_adjusted_input_per_parent | Loss adjusted input per parent; refer to source table and KPI catalogue. | float64 |
| product_family | Product family; refer to source table and KPI catalogue. | object |
| bom_version | candidate BOM version, not student approved | object |

## production_daily.csv
Grain: date · 1,092 rows.

| Field | Definition | Type |
|---|---|---|
| date | calendar date | object |
| planned_tubes | daily capacity-limited production plan | int64 |
| actual_tubes | produced tubes after material constraint | int64 |
| capacity_tubes | assumed feasible daily capacity | int64 |
| production_gap | plan minus actual | int64 |
| water_kg | on-site DM water consumption from BOM | float64 |
| paste_kg | loss-adjusted paste used in filling | float64 |
| transfer_backlog | outstanding plant dispatch requests | float64 |
| spare_shortage_flag | one or more required spares unavailable | int64 |
| bom_version | candidate BOM version, not student approved | object |

## replenishment_orders.csv
Grain: order_id · 1,721 rows.

| Field | Definition | Type |
|---|---|---|
| order_id | Order id; refer to source table and KPI catalogue. | object |
| PR_ID | Pr id; refer to source table and KPI catalogue. | object |
| PO_ID | Po id; refer to source table and KPI catalogue. | object |
| order_type | Order type; refer to source table and KPI catalogue. | object |
| key | unique item-location key | object |
| sku | finished product or material ID | object |
| location | site identifier | object |
| supplier | Supplier; refer to source table and KPI catalogue. | object |
| order_date | Order date; refer to source table and KPI catalogue. | object |
| approval_date | Approval date; refer to source table and KPI catalogue. | object |
| ordered_qty | Ordered qty; refer to source table and KPI catalogue. | float64 |
| expected_date | Expected date; refer to source table and KPI catalogue. | object |
| actual_receipt_date | latest receipt observed; null if none; actual lead only on closed order | object |
| received_qty | Received qty; refer to source table and KPI catalogue. | float64 |
| partial_delivery | order split or partially received | int64 |
| bom_version | candidate BOM version, not student approved | object |
| status | Status; refer to source table and KPI catalogue. | object |
| actual_lead_time_days | calendar days to final receipt; null if open | float64 |

## sites_and_locations.csv
Grain: location · 6 rows.

| Field | Definition | Type |
|---|---|---|
| location | site identifier | object |
| site_type | Site type; refer to source table and KPI catalogue. | object |
| region | Region; refer to source table and KPI catalogue. | object |
| bin | Bin; refer to source table and KPI catalogue. | object |
| storage_type | Storage type; refer to source table and KPI catalogue. | object |
| capacity_basis | Capacity basis; refer to source table and KPI catalogue. | object |

## suppliers_and_lead_times.csv
Grain: supplier × material key · 22 rows.

| Field | Definition | Type |
|---|---|---|
| supplier_id | Supplier id; refer to source table and KPI catalogue. | object |
| key | unique item-location key | object |
| material | Material; refer to source table and KPI catalogue. | object |
| promised_lead_time_days | Promised lead time days; refer to source table and KPI catalogue. | float64 |
| assumed_lead_sd | Assumed lead sd; refer to source table and KPI catalogue. | float64 |
| reliability_assumption | Reliability assumption; refer to source table and KPI catalogue. | object |
| sourcing_category | Sourcing category; refer to source table and KPI catalogue. | object |
| provenance | real/assumed/synthetic source description | object |
| lead_mean | training completed-order actual mean lead days, or fallback | float64 |
| lead_sd | training sample SD lead days, or fallback | float64 |
| lead_n | Lead n; refer to source table and KPI catalogue. | int64 |
| reliability | fraction completed by promised lead in training | float64 |

## weekly_demand_proxy.csv
Grain: week start · 156 rows.

| Field | Definition | Type |
|---|---|---|
| week_start | Monday start | object |
| weekly_demand_proxy | replacement synthetic weekly gross proxy, not original M1 | int64 |
| promo_flag | Promo flag; refer to source table and KPI catalogue. | int64 |
| promo_depth | Promo depth; refer to source table and KPI catalogue. | float64 |
| event_stage | +1 peak, -1 holiday dip, 0 ordinary; approximate | int64 |
| exception_shock | Exception shock; refer to source table and KPI catalogue. | float64 |
| provenance | real/assumed/synthetic source description | object |
