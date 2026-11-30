LoadCsv("01_Data/suppliers_and_lead_times.csv", {
    {"supplier_id", type text},
    {"key", type text},
    {"material", type text},
    {"promised_lead_time_days", type number},
    {"assumed_lead_sd", type number},
    {"reliability_assumption", type text},
    {"sourcing_category", type text},
    {"provenance", type text},
    {"lead_mean", type number},
    {"lead_sd", type number},
    {"lead_n", type number},
    {"reliability", type number}
})
