LoadCsv("01_Data/exceptions.csv", {
    {"date", type date},
    {"key", type text},
    {"exception_type", type text},
    {"quantity", type number},
    {"uom", type text}
})
