LoadCsv("01_Data/production_daily.csv", {
    {"date", type date},
    {"planned_tubes", type number},
    {"actual_tubes", type number},
    {"capacity_tubes", type number},
    {"production_gap", type number},
    {"water_kg", type number},
    {"paste_kg", type number},
    {"transfer_backlog", type number},
    {"spare_shortage_flag", type number},
    {"bom_version", type text}
})
