"""Independent row-level verification; use ORIGINAL instructor CSVs. Never edits source files.
Run: python verify_p2p.py. Requires Python 3.10+, no third-party modules for CSV checks.
Optional: pip install xlsxwriter to also export Answer_Key_From_Python.xlsx.
"""
from pathlib import Path
from collections import defaultdict, Counter
from datetime import date
import csv, json, hashlib, math, sys
BASE=Path(__file__).resolve().parent
OUT=BASE/'computed'; CUT=date(2026,11,23)
P=BASE/'P2P_10000_Lines.csv'; S=BASE/'Supplier_Master.csv'
ATTR=['Segment','Risk_Rating','Qualification_Status','Activity_Status']
# output sheet, row dimensions, measures (field, aggregation, label), filters, sort measure index
M=lambda f,a='sum',l=None:(f,a,l or f'{a.title()} of {f}')
SP=M('PO_Line_Value_PKR'); N=M('Line_ID','count'); OT=M('Supplier_OTIF_Flag','mean'); DEL=M('Delivery_Delay_Days','mean'); REJ=M('Rejected_Quantity'); INV=M('Invoice_Net_Value_PKR'); PAID=M('Amount_Paid_PKR'); OPEN=M('Open_PO_Quantity'); SAV=M('Realized_Sourcing_Savings_PKR'); LEAK=M('Discount_Leakage_PKR'); PR=M('PR_to_PO_Days','mean')
SPECS=[('PIVOT_14',['Spend_Category'],[SP,N],['Plant','Fiscal_Month'],0),('PIVOT_15',['Supplier_Name'],[SP,N],['Plant','Spend_Category'],0),('PIVOT_16',['User_Department','Plant'],[SP],['Fiscal_Month','Spend_Category'],0),('PIVOT_17',['User_Department'],[PR,N],['Priority','Purchase_Type'],0),('PIVOT_18',['Supplier_Name'],[OT,DEL,N],['Plant','Spend_Category'],0),('PIVOT_19',['Supplier_Name','Quality_Issue_Type'],[REJ,M('NCR_ID','count')],['Quality_Status','Plant'],0),('PIVOT_20',['Three_Way_Match_Status'],[N,INV],['Plant','Supplier_Name'],1),('PIVOT_21',['Spend_Category'],[SAV,LEAK],['Supplier_Name','Fiscal_Month'],0),('PIVOT_22',['Payment_Status'],[INV,PAID,N,M('Overdue_Unpaid_Flag')],['Supplier_Name','Plant'],0),('PIVOT_23',['PO_Month'],[SP],[],0),('PIVOT_24',['User_Department','Item_Description'],[OPEN,REJ],['Plant'],0),('PIVOT_25A',['Supplier_Name'],[OT,REJ,SP,N],[],2),('PIVOT_25B',['Supplier_Master.Segment','Supplier_Master.Risk_Rating'],[SP],[],0)]
CHARTS=[('Category',['Spend_Category'],[SP]),('Supplier',['Supplier_Name'],[SP]),('Cycle',['User_Department'],[PR]),('Quality',['Quality_Issue_Type'],[REJ]),('Invoice',['Three_Way_Match_Status'],[INV]),('Dept_delay',['User_Department'],[DEL]),('Open_item',['Item_Description'],[OPEN]),('Trend',['PO_Month'],[SP]),('Risk',['Supplier_Master.Segment','Supplier_Master.Risk_Rating'],[SP]),('Contract',['Contract_Compliant'],[SP]),('Payment',['Payment_Status'],[INV,PAID]),('Scorecard',['Supplier_Name'],[OT,REJ,SP,N])]
NUM={m[0] for _,_,ms,*_ in SPECS for m in ms if m[1]!='count'}|{m[0] for _,_,ms in CHARTS for m in ms if m[1]!='count'}|{'PO_Quantity','Received_Quantity','Accepted_Quantity'}
NUM.discard('Overdue_Unpaid_Flag')
DATES=['PR_Created_Date','PO_Issue_Date','GR_Date','Invoice_Date','Payment_Date','Payment_Due_Date']
def read(path):
    with path.open(encoding='utf-8-sig',newline='') as f:
        r=csv.DictReader(f); return r.fieldnames,list(r)
def write(name,headers,rows):
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(headers);w.writerows(rows)
def compute():
    missing=[x.name for x in [P,S] if not x.is_file()]
    if missing: raise SystemExit('STOP: supply original instructor file(s): '+', '.join(missing)+'. No replacement rows generated.')
    ph,raw=read(P);sh,sup=read(S)
    required=NUM|set(DATES)|{'Line_ID','Awarded_Supplier_ID','NCR_ID'}|{d for _,ds,_,fs,_ in SPECS for d in ds+fs if not d.startswith('Supplier_Master.') and d!='PO_Month'}|{d for _,ds,_ in CHARTS for d in ds if not d.startswith('Supplier_Master.') and d!='PO_Month'}
    absent=required-set(ph); missing_s={'Supplier_ID',*ATTR}-set(sh)
    if absent or missing_s:raise SystemExit(f'STOP missing columns: P2P={sorted(absent)} supplier={sorted(missing_s)}')
    ids=Counter(r['Supplier_ID'] for r in sup)
    if any(not k or n!=1 for k,n in ids.items()):raise SystemExit('STOP supplier key missing or duplicate; join would be unsafe')
    lookup={r['Supplier_ID']:r for r in sup}; rows=[]; errors=[]
    for i,r in enumerate(raw,2):
        d=dict(r)
        for k in NUM:
            try:
                x=float(r[k]) if r[k].strip() else None
                if x is not None and not math.isfinite(x):raise ValueError('nonfinite')
                d[k]=x
            except ValueError:errors.append((i,k,r[k]))
        for k in DATES:
            try:d[k]=date.fromisoformat(r[k].strip()) if r[k].strip() else None
            except ValueError:errors.append((i,k,r[k]))
        if errors: raise SystemExit(f'STOP conversion failure (row, column, value): {errors[:10]}')
        match=lookup.get(r['Awarded_Supplier_ID'],{})
        for k in ATTR:d['Supplier_Master.'+k]=match.get(k)
        d['PO_Month']=d['PO_Issue_Date'].strftime('%Y-%m') if d['PO_Issue_Date'] else None
        d['Overdue_Unpaid_Flag']=None if d['Payment_Due_Date'] is None else int(d['Payment_Date'] is None and d['Payment_Due_Date']<CUT)
        rows.append(d)
    OUT.mkdir(exist_ok=True)
    count=Counter(d['Line_ID'] for d in rows); missingjoin=sum(d['Awarded_Supplier_ID'] not in lookup for d in rows)
    checks=[('Duplicate Line_ID rows',sum(v for v in count.values() if v>1),0),('Missing Line_ID',sum(not d['Line_ID'] for d in rows),0),('PO quantity not positive',sum(d['PO_Quantity'] is None or d['PO_Quantity']<=0 for d in rows),0),('Receipt',sum(d['Received_Quantity'] is not None and d['Accepted_Quantity'] is not None and not 0<=d['Accepted_Quantity']<=d['Received_Quantity'] for d in rows),sum(d['Received_Quantity'] is None or d['Accepted_Quantity'] is None for d in rows)),('Dates',sum(d['PR_Created_Date'] is not None and d['PO_Issue_Date'] is not None and d['PR_Created_Date']>d['PO_Issue_Date'] for d in rows),sum(d['PR_Created_Date'] is None or d['PO_Issue_Date'] is None for d in rows)),('Missing supplier join',missingjoin,0),('OTIF outside 0/1',sum(d['Supplier_OTIF_Flag'] not in (0,1,None) for d in rows),sum(d['Supplier_OTIF_Flag'] is None for d in rows))]
    def agg(rs,m):
        f,a,l=m;v=[r[f] for r in rs if r[f] is not None and r[f]!=''];return len(v) if a=='count' else sum(v) if a=='sum' else sum(v)/len(v) if v else None
    def grouped(ds,ms,sort=0,ascending=False):
        groups=defaultdict(list)
        for r in rows:groups[tuple(r[d] if r[d] not in ('',None) else '(blank)' for d in ds)].append(r)
        vals=[list(k)+[agg(rs,m) for m in ms] for k,rs in groups.items()]
        if ds==['PO_Month']:vals.sort(key=lambda x:x[0])
        else:vals.sort(key=lambda x:(x[len(ds)+sort] is None, (x[len(ds)+sort] or 0)*(1 if ascending else -1)))
        return [*ds,*[m[2] for m in ms]],vals
    total=agg(rows,SP); spend_by_supplier=grouped(['Supplier_Name'],[SP])[1]; flags=Counter(d['Overdue_Unpaid_Flag'] for d in rows)
    kpis=[('Ordered spend PKR',total,121977606831.18),('Realised savings PKR',agg(rows,SAV),16339005756.26),('Discount leakage PKR',agg(rows,LEAK),259481564.78),('Supplier OTIF',agg(rows,OT),.188),('Open PO lines',sum((d['Open_PO_Quantity'] or 0)>0 for d in rows),2730),('Late delivery lines',sum((d['Delivery_Delay_Days'] or 0)>0 for d in rows),6311),('Accepted quantity',agg(rows,M('Accepted_Quantity')),516561),('Rejected quantity',agg(rows,REJ),10731),('Top 5 share',sum(x[1] for x in spend_by_supplier[:5])/total if total else None,.0984),('Overdue unpaid lines',flags[1],2984),('Overdue unpaid exposure PKR',sum((d['Invoice_Net_Value_PKR'] or 0)-(d['Amount_Paid_PKR'] or 0) for d in rows if d['Overdue_Unpaid_Flag']==1),39795321493.74),('Compliant spend share',sum((d['PO_Line_Value_PKR'] or 0) for d in rows if str(d['Contract_Compliant']).strip().lower()=='true')/total if total else None,.663)]
    def status(a,b,tol):return 'MATCH' if a is not None and abs(a-b)<=tol else 'INVESTIGATE'
    outputs={}
    outputs['CONTROL']=(['Metric','Actual','Guide expected','Status'],[['Number of lines',len(rows),10000,status(len(rows),10000,0)],['Unique IDs',len(count),10000,status(len(count),10000,0)],['Ordered value PKR',total,121977606831.18,status(total,121977606831.18,.01)],['Received quantity',agg(rows,M('Received_Quantity')),None,'Computed'],['Accepted quantity',agg(rows,M('Accepted_Quantity')),516561,status(agg(rows,M('Accepted_Quantity')),516561,0)],['Cutoff',str(CUT),str(CUT),'Fixed'],['P2P raw columns',len(ph),130,status(len(ph),130,0)],['Supplier rows',len(sup),80,status(len(sup),80,0)],['Supplier columns',len(sh),9,status(len(sh),9,0)],['Joined columns',len(ph)+6,136,status(len(ph)+6,136,0)],['Overdue flag 0',flags[0],5174,status(flags[0],5174,0)],['Overdue flag null',flags[None],1842,status(flags[None],1842,0)]])
    outputs['VALIDATION_LOG']=(['Test','Fail count','Review count','Action'],[[n,f,r,'Investigate, do not remove rows' if f or r else 'None'] for n,f,r in checks])
    outputs['KPI_Expected']=(['KPI','Python actual','Guide benchmark','Status'],[[n,a,b,status(a,b,.00005 if n=='Top 5 share' else .0005 if n=='Compliant spend share' else .01)] for n,a,b in kpis])
    for name,ds,ms,fs,sort in SPECS:
        h,v=grouped(ds,ms,sort,name=='PIVOT_18')
        if name=='PIVOT_15':h+=['Share of spend'];v=[r+[r[1]/total if total else None] for r in v]
        outputs[name]=(h,v)
    for name,ds,ms in CHARTS:outputs['CHART_'+name]=grouped(ds,ms)
    # Compare each full or excerpted group to the guide's published values, allowing for rounding.
    gt=json.loads((BASE/'reference'/'guide_tables.json').read_text()); comp=[]
    # compare explicit mappings, not grand totals for truncated groups
    mapping={'14':(['Spend_Category'],[SP,N]),'15':(['Supplier_Name'],[SP,N]),'16':(['User_Department'],[SP,N]),'17':(['User_Department'],[PR,N]),'18':(['Supplier_Name'],[OT,DEL,N]),'19':(['Supplier_Name','Quality_Issue_Type'],[REJ,M('NCR_ID','count')]),'20':(['Three_Way_Match_Status'],[N,INV]),'21':(['Spend_Category'],[SAV,LEAK]),'22':(['Payment_Status'],[N,INV,PAID,M('Overdue_Unpaid_Flag')]),'23':(['PO_Month'],[SP]),'24':(['User_Department','Item_Description'],[OPEN,REJ]),'25A':(['Supplier_Name'],[SP,OT,REJ,N])}
    for k,(ds,ms) in mapping.items():
        h,v=grouped(ds,ms);dmap={tuple(x[:len(ds)]):x[len(ds):] for x in v}
        for ref in gt[k][1]:
            key=tuple(ref[:len(ds)]); actual=dmap.get(key,[None]*len(ms))
            for j,m in enumerate(ms):
                b=ref[len(ds)+j];a=actual[j];tol=.00051 if m==OT else .0051 if m[1]=='mean' else .01
                comp.append([k,' / '.join(key),m[2],a,b,status(a,b,tol)])
    riskmap={tuple(x[:2]):x[2] for x in grouped(['Supplier_Master.Segment','Supplier_Master.Risk_Rating'],[SP])[1]}
    for r in gt['25B'][1]:
        for j,level in enumerate(['Low','Medium','High'],1):
            a=riskmap.get((r[0],level));comp.append(['25B',r[0]+' / '+level,'Spend',a,r[j],status(a,r[j],.01)])
    outputs['GUIDE_COMPARISON']=(['Task','Group','Measure','Python actual','Guide benchmark','Status'],comp)
    for n,(h,v) in outputs.items():write(n,h,v)
    meta={'input_sha256':{x.name:hashlib.sha256(x.read_bytes()).hexdigest() for x in [P,S]},'checks':checks,'guide_comparison':dict(Counter(x[-1] for x in comp)),'overdue_flag_counts':{str(k):v for k,v in flags.items()},'note':'Guide overdue method counts any recorded Payment_Date as paid, including post-cutoff payments. Not a true as-of cash view.'}
    (OUT/'audit.json').write_text(json.dumps(meta,indent=2))
    try:
        import xlsxwriter
        with xlsxwriter.Workbook(str(BASE/'Answer_Key_From_Python.xlsx')) as wb:
            hdr=wb.add_format({'bold':True,'bg_color':'#17304D','font_color':'white','text_wrap':True});fmt=wb.add_format({'num_format':'#,##0.00'});pct=wb.add_format({'num_format':'0.00%'})
            for n,(h,v) in outputs.items():
                ws=wb.add_worksheet(n[:31]);ws.write_row(0,0,h,hdr);ws.freeze_panes(1,0);ws.set_column(0,0,34);ws.set_column(1,len(h)-1,23)
                for i,r in enumerate(v,1):
                    for j,x in enumerate(r):
                        if x is not None:ws.write(i,j,x,pct if isinstance(x,(int,float)) and ('OTIF' in h[j] or 'Share' in h[j]) else fmt if isinstance(x,float) else None)
                ws.autofilter(0,0,len(v),len(h)-1)
    except ImportError:print('Optional Excel export skipped; CSV evidence is in computed/. Install xlsxwriter and rerun.')
    print(json.dumps(meta,indent=2));print('CONTROL:',outputs['CONTROL'][1]);print('KPI:',kpis)
    return rows,outputs
if __name__=='__main__':compute()
