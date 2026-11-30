LoadCsv("01_Data/demand_daily.csv", {
    {"date", type date},
    {"key", type text},
    {"sku", type text},
    {"location", type text},
    {"uom", type text},
    {"material_class", type text},
    {"gross_demand", type number},
    {"fulfilled_demand", type number},
    {"lost_sales", type number},
    {"returns", type number},
    {"promotion", type number},
    {"seasonality", type number},
    {"stockout_flag", type number},
    {"bom_version", type text}
})
