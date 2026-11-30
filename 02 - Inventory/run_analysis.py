"""Reproducible teaching model, seed 42. Run from any directory: python run_analysis.py.
BOM candidate 1.0 is NOT student-approved. No confidential data. All transactions synthetic.
"""
from pathlib import Path
import numpy as np, pandas as pd, math, copy, json
from collections import deque
from statistics import NormalDist
ROOT=Path(__file__).resolve().parent; B=ROOT/'00_BOM'; D=ROOT/'01_Data'; A=ROOT/'02_Analysis'
for p in [D,A]: p.mkdir(exist_ok=True)
LABEL='Illustrative model built from public information and synthetic data. Not company internal data.'
FG='FG-CPP-MFRG-125'; PL='PLANT-KOT'; N=1092; TRAIN=728; dates=pd.date_range('2023-10-09',periods=N); rng=np.random.default_rng(42)
mat=pd.read_csv(B/'material_master.csv').set_index('material_id'); bom=pd.read_csv(B/'bom_lines.csv'); ex=pd.read_csv(B/'requirements_1000_units.csv').set_index('component_id');
usage=ex.net_per_tube.to_dict(); water=usage.pop('RM-WATER-DM'); direct=list(usage); spares=['MRO-FILL-NOZ','MRO-SEAL-JAW','MRO-VMIX-SEAL','MRO-SERVO']; dc=['DC-KHI','DC-LHE','DC-ISB','DC-MUL','DC-PEW']; shares=np.array([.34,.27,.16,.13,.10]); ids=['PLANT-FG']+dc+direct+spares; K=len(ids); idx={x:i for i,x in enumerate(ids)}; mid=[idx[x] for x in direct]; sid=[idx[x] for x in spares]; weights=np.array([usage[x] for x in direct]); fgc=ex.cost_per_1000_tubes_PKR.sum()/1000+35
# Replacement demand, calibrated to historical chat statistics, not recovered M1 v3.
w=np.arange(156); weekdates=dates[::7]; promo=np.zeros(156,int); event=np.zeros(156,int); depth=np.zeros(156); shock=np.zeros(156); stockflag=np.zeros(156,int)
for x in ['2024-03-04','2025-02-24','2026-02-16','2024-04-01','2025-03-24','2026-03-09']: event[np.argmin(abs(weekdates-pd.Timestamp(x)))]=1
for x in ['2024-04-08','2025-03-31','2026-03-23']: event[np.argmin(abs(weekdates-pd.Timestamp(x)))]=-1
picks=rng.choice(np.flatnonzero(event==0),48,replace=False); promo[picks]=1; depth[picks]=rng.choice([.05,.075,.10,.125,.15],48)
for x,e in [('2024-06-10',-.18),('2025-01-20',-.24),('2025-08-25',-.13),('2026-05-04',.2)]: shock[np.argmin(abs(weekdates-pd.Timestamp(x)))]=e
raw=320000*(1+2.8*depth+.23*(event==1)-.12*(event==-1)+shock+rng.normal(0,.065,156)); weekly=np.rint(np.clip((raw-raw.mean())/raw.std(ddof=1)*54275+348983,234912,482487)).astype(int)
weekly += int(round(348983-weekly.mean())); weekly=np.clip(weekly,234912,482487)
# Optional real M1 frozen synthetic file provided by student: preserve totals as shipment proxy; no silent substitution.
source='Replacement synthetic weekly volume; M1 v3 file unavailable; not exact reconciliation.'
if (ROOT/'m1_frozen.csv').exists():
 m1=pd.read_csv(ROOT/'m1_frozen.csv'); assert list(pd.to_datetime(m1.Week_Start_Date))==list(weekdates); weekly=m1.Actual_Demand.to_numpy(dtype=int); promo=m1.Promo_Flag.to_numpy(int); depth=m1.Promo_Depth.to_numpy(float); depth=depth/100 if depth.max()>1 else depth; event=m1.Event_Flag.to_numpy(int); source='Student-supplied M1 weekly shipped units used as unconstrained demand proxy; shipment censoring remains.'
# day x region: exact weekly allocation; treat M1 scale as gross demand proxy, not realized sales.
external=np.zeros((N,5),int)
for j,total in enumerate(weekly):
 p=np.outer(np.array([1.08,1.06,1.03,1.04,1.10,.92,.77]),shares)*rng.lognormal(0,.10,(7,5)); external[j*7:j*7+7]=rng.multinomial(int(total),(p/p.sum()).ravel()).reshape(7,5)
maintenance=rng.poisson(np.array([8,3,2,1])/365,(N,4)); delay_noise=rng.normal(0,1,(N,K)); damage_noise=rng.random((N,K)); returns_noise=rng.random((N,5));
pd.DataFrame({'week_start':weekdates,'weekly_demand_proxy':weekly,'promo_flag':promo,'promo_depth':depth,'event_stage':event,'exception_shock':shock,'provenance':source}).to_csv(D/'weekly_demand_proxy.csv',index=False)
# policies; all cost parameters assumed, units not mixed. Storage cost included in annual holding H.
rows=[]
for i,key in enumerate(ids):
 if i<6:
  sku=FG; loc=PL if i==0 else key; cls='Finished goods'; uom='tube'; unit=fgc; mean=49855 if i==0 else 49855*shares[i-1]; lead=1 if i==0 else [2,4,5,3,6][i-1]; lsd=0 if i==0 else 1; moq=72; lot=72; cost=25000 if i==0 else 15000; cap=math.ceil(mean*(20 if i==0 else 25)/72)*72; life=1095; short=100 if i>0 else 0; crit='High'; hold=.20; storage=1
 else:
  m=mat.loc[key]; sku=key; loc=PL; cls='MRO' if key in spares else ('Imported ingredients' if key.startswith('RM-') else 'Packaging / consumables'); uom=m.uom; unit=float(m.unit_cost_PKR); mean=49855*usage[key] if key in usage else [8,3,2,1][spares.index(key)]/365; lead=float(m.lead_time_days); lsd=max(1,lead*.20); moq=float(m.MOQ); lot=float(m.lot_multiple); cost=50000 if m.import_flag=='Y' else 12000; cap=max(moq*4,mean*(lead+100),lot*10); life=int(m.shelf_life_days); short=0; crit=m.criticality; hold=.22; storage=.005*unit
 rop=mean*lead+(.15*mean*lead if i<6 else .12*mean*lead); q=max(moq, math.ceil((mean*(5 if i<6 else 20))/lot)*lot)
 if i in sid: rop=0; q=max(moq,1)
 rows.append(dict(key=key,sku=sku,location=loc,material_class=cls,uom=uom,unit_value=unit,assumed_daily_mean=mean,promised_lead=lead,assumed_lead_sd=lsd,MOQ=moq,lot=lot,order_cost=cost,annual_holding_rate=hold,storage_cost_per_unit_year=storage,shortage_cost_per_unit=short,capacity=cap,shelf_life_days=life,criticality=crit,current_rop=rop,current_Q=q,review_policy='daily continuous review',bom_version='1.0-candidate',provenance='ASSUMED'))
pol=pd.DataFrame(rows); pol.to_csv(D/'costs_and_policy.csv',index=False)
P=pol.to_dict('records'); unit=pol.unit_value.to_numpy(); H=unit*pol.annual_holding_rate.to_numpy()+pol.storage_cost_per_unit_year.to_numpy(); O=pol.order_cost.to_numpy(); caps=pol.capacity.to_numpy(); life=pol.shelf_life_days.to_numpy(); lot=pol.lot.to_numpy(); moq=pol.MOQ.to_numpy(); R=pol.current_rop.to_numpy(); Q=pol.current_Q.to_numpy(); leads=pol.promised_lead.to_numpy(); lsd=pol.assumed_lead_sd.to_numpy();
suppliers=[]
for i in mid+sid:
 m=mat.loc[ids[i]]; suppliers.append({'supplier_id':'SUP-'+m.supplier_category,'key':ids[i],'material':ids[i],'promised_lead_time_days':leads[i],'assumed_lead_sd':lsd[i],'reliability_assumption':'variable; measured from completed receipts','sourcing_category':m.supplier_category,'provenance':'SYNTHETIC supplier ID / ASSUMED lead parameters'})
pd.DataFrame(suppliers).to_csv(D/'suppliers_and_lead_times.csv',index=False)
pd.DataFrame([{'location':PL,'site_type':'assumed manufacturing site','region':'Kotri','bin':'FG/RM/PM/MRO segregated','storage_type':'segregated stores','capacity_basis':'item-specific; costs_and_policy.csv'}]+[{'location':x,'site_type':'assumed DC','region':x[3:],'bin':'FG','storage_type':'ambient','capacity_basis':'item-specific; costs_and_policy.csv'} for x in dc]).to_csv(D/'sites_and_locations.csv',index=False)
bom.assign(product_family='Oral care',bom_version='1.0-candidate').to_csv(D/'product_and_bom.csv',index=False)
# FIFO lot ledger. Age at receipt for internally transferred stock preserved.
def addlot(lots,i,day,q):
 if q>1e-8: lots[i].append([day,float(q)])
def take(lots,i,q):
 taken=[]; remaining=q
 while remaining>1e-7 and lots[i]:
  d,n=lots[i][0]; a=min(n,remaining); taken.append((d,a)); remaining-=a; lots[i][0][1]-=a
  if lots[i][0][1]<1e-7: lots[i].popleft()
 return taken

def init():
 stock=np.minimum(caps*.65,np.maximum(R+Q*.5,moq)); stock[0]=min(caps[0],100000); stock[:6]=np.floor(stock[:6]); stock[sid]=[2,1,1,1]; lots=[deque() for _ in ids]
 for i,x in enumerate(stock): addlot(lots,i,-15 if i not in sid else -200,x)
 return {'stock':stock,'lots':lots,'due':{},'pending':deque(),'orders':{},'counter':0,'on':np.zeros(K)}

def simulate(start,end,st,rop,q,scenario='Normal',record=False,service=None):
 st=copy.deepcopy(st); stock=st['stock']; lots=st['lots']; due=st['due']; pending=st['pending']; orders=st['orders']; on=st['on']; recs=[]; prod=[]; events=[]; receipts=[]; metrics=dict(demand=0.,fulfilled=0.,lost=0.,stock_value_days=0.,holding=0.,ordering=0.,shortage=0.,production_gap=0.,stockout_dc_days=0,expired_value=0.,orders=0); hold_mult=1.2 if scenario=='Holding cost +20%' else 1
 def neworder(i,t,qty,kind):
  st['counter']+=1; oid=f'O{st["counter"]:07d}'; orders[oid]={'order_id':oid,'PR_ID':'PR-'+oid,'PO_ID':'PO-'+oid if kind=='external' else 'TR-'+oid,'order_type':kind,'key':ids[i],'sku':P[i]['sku'],'location':P[i]['location'],'supplier':('SUP-'+mat.loc[ids[i]].supplier_category) if kind=='external' else PL,'order_date':str(dates[t].date()),'approval_date':str(dates[t].date()),'ordered_qty':qty,'expected_date':str((dates[t]+pd.Timedelta(days=int(leads[i]))).date()),'actual_receipt_date':None,'received_qty':0.,'partial_delivery':0,'bom_version':'1.0-candidate'}; on[i]+=qty; return oid
 def sched(day,i,oid,pack): due.setdefault(day,[]).append((i,oid,pack))
 for t in range(start,end):
  opening=stock.copy(); inc=np.zeros(K); iss=np.zeros(K); adj=np.zeros(K); gross=np.zeros(K); fulfilled=np.zeros(K); lost=np.zeros(K); returns=np.zeros(K); exp=np.zeros(K); damage=np.zeros(K); order_today=np.zeros(K); bomcons=np.zeros(K)
  for i,oid,pack in due.pop(t,[]):
   qty=sum(a for _,a in pack); stock[i]+=qty; inc[i]+=qty; on[i]-=qty
   for d,a in pack: addlot(lots,i,d,a)
   o=orders[oid]; o['received_qty']+=qty; o['actual_receipt_date']=str(dates[t].date()); receipts.append((oid,str(dates[t].date()),ids[i],qty));
  # expiry and damage, oldest material first. Lot ages for transfers are preserved.
  for i in range(K):
   # FIFO receipt order; expiry evaluated lot by lot (transfer arrivals may be out of birth order).
   if any(t-d>=life[i] for d,a in lots[i]):
    exp[i]=sum(a for d,a in lots[i] if t-d>=life[i]); lots[i]=deque([v for v in lots[i] if t-v[0]<life[i]]); stock[i]-=exp[i]; adj[i]-=exp[i]
   if damage_noise[t,i]<.002 and stock[i]>1 and i not in sid:
    damage[i]=min(stock[i],max(1,stock[i]*.002)); take(lots,i,damage[i]); stock[i]-=damage[i]; adj[i]-=damage[i]
  # external consumer demand only at DCs; all internal demand separate.
  for j,i in enumerate(range(1,6)):
   g=float(external[t,j]);
   if scenario=='Demand volatility +25%': g=max(0,round(P[i]['assumed_daily_mean']+1.25*(g-P[i]['assumed_daily_mean'])))
   gross[i]=g; fulfilled[i]=min(g,math.floor(max(0,stock[i])+1e-7)); lost[i]=g-fulfilled[i]; iss[i]=fulfilled[i]; take(lots,i,iss[i]); stock[i]-=iss[i]
   returns[i]=math.floor(fulfilled[i]*.002) if returns_noise[t,j]<.25 else 0; stock[i]+=returns[i]; adj[i]+=returns[i]; addlot(lots,i,t,returns[i])
   pos=stock[i]+on[i]
   if pos<=rop[i]:
    qty=min(max(moq[i],q[i]),math.floor(max(0,caps[i]-pos)/lot[i])*lot[i]);
    if qty>=moq[i] and qty>0:
     oid=neworder(i,t,qty,'transfer'); pending.append([i,oid,qty,t]); gross[0]+=qty; order_today[i]+=qty
  # maintenance spare usage; shortage reduces line capacity (not ingredient consumption).
  missing_spare=False
  for j,i in enumerate(sid):
   gross[i]=maintenance[t,j]; fulfilled[i]=min(gross[i],math.floor(max(0,stock[i])+1e-7)); iss[i]=fulfilled[i]; take(lots,i,iss[i]); stock[i]-=iss[i]; missing_spare |= fulfilled[i]<gross[i]
  backlog=sum(o[2] for o in pending); plant_pos=stock[0]-backlog; capday=90000 if dates[t].weekday()!=6 else 0
  if missing_spare: capday=int(capday*.5)
  if scenario=='Supplier disruption' and start+70<=t<start+84: capday=int(capday*.75)
  plan=min(capday,max(0,math.ceil(rop[0]+q[0]-plant_pos))) if plant_pos<=rop[0] else 0
  plan=min(plan,max(0,int(caps[0]-stock[0]+backlog))); actual=min(plan,math.floor(min(stock[mid]/weights)+1e-7)) if plan else 0
  actual=max(0,actual); req=plan*weights; use=actual*weights
  material_short=np.zeros(K); material_short[mid]=np.maximum(req-stock[mid],0); gross[mid]=req; fulfilled[mid]=use; iss[mid]=use; bomcons[mid]=use
  for i,u in zip(mid,use): take(lots,i,u); stock[i]-=u
  inc[0]+=actual; stock[0]+=actual; addlot(lots,0,t,actual)
  # FIFO dispatch of transfer orders; partial shipments kept open and tracked.
  while pending and stock[0]>=1:
   i,oid,qty,ot=pending[0]; a=min(qty,math.floor(stock[0]+1e-7));
   if a<=0: break
   pack=take(lots,0,a); stock[0]-=a; iss[0]+=a; fulfilled[0]+=a
   lt=max(1,int(round(leads[i]+lsd[i]*delay_noise[t,i])))
   if scenario=='Lead time +30%': lt=math.ceil(lt*1.3)
   sched(t+lt,i,oid,pack); pending[0][2]-=a
   if pending[0][2]<=1e-7: pending.popleft()
   else: orders[oid]['partial_delivery']=1; break
  # external orders; partial supply on a deterministic subset, delay shocks on imported inputs.
  for i in mid+sid:
   pos=stock[i]+on[i]
   if pos<=rop[i]:
    qty=min(max(moq[i],q[i]),math.floor(max(0,caps[i]-pos)/lot[i])*lot[i]);
    if qty>=moq[i] and qty>0:
     oid=neworder(i,t,qty,'external'); order_today[i]+=qty; lt=max(1,int(round(leads[i]+lsd[i]*delay_noise[t,i])))
     if scenario=='Lead time +30%': lt=math.ceil(lt*1.3)
     if scenario=='Supplier disruption' and start+45<=t<start+105 and mat.loc[ids[i]].import_flag=='Y': lt+=30
     if delay_noise[t,i]>.8 and qty>=2*lot[i]:
      a=math.floor(.75*qty/lot[i])*lot[i]; sched(t+lt,i,oid,[(t+lt,a)]); sched(t+lt+5,i,oid,[(t+lt+5,qty-a)]); orders[oid]['partial_delivery']=1
     else: sched(t+lt,i,oid,[(t+lt,qty)])
  # plant gross is new transfer requests; fulfilled field is dispatch including prior requests, not a fill-rate denominator.
  back=sum(o[2] for o in pending); backorders=np.zeros(K); backorders[0]=back
  stock[np.abs(stock)<1e-7]=0; on[np.abs(on)<1e-7]=0
  assert min(stock)>-1e-5 and min(on)>-1e-5 and np.allclose(stock,opening+inc-iss+adj,atol=1e-6)
  aged=np.array([sum(a for d,a in lots[i] if t-d>=min(180,math.ceil(life[i]*.75))) for i in range(K)])
  position=stock+on-backorders; value=stock*unit; metrics['demand']+=gross[1:6].sum(); metrics['fulfilled']+=fulfilled[1:6].sum(); metrics['lost']+=lost.sum(); metrics['stock_value_days']+=value.sum(); metrics['holding']+=(value*0).sum()+np.dot(stock,H)*hold_mult/365; metrics['ordering']+=np.dot((order_today>0).astype(float),O)+(O[0] if actual>0 else 0); metrics['shortage']+=np.dot(lost,pol.shortage_cost_per_unit); metrics['production_gap']+=plan-actual; metrics['stockout_dc_days']+=int((lost[1:6]>0).sum()); metrics['expired_value']+=np.dot(exp,unit); metrics['orders']+=(order_today>0).sum()
  if record:
   for i,key in enumerate(ids):
    flag=int(lost[i]>0 or material_short[i]>1e-6 or (i in sid and gross[i]>fulfilled[i]+1e-6)); reason='customer stockout' if lost[i]>0 else 'material availability constraint' if material_short[i]>1e-6 else 'MRO unmet requirement' if flag else ''; recs.append((str(dates[t].date()),key,P[i]['sku'],P[i]['location'],P[i]['uom'],P[i]['material_class'],gross[i],fulfilled[i],lost[i],returns[i],int(promo[t//7]) if 1<=i<=5 else 0,int(event[t//7]) if 1<=i<=5 else 0,flag,opening[i],inc[i],iss[i],adj[i],stock[i],position[i],0.,on[i],backorders[i],aged[i],exp[i],damage[i],order_today[i],value[i],bomcons[i],int(position[i]<=rop[i]),'1.0-candidate'))
    if reason: events.append((str(dates[t].date()),key,reason,max(lost[i],material_short[i],gross[i]-fulfilled[i] if i in sid else 0),P[i]['uom']))
    if exp[i]>0: events.append((str(dates[t].date()),key,'expiry',exp[i],P[i]['uom']))
    if damage[i]>0: events.append((str(dates[t].date()),key,'damage',damage[i],P[i]['uom']))
   prod.append((str(dates[t].date()),plan,actual,capday,plan-actual,actual*water,actual*.1265/.98,back,int(missing_spare),'1.0-candidate'))
 m=metrics; m['fill_rate']=m['fulfilled']/m['demand']; m['average_inventory_value']=m.pop('stock_value_days')/(end-start); m['relevant_cost']=m['holding']+m['ordering']+m['shortage']+m['expired_value']; return st,m,recs,prod,events,receipts
cols=['date','key','sku','location','uom','material_class','gross_demand','fulfilled_demand','lost_sales','returns','promotion','seasonality','stockout_flag','opening_stock','receipts','issues','adjustments','closing_stock','inventory_position','allocated_stock','on_order','backorders','aged_stock','expired_qty','damage_qty','order_qty','inventory_value','bom_consumption','reorder_alert','bom_version']
st0=init(); train,_,r1,p1,e1,rr1=simulate(0,TRAIN,st0,R,Q,record=True); final,baseline,r2,p2,e2,rr2=simulate(TRAIN,N,train,R,Q,record=True); fact=pd.DataFrame(r1+r2,columns=cols); production=pd.DataFrame(p1+p2,columns=['date','planned_tubes','actual_tubes','capacity_tubes','production_gap','water_kg','paste_kg','transfer_backlog','spare_shortage_flag','bom_version']);
orders=pd.DataFrame(final['orders'].values()); orders['status']=np.where(orders.received_qty>=orders.ordered_qty-1e-5,'Closed','Open'); orders['actual_lead_time_days']=(pd.to_datetime(orders.actual_receipt_date)-pd.to_datetime(orders.order_date)).dt.days; orders.loc[orders.status!='Closed','actual_lead_time_days']=np.nan; orders['partial_delivery']=np.maximum(orders.partial_delivery,((orders.received_qty>0)&(orders.status=='Open')).astype(int));
fact.to_csv(D/'dashboard_fact.csv',index=False); fact[cols[:13]+['bom_version']].to_csv(D/'demand_daily.csv',index=False); fact[['date','key','sku','location','uom']+cols[13:26]+['bom_version']].to_csv(D/'inventory_daily.csv',index=False); orders.to_csv(D/'replenishment_orders.csv',index=False); pd.DataFrame(rr1+rr2,columns=['order_id','receipt_date','key','receipt_qty']).to_csv(D/'order_receipts.csv',index=False); production.to_csv(D/'production_daily.csv',index=False); pd.DataFrame(e1+e2,columns=['date','key','exception_type','quantity','uom']).to_csv(D/'exceptions.csv',index=False)
# Calibration uses training only, including only orders closed by cutoff; no test actuals.
tr=fact[fact.date<str(dates[TRAIN].date())]; closed=orders[(orders.status=='Closed')&(orders.actual_receipt_date<str(dates[TRAIN].date()))]; history=[]
for i,key in enumerate(ids):
 s=tr[tr.key==key]; l=closed[closed.key==key].actual_lead_time_days; mean=s.gross_demand.mean(); sd=s.gross_demand.std(ddof=1); L=l.mean() if len(l)>=2 else leads[i]; sl=l.std(ddof=1) if len(l)>=2 else lsd[i]; target=.98 if P[i]['criticality']=='High' else .95 if P[i]['criticality']=='Medium' else .90; z=NormalDist().inv_cdf(target); dlt=mean*L; sig=math.sqrt(L*sd*sd+mean*mean*sl*sl); ss=z*sig; rop=dlt+ss; eoq=math.sqrt(2*mean*365*O[i]/H[i]) if mean>0 else 0; opt=max(moq[i],math.ceil(eoq/lot[i])*lot[i]); opt=min(opt,max(moq[i],math.floor(max(0,caps[i]-rop)/lot[i])*lot[i])); method='normal variable lead / EOQ';
 if i==0: rop=max(mean*2,75000); opt=90000; method='capacity-aware production trigger; normal formula diagnostic only'
 if i in sid: rop=2 if P[i]['criticality']=='High' and key!='MRO-SERVO' else 1; opt=max(moq[i],1); method='critical-spare min/max; intermittent demand'
 if i not in sid and i!=0: rop=min(rop,max(0,caps[i]-moq[i])); opt=min(opt,max(moq[i],math.floor(max(0,caps[i]-rop)/lot[i])*lot[i]))
 h=fact[fact.key==key]; avg=h.closing_stock.mean(); annual_issues=h.issues.sum()*365/N; cv=sd/mean if mean else np.nan; history.append(dict(key=key,sku=P[i]['sku'],location=P[i]['location'],class_=P[i]['material_class'],uom=P[i]['uom'],mean_daily=mean,sd_daily=sd,lead_mean=L,lead_sd=sl,lead_n=len(l),service_target=target,Z=z,DLT=dlt,SD_DLT=sig,safety_stock=ss,formula_ROP=dlt+ss,annual_demand=mean*365,order_cost=O[i],holding_unit_year=H[i],EOQ=eoq,MOQ=moq[i],lot=lot[i],capacity=caps[i],current_ROP=R[i],recommended_ROP=rop,recommended_Q=opt,method=method,CV=cv,XYZ='X' if cv<.5 else 'Y' if cv<1 else 'Z',annual_usage_value=annual_issues*unit[i],average_inventory_value=avg*unit[i],turns=annual_issues/avg if avg else np.nan,days_supply=avg/mean if mean else np.nan,fill_rate=h.fulfilled_demand.sum()/h.gross_demand.sum() if i in range(1,6) and h.gross_demand.sum() else np.nan,stockout_days=int(h.stockout_flag.sum()),aged_value=h.aged_stock.iloc[-1]*unit[i],closing_qty=h.closing_stock.iloc[-1],last_position=h.inventory_position.iloc[-1],unit_value=unit[i],reliability=(l<=leads[i]).mean() if len(l) else np.nan))
ana=pd.DataFrame(history); # ABC separate material items from network FG to avoid double-counting throughput; value ranking per scope.
ana['ABC']='';
for scope in [ana.index[:6],ana.index[6:]]:
 s=ana.loc[scope,'annual_usage_value'].sort_values(ascending=False); prev=(s.cumsum()-s)/s.sum(); ana.loc[s.index,'ABC']=np.where(prev<.8,'A',np.where(prev<.95,'B','C'))
ana.to_csv(A/'inventory_analytics.csv',index=False);
supplier_df=pd.DataFrame(suppliers).merge(ana[['key','lead_mean','lead_sd','lead_n','reliability']],on='key',how='left'); supplier_df.to_csv(D/'suppliers_and_lead_times.csv',index=False); R2=ana.recommended_ROP.to_numpy(); Q2=ana.recommended_Q.to_numpy()
scens=['Normal','Lead time +30%','Demand volatility +25%','Service target 90%','Service target 95%','Service target 98%','Holding cost +20%','Supplier disruption']; results=[]
for sc in scens:
 for mode in ['Baseline','Improved']:
  r=R.copy() if mode=='Baseline' else R2.copy(); q=Q.copy() if mode=='Baseline' else Q2.copy();
  if mode=='Improved' and sc.startswith('Service target'):
   z=NormalDist().inv_cdf(int(sc.split()[-1][:-1])/100); mask=[i for i in range(K) if i!=0 and i not in sid]; r[mask]=np.minimum(ana.DLT.to_numpy()[mask]+z*ana.SD_DLT.to_numpy()[mask],caps[mask]-moq[mask]); q[mask]=np.minimum(q[mask],np.maximum(moq[mask],np.floor((caps[mask]-r[mask])/lot[mask])*lot[mask]))
  if mode=='Improved' and sc=='Holding cost +20%':
   mask=[i for i in range(K) if i!=0 and i not in sid]; q[mask]=np.minimum(np.maximum(moq[mask],np.ceil(ana.EOQ.to_numpy()[mask]/math.sqrt(1.2)/lot[mask])*lot[mask]),np.maximum(moq[mask],np.floor((caps[mask]-r[mask])/lot[mask])*lot[mask]))
  _,m,*_=simulate(TRAIN,N,train,r,q,sc); results.append({'scenario':sc,'policy':mode,**m})
res=pd.DataFrame(results); res.to_csv(A/'scenario_results.csv',index=False)
# Validations (independent of policy calculations).
checks=[]
def check(name,ok,detail): checks.append(dict(check=name,result='PASS' if ok else 'FAIL',detail=str(detail)))
check('unique daily grain',not fact.duplicated(['date','key']).any(),len(fact)); check('28 x 1092 rows',len(fact)==28*1092,len(fact)); check('stock flow',np.allclose(fact.closing_stock,fact.opening_stock+fact.receipts-fact.issues+fact.adjustments,atol=1e-6),'all rows'); check('nonnegative stock and pipeline',fact[['closing_stock','on_order','backorders']].min().min()>=-1e-6,'all rows'); check('inventory position',np.allclose(fact.inventory_position,fact.closing_stock+fact.on_order-fact.backorders),'all rows'); cust=fact[fact.key.isin(dc)]; check('customer demand balance',np.allclose(cust.gross_demand,cust.fulfilled_demand+cust.lost_sales),'DCs only'); check('weekly allocation',np.array_equal(external.reshape(156,7,5).sum(axis=(1,2)),weekly),'156 weeks; replacement proxy'); check('BOM usage',all(np.allclose(fact[fact.key==k].bom_consumption,production.actual_tubes*usage[k]) for k in direct),'18 purchased materials'); check('capacity',bool((production.actual_tubes<=production.capacity_tubes).all()),'every day'); check('order receipt reconciliation',bool((orders.received_qty<=orders.ordered_qty+1e-5).all()),f'{len(orders)} orders'); receipt_df=pd.DataFrame(rr1+rr2,columns=['order_id','receipt_date','key','receipt_qty']); check('receipt FK',set(receipt_df.order_id)<=set(orders.order_id),'order receipts'); check('order date sequence',bool((orders.actual_receipt_date.dropna()>=orders.loc[orders.actual_receipt_date.notna(),'order_date']).all()),'actual receipts >= order dates'); check('order key FK',set(orders.key)<=set(ids),'all orders'); check('receipt sum equals orders received',np.allclose(orders.set_index('order_id').received_qty,receipt_df.groupby('order_id').receipt_qty.sum().reindex(orders.order_id,fill_value=0)),'by order'); check('opening continuity',all(np.allclose(g.opening_stock.iloc[1:],g.closing_stock.iloc[:-1],atol=1e-6) for k,g in fact.groupby('key')),'all consecutive dates'); check('scenario normal baseline reproducible',abs(res.iloc[0].relevant_cost-baseline['relevant_cost'])<.01,'same state and demand'); check('no null fact keys',not fact[['date','key','sku','location']].isna().any().any(),'all rows'); check('train cutoff',tr.date.max()<str(dates[TRAIN].date()),str(dates[TRAIN].date())); check('transfer physical conservation',abs(fact[fact.key=='PLANT-FG'].issues.sum()-cust.receipts.sum()-sum(sum(a for _,a in pack) for due_day,items in final['due'].items() for i,oid,pack in items if 1<=i<=5))<1e-4,'shipments=receipts+in transit'); check('closing storage capacity',bool((fact.merge(pol[['key','capacity']],on='key').eval('closing_stock<=capacity+0.0001')).all()),'all closing stock'); check('nonnegative relevant costs',res.relevant_cost.min()>=0,'all scenarios');
pd.DataFrame(checks).to_csv(A/'validation_report.csv',index=False); assert all(c['result']=='PASS' for c in checks),checks
monthly=production.assign(month=production.date.str[:7]).groupby('month').actual_tubes.sum(); mrp=pd.DataFrame({'component_id':list(usage)+['RM-WATER-DM'],'usage_per_tube':list(usage.values())+[water]});
for m,q in monthly.items(): mrp[m]=mrp.usage_per_tube*q
mrp.to_csv(B/'monthly_requirements.csv',index=False)
print('Observations',len(fact),'orders',len(orders),'validations',len(checks)); print(res[['scenario','policy','fill_rate','average_inventory_value','relevant_cost','production_gap']].to_string(index=False)); print('Weekly proxy',weekly.mean(),weekly.std(ddof=1));
