let
    D = Demand,
    I = Inventory,
    Check = if Table.RowCount(D) <> Table.RowCount(Table.Distinct(D,{"date","key"})) or Table.RowCount(I) <> Table.RowCount(Table.Distinct(I,{"date","key"})) then error "Duplicate daily keys" else D,
    Joined = Table.NestedJoin(Check,{"date","key"},I,{"date","key"},"Stock",JoinKind.LeftOuter),
    Checked = if Table.RowCount(D) <> Table.RowCount(I) or List.AnyTrue(List.Transform(Joined[Stock],each Table.RowCount(_) <> 1)) then error "Missing or unmatched inventory keys" else Joined,
    StockCols = List.RemoveItems(Table.ColumnNames(I),{"date","key","sku","location","uom","bom_version"}),
    Expanded = Table.ExpandTableColumn(Checked,"Stock",StockCols),
    Policy = Table.NestedJoin(Expanded,{"key"},DimItem,{"key"},"Policy",JoinKind.LeftOuter),
    Verified = if List.AnyTrue(List.Transform(Policy[Policy],each Table.RowCount(_) <> 1)) then error "Invalid item-policy key" else Policy,
    Costs = Table.ExpandTableColumn(Verified,"Policy",{"unit_value","current_rop"}),
    Valued = Table.AddColumn(Costs,"inventory_value",each [closing_stock]*[unit_value],type number),
    Alert = Table.AddColumn(Valued,"reorder_alert",each if [inventory_position] <= [current_rop] then 1 else 0,Int64.Type),
    Residual = Table.AddColumn(Alert,"balance_residual",each [opening_stock]+[receipts]-[issues]+[adjustments]-[closing_stock],type number),
    Final = if List.AnyTrue(List.Transform(Residual[balance_residual],each Number.Abs(_) > 0.00001)) then error "Stock flow does not reconcile" else Residual
in
    Final
