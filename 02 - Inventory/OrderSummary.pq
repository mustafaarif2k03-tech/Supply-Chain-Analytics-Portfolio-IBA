let
    ReceiptTotals = Table.Group(Receipts,{"order_id"},{{"receipt_total",each List.Sum([receipt_qty]),type number},{"receipt_count",each Table.RowCount(_),Int64.Type}}),
    Joined = Table.NestedJoin(Orders,{"order_id"},ReceiptTotals,{"order_id"},"ReceiptsAgg",JoinKind.LeftOuter),
    Expanded = Table.ExpandTableColumn(Joined,"ReceiptsAgg",{"receipt_total","receipt_count"}),
    Zero = Table.ReplaceValue(Expanded,null,0,Replacer.ReplaceValue,{"receipt_total","receipt_count"}),
    Residual = Table.AddColumn(Zero,"receipt_residual",each [received_qty]-[receipt_total],type number),
    Validated = if List.AnyTrue(List.Transform(Residual[receipt_residual],each Number.Abs(_) > 0.00001)) then error "Receipts do not reconcile" else Residual
in
    Validated
