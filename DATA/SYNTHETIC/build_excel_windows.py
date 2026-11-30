"""Optional native Excel build (Windows desktop Excel 365/2021). Requires pywin32.
Unexecuted in this environment; review and run in your own Excel installation.
Original CSVs must be alongside this script. Run verify_p2p.py first.
"""
from pathlib import Path
import csv,sys
from verify_p2p import BASE,P,S,SPECS,CHARTS,NUM,DATES,ATTR,CUT,compute
import win32com.client as win32

def qstr(s):return '"'+str(s).replace('"','""')+'"'
def mlist(x):return '{'+','.join(map(qstr,x))+'}'
def source(p):return f'Table.PromoteHeaders(Csv.Document(File.Contents({qstr(p)}),[Delimiter=",",Encoding=65001,QuoteStyle=QuoteStyle.Csv]),[PromoteAllScalars=true])'
def query_texts():
    fields=','.join('{'+qstr(x)+', type number}' for x in sorted(NUM))+','+','.join('{'+qstr(x)+', type date}' for x in DATES)
    attr=mlist(ATTR); pref=mlist(['Supplier_Master.'+x for x in ATTR])
    return {'Supplier_Master':f'let Source = {source(S)}, Typed = Table.TransformColumnTypes(Source,{{{{"Supplier_ID",type text}}}}) in Typed',
    'P2P_Lines':f'''let
 Source = {source(P)},
 Blanks = Table.ReplaceValue(Source,"",null,Replacer.ReplaceValue,Table.ColumnNames(Source)),
 Typed = Table.TransformColumnTypes(Blanks,{{{fields}}},"en-US"),
 Joined = Table.NestedJoin(Typed,{{"Awarded_Supplier_ID"}},Supplier_Master,{{"Supplier_ID"}},"Supplier_Master",JoinKind.LeftOuter),
 Expanded = Table.ExpandTableColumn(Joined,"Supplier_Master",{attr},{pref}),
 Month = Table.AddColumn(Expanded,"PO_Month",each if [PO_Issue_Date]=null then null else Date.ToText([PO_Issue_Date],"yyyy-MM"),type text),
 Overdue = Table.AddColumn(Month,"Overdue_Unpaid_Flag",each if [Payment_Due_Date]=null then null else if [Payment_Date]=null and [Payment_Due_Date]<#date(2026,11,23) then 1 else 0,Int64.Type)
 in Overdue''',
    'CHECK_Duplicates':'let G=Table.Group(P2P_Lines,{"Line_ID"},{{"Rows",each Table.RowCount(_),Int64.Type}}), F=Table.SelectRows(G, each [Rows]>1) in F',
    'CHECK_PO_Quantity':'Table.AddColumn(P2P_Lines,"PO_Qty_Check",each if [PO_Quantity]=null then "FAIL" else if [PO_Quantity]>0 then "PASS" else "FAIL",type text)',
    'CHECK_Receipt':'Table.AddColumn(P2P_Lines,"Receipt_Check",each if [Received_Quantity]=null or [Accepted_Quantity]=null then "REVIEW" else if [Received_Quantity]>=0 and [Accepted_Quantity]>=0 and [Accepted_Quantity]<=[Received_Quantity] then "PASS" else "FAIL",type text)',
    'CHECK_Dates':'Table.AddColumn(P2P_Lines,"Date_Check",each if [PR_Created_Date]=null or [PO_Issue_Date]=null then "MISSING" else if [PR_Created_Date]<=[PO_Issue_Date] then "PASS" else "FAIL",type text)'}

def main():
    rows,outputs=compute(); app=win32.DispatchEx('Excel.Application');app.Visible=True; app.DisplayAlerts=False
    wb=app.Workbooks.Add(); data=wb.Worksheets(1);data.Name='DATA'
    def sheet(name):
        s=wb.Worksheets.Add(After=wb.Worksheets(wb.Worksheets.Count));s.Name=name;return s
    def write(s,h,v):
        s.Range(s.Cells(1,1),s.Cells(len(v)+1,len(h))).Value=tuple([tuple(h)]+[tuple(r) for r in v]);s.Rows(1).Font.Bold=True;s.Rows(1).Interior.Color=0x4D3017;s.Rows(1).Font.Color=0xFFFFFF;s.Columns.AutoFit()
    for name,m in query_texts().items():wb.Queries.Add(name,m)
    conn='OLEDB;Provider=Microsoft.Mashup.OleDb.1;Data Source=$Workbook$;Location=P2P_Lines;Extended Properties=""'
    lo=data.ListObjects.Add(0,conn,None,1,data.Range('A1'));lo.Name='tblP2P';lo.QueryTable.CommandType=2;lo.QueryTable.CommandText='SELECT * FROM [P2P_Lines]';lo.QueryTable.BackgroundQuery=False;lo.QueryTable.Refresh(False)
    if lo.ListRows.Count!=len(rows) or lo.ListColumns.Count!=136:raise RuntimeError('Power Query load does not reconcile. Inspect DATA before continuing.')
    control=sheet('CONTROL'); write(control,['Metric','Value'],[['Number of lines',None],['Unique line IDs',None],['Ordered value PKR',None],['Received quantity',None],['Accepted quantity',None],['Reporting cutoff',None],['Data file',P.name]])
    for i,f in enumerate(['=ROWS(tblP2P[Line_ID])','=COUNTA(UNIQUE(tblP2P[Line_ID]))','=SUM(tblP2P[PO_Line_Value_PKR])','=SUM(tblP2P[Received_Quantity])','=SUM(tblP2P[Accepted_Quantity])','=DATE(2026,11,23)'],2):control.Cells(i,2).Formula2=f
    control.Range('B4:B6').NumberFormat='#,##0.00';control.Range('B7').NumberFormat='dd-mmm-yyyy';control.Columns.AutoFit()
    val=sheet('VALIDATION_LOG');write(val,*outputs['VALIDATION_LOG']);val.Cells(1,5).Value='Student reviewer';val.Cells(1,6).Value='Review date'
    cache=wb.PivotCaches().Create(1,'tblP2P');piv={}; xl={'sum':-4157,'mean':-4106,'count':-4112}
    def pivot(s,name,ds,ms,fs,cell,sort=0,risk=False):
        pt=cache.CreatePivotTable(s.Range(cell),name);pt.ManualUpdate=True
        for i,d in enumerate(ds):
            pf=pt.PivotFields(d);pf.Orientation=2 if risk and i==1 else 1;pf.Position=1 if risk and i==1 else i+1
        for i,f in enumerate(fs,1):pf=pt.PivotFields(f);pf.Orientation=3;pf.Position=i
        for field,ag,label in ms:
            df=pt.AddDataField(pt.PivotFields(field),label,xl[ag]);df.NumberFormat='0.0%' if field=='Supplier_OTIF_Flag' else '#,##0.00' if ag=='mean' or field.endswith('_PKR') else '#,##0'
        if name=='PIVOT_15':df=pt.AddDataField(pt.PivotFields('PO_Line_Value_PKR'),'Share %',xl['sum']);df.Calculation=8;df.NumberFormat='0.00%'
        pt.ManualUpdate=False
        if ds!=['PO_Month'] and not risk:
            try:pt.PivotFields(ds[0]).AutoSort(1 if name=='PIVOT_18' else 2,ms[sort][2])
            except Exception as e:print('Review pivot sort:',name,e)
        return pt
    for n,ds,ms,fs,sort in SPECS:
        s=sheet(n);piv[n]=pivot(s,n,ds,ms,fs,'A5',sort,n=='PIVOT_25B');s.Columns.AutoFit()
    # Chart pivot source tables share cache; charts are placed on audience pages.
    cd=sheet('CHART_DATA');cp={}
    for i,(n,ds,ms) in enumerate(CHARTS):
        cell=cd.Cells(3,1+9*i).Address;pt=pivot(cd,'Chart_'+n,ds,ms,[],cell,0,n=='Risk');cp[n]=pt
        if n in ('Supplier','Open_item','Scorecard'):
            try:pt.PivotFields(ds[0]).PivotFilters.Add2(1,pt.DataFields(3 if n=='Scorecard' else 1),10)
            except Exception as e:print('Top 10 filter requires manual review',n,e)
    def cardformula(f):return f
    common=[('Ordered spend (PKR bn)','=CONTROL!B4/1E9','0.00'),('Realised savings (PKR bn)','=SUM(tblP2P[Realized_Sourcing_Savings_PKR])/1E9','0.00'),('Discount leakage (PKR m)','=SUM(tblP2P[Discount_Leakage_PKR])/1E6','0.0')]
    specs={'PROCUREMENT_MANAGER':(common+[('OTIF','=AVERAGE(tblP2P[Supplier_OTIF_Flag])','0.0%')],['Category','Supplier','Cycle','Quality','Invoice'],'Review Capex sourcing and invoice exceptions; escalate poor supplier OTIF.'),'USER_DEPARTMENT':([('Open PO lines','=COUNTIF(tblP2P[Open_PO_Quantity],">0")','#,##0'),('Late delivery lines','=COUNTIF(tblP2P[Delivery_Delay_Days],">0")','#,##0'),('Accepted quantity','=CONTROL!B6','#,##0'),('Rejected quantity','=SUM(tblP2P[Rejected_Quantity])','#,##0')],['Cycle','Dept_delay','Open_item','Quality'],'Escalate open orders by item and investigate delay and rejection drivers.'),'CEO':(common+[('Top five supplier share','=SUMPRODUCT(LARGE(SUMIF(tblP2P[Supplier_Name],UNIQUE(tblP2P[Supplier_Name]),tblP2P[PO_Line_Value_PKR]),{1,2,3,4,5}))/CONTROL!B4','0.00%')],['Trend','Category','Risk','Contract','Payment'],'Prioritise high-risk strategic suppliers and overdue invoice exposure.')}
    for name,(cards,charts,action) in specs.items():
        s=sheet(name);s.Columns('A:O').ColumnWidth=13;s.Range('A1:O1').Merge();s.Range('A1').Value=name+' | reporting cutoff 23 Nov 2026';s.Range('A1').Font.Size=18;s.Range('A2').Value='KPI cards: all plants. Chart filters: see slicer.'
        for i,(label,f,fmt) in enumerate(cards):
            col=1+3*i;s.Range(s.Cells(4,col),s.Cells(4,col+2)).Merge();s.Cells(4,col).Value=label;s.Range(s.Cells(5,col),s.Cells(6,col+2)).Merge();s.Cells(5,col).Formula2=f;s.Cells(5,col).NumberFormat=fmt;s.Cells(5,col).Font.Size=20
        for i,n in enumerate(charts):
            co=s.ChartObjects().Add(12+(i%2)*460,125+(i//2)*260,445,245);ch=co.Chart;ch.SetSourceData(cp[n].TableRange1);ch.ChartType=4 if n=='Trend' else 52 if n=='Risk' else 51;ch.HasTitle=True;ch.ChartTitle.Text=n+' | '+('PKR' if n in ['Category','Supplier','Invoice','Trend','Risk','Contract','Payment'] else 'days' if n in ['Cycle','Dept_delay'] else 'quantity')
        s.Cells(55,1).Value='Action: '+action
        try:
            sc=wb.SlicerCaches.Add2(cp[charts[0]],'Plant','Plant_'+name)
            for n in charts[1:]:sc.PivotTables.AddPivotTable(cp[n])
            sc.Slicers.Add(s,None,'Slicer_'+name,'Plant',930,125,150,165)
        except Exception as e:print('Slicer build needs manual review:',name,e)
    audit=sheet('AI_AUDIT_LOG');write(audit,['KPI','AI suggestion','Decision','Evidence / final wording'],[['OTIF','Exclude open lines','Rejected for lab','All 0/1 flags, includes unreceived lines'],['Overdue','Use status only','Rejected','Due before cutoff and no payment date'],['Ordered spend','Treat as paid cash','Rejected','Separate ordered, invoiced and paid'],['Quantity','Aggregate as physical units','Rejected','Mixed UOM: lab quantity sums only']])
    app.CalculateFull();out=BASE/'Team_Procurement_Analytics.xlsx';wb.SaveAs(str(out),51);app.DisplayAlerts=True
    print('Saved',out,'— perform Excel refresh, filter test, screenshot and student acceptance before submission.')
if __name__=='__main__':main()
