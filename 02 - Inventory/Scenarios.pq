LoadCsv("02_Analysis/scenario_results.csv", {
    {"scenario", type text},
    {"policy", type text},
    {"demand", type number},
    {"fulfilled", type number},
    {"lost", type number},
    {"holding", type number},
    {"ordering", type number},
    {"shortage", type number},
    {"production_gap", type number},
    {"stockout_dc_days", type number},
    {"expired_value", type number},
    {"orders", type number},
    {"fill_rate", type number},
    {"average_inventory_value", type number},
    {"relevant_cost", type number}
})
