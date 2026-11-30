"""Independent arithmetic and source-to-output audit, stdlib only. Not a student's personal sign-off."""
import csv, math, statistics as st, pathlib, collections, zipfile, xml.etree.ElementTree as ET
R=pathlib.Path(__file__).resolve().parent
D=R/'01_Data'; B=R/'00_BOM'; A=R/'02_Analysis'
def read(p):
 with p.open(newline='',encoding='utf-8') as f:return list(csv.DictReader(f))
results=[]
def check(name,actual,expected,detail='',tol=1e-7):
 ok=math.isclose(float(actual),float(expected),rel_tol=tol,abs_tol=tol) if isinstance(expected,(int,float)) else actual==expected
 results.append([name,actual,expected,'PASS' if ok else 'FAIL',detail])
pol={r['key']:r for r in read(D/'costs_and_policy.csv')}; ana=read(A/'inventory_analytics.csv'); fact=read(D/'dashboard_fact.csv'); demand=read(D/'demand_daily.csv'); inv=read(D/'inventory_daily.csv'); orders=read(D/'replenishment_orders.csv'); receipts=read(D/'order_receipts.csv'); ex=read(B/'requirements_1000_units.csv'); lines=read(B/'bom_lines.csv'); prod=read(D/'production_daily.csv'); sc=read(A/'scenario_results.csv'); train=collections.defaultdict(list); leads=collections.defaultdict(list)
for r in demand:
 if r['date']<'2025-10-06':train[r['key']].append(float(r['gross_demand']))
for r in orders:
 if r['status']=='Closed' and r['actual_receipt_date']<'2025-10-06':leads[r['key']].append(float(r['actual_lead_time_days']))
for r in ana:
 k=r['key']; p=pol[k]; f=lambda a:float(r[a]); d=st.mean(train[k]); sd=st.stdev(train[k]); l=leads[k]; L=st.mean(l) if len(l)>=2 else float(p['promised_lead']); sl=st.stdev(l) if len(l)>=2 else float(p['assumed_lead_sd']); z=st.NormalDist().inv_cdf(f('service_target')); ss=z*math.sqrt(L*sd**2+d**2*sl**2); H=float(p['unit_value'])*float(p['annual_holding_rate'])+float(p['storage_cost_per_unit_year']); q=math.sqrt(2*d*365*float(p['order_cost'])/H)
 for col,v in [('mean_daily',d),('sd_daily',sd),('lead_mean',L),('lead_sd',sl),('Z',z),('safety_stock',ss),('formula_ROP',d*L+ss),('EOQ',q),('holding_unit_year',H)]:check(k+' '+col,v,f(col),'Recomputed from raw training data and independent stdlib formulas')
active=[r for r in lines if r['is_alternate']=='0']; paste=next(r for r in active if r['component_id']=='SFG-PASTE-MFRG'); paste_req=float(paste['quantity_per_parent'])/(float(paste['scrap_yield_percent'])/100); check('BOM paste kg/1000',paste_req*1000,129.08163265306123,'126.5 g target / 98% yield'); costs=[]
for r in active:
 if r==paste:continue
 qty=float(r['quantity_per_parent'])*float(r['conversion_factor'])/(float(r['scrap_yield_percent'])/100)*(paste_req if r['level']=='2' else 1); cost=qty*float(r['unit_cost_PKR']); costs.append(cost); expected=next(e for e in ex if e['component_id']==r['component_id']);check('BOM '+r['component_id'],qty,float(expected['net_per_tube']),'Direct explosion from BOM, excluding alternates')
check('BOM total PKR per tube',sum(costs),sum(float(e['cost_per_1000_tubes_PKR']) for e in ex)/1000,'Independent component cost roll-up')
# Independent joins and checks, reproducing prepared Power Query join semantics.
k=lambda r:(r['date'],r['key']); di={k(r):r for r in demand}; ii={k(r):r for r in inv}; check('Demand unique keys',len(di),len(demand)); check('Inventory unique keys',len(ii),len(inv)); check('Daily join row count',len(di.keys()&ii.keys()),len(fact)); check('Daily key sets identical',di.keys()==ii.keys(),True); check('Policy FK violations',sum(r['key'] not in pol for r in fact),0)
check('Inventory balance max residual',max(abs(float(r['opening_stock'])+float(r['receipts'])-float(r['issues'])+float(r['adjustments'])-float(r['closing_stock'])) for r in inv),0,tol=1e-5)
receipts_sum=collections.defaultdict(float)
for r in receipts:receipts_sum[r['order_id']]+=float(r['receipt_qty'])
check('Receipt total max discrepancy',max(abs(receipts_sum[r['order_id']]-float(r['received_qty'])) for r in orders),0,tol=1e-5)
customer=[r for r in demand if r['location'].startswith('DC-') and r['date']>='2025-10-06']; check('Baseline test demand',sum(float(r['gross_demand']) for r in customer),float(sc[0]['demand'])); check('Baseline test fill',sum(float(r['fulfilled_demand']) for r in customer)/sum(float(r['gross_demand']) for r in customer),float(sc[0]['fill_rate']));
for r in sc:
 check(r['scenario']+' '+r['policy']+' cost',sum(float(r[x]) for x in ['holding','ordering','shortage','expired_value']),float(r['relevant_cost'])); check(r['scenario']+' '+r['policy']+' fill',float(r['fulfilled'])/float(r['demand']),float(r['fill_rate']))
# Inspect cached worksheet formula results (no Excel desktop execution).
ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
with zipfile.ZipFile(R/'MaxFresh_Inventory_Analytics.xlsx') as z:
 sheet=ET.fromstring(z.read('xl/worksheets/sheet2.xml')); cells={c.attrib['r']:c for c in sheet.findall('.//m:c',ns)}
 for i,r in enumerate(ana,2):
  for col,metric in [('W','formula_ROP'),('X','EOQ')]:
   c=cells[col+str(i)]; v=c.find('m:v',ns); check('Workbook '+col+str(i),float(v.text) if v is not None and v.text else math.nan,float(r[metric]),'Cached Excel formula value')
with (A/'independent_audit.csv').open('w',newline='',encoding='utf-8') as f:
 w=csv.writer(f); w.writerow(['check','recomputed','reference','result','detail']);w.writerows(results)
fail=[r for r in results if r[3]=='FAIL']; print(f'{len(results)-len(fail)}/{len(results)} checks pass'); print(*fail[:10],sep='\n'); assert not fail
