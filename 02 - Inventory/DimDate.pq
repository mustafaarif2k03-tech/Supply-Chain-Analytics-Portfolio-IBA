let
    Start = List.Min(Demand[date]),
    Finish = List.Max(Demand[date]),
    Dates = Table.FromList(List.Dates(Start,Duration.Days(Finish-Start)+1,#duration(1,0,0,0)),Splitter.SplitByNothing(),{"date"}),
    Typed = Table.TransformColumnTypes(Dates,{{"date",type date}}),
    Month = Table.AddColumn(Typed,"month",each Date.StartOfMonth([date]),type date),
    Split = Table.AddColumn(Month,"period",each if [date] < #date(2025,10,6) then "Train" else "Test",type text)
in
    Split
