from pathlib import Path
import pandas as pd, numpy as np, math
from artifact_tool import Workbook, SpreadsheetFile
from string import ascii_uppercase
R=Path(__file__).resolve().parent; A=R/'02_Analysis'; D=R/'01_Data'; B=R/'00_BOM'; label='Illustrative model built from public information and synthetic data. Not company internal data.'
a=pd.read_csv(A/'inventory_analytics.csv'); s=pd.read_csv(A/'scenario_results.csv'); f=pd.read_csv(D/'dashboard_fact.csv'); p=pd.read_csv(D/'production_daily.csv'); w=Workbook.create()
def scalar(x):
 if pd.isna(x):return None
 if isinstance(x,np.generic): return x.item()
 return x
def sheet(name,df,width=18):
 sh=w.worksheets.add(name); n=len(df.columns); sh.get_range_by_indexes(0,0,1,n).format={'fill':'#16334F','font':{'bold':True,'color':'#FFFFFF'},'row_height':30,'wrap_text':True}; sh.get_range_by_indexes(0,0,1,n).values=[list(df.columns)];
 if len(df): sh.get_range_by_indexes(1,0,len(df),n).values=[[scalar(x) for x in row] for row in df.itertuples(index=False,name=None)]
 sh.get_range_by_indexes(0,0,max(2,len(df)+1),n).format.column_width=width; sh.freeze_panes.freeze_rows(1)
 return sh
intro=sheet('Read me',pd.DataFrame({'Topic':['Model','Label','Status','Inputs','Train / test','Calculation','Filter','Dashboard','Cost','Reproduction','Approval'],'Detail':['COLG | MaxFresh Red Gel 125 g',label,'Candidate BOM only; original M1 v3 missing; replacement proxy.','CSV files under 01_Data and 00_BOM.','2023-10-09 to 2025-10-05 / 2025-10-06 to 2026-10-04.','Formula columns on Policy Calc and BOM Cost independently recompute core maths.','Use Excel tables, or follow Power Query guide. Native Power Query and Pivot slicers not executed here.','Interactive HTML dashboards have role, site and period filters.','Costs in PKR; units at item level; customer fill only DC demand.','python prepare_bom.py; python run_analysis.py; python build_workbook.py; python build_dashboards.py','Student review, source check, independent calculations and repository URL still needed.']})); intro.get_range('B:B').format.column_width=100; intro.get_range('B2:B12').format.wrap_text=True; intro.get_range('A2:B12').format.row_height=35
cols=['key','uom','mean_daily','sd_daily','lead_mean','lead_sd','service_target','Z','annual_demand','order_cost','holding_unit_year','MOQ','lot','capacity','current_ROP','recommended_ROP','recommended_Q','formula_ROP','EOQ']; sh=sheet('Policy Calc',a[cols]); sh.get_range('T1:AB1').values=[['Excel DLT','Excel SD DLT','Excel SS','Excel ROP','Excel EOQ','ROP delta','EOQ delta','Rounded MOQ EOQ','Method']]; sh.get_range('T1:AB1').format={'fill':'#147D78','font':{'bold':True,'color':'#FFFFFF'},'row_height':30,'wrap_text':True}; sh.get_range('T:AA').format.column_width=18; sh.get_range('AB:AB').format.column_width=55
for i in range(2,len(a)+2):
 sh.get_range(f'T{i}:AA{i}').formulas=[[f'=C{i}*E{i}',f'=SQRT(E{i}*D{i}^2+C{i}^2*F{i}^2)',f'=H{i}*U{i}',f'=T{i}+V{i}',f'=SQRT(2*I{i}*J{i}/K{i})',f'=W{i}-R{i}',f'=X{i}-S{i}',f'=MAX(L{i},ROUNDUP(X{i}/M{i},0)*M{i})']]
 sh.get_range(f'AB{i}').values=[[a.method.iloc[i-2]]]
sh.get_range('C2:AA29').set_number_format('#,##0.00'); sh.get_range('G2:G29').set_number_format('0%'); sh.get_range('Y2:Z29').set_number_format('0.000000'); sh.tables.add('A1:AB29',True,'PolicyCalc')
ex=pd.read_csv(B/'requirements_1000_units.csv'); bs=sheet('BOM Cost',ex[['component_id','uom','gross_per_tube','net_per_tube','unit_cost_PKR','cost_per_1000_tubes_PKR']]); bs.get_range('G1:H1').values=[['Excel cost per 1000','Difference']]; bs.get_range('G1:H1').format={'fill':'#147D78','font':{'bold':True,'color':'#FFFFFF'},'wrap_text':True}; bs.get_range('G:H').format.column_width=22
for i in range(2,len(ex)+2): bs.get_range(f'G{i}:H{i}').formulas=[[f'=D{i}*1000*E{i}',f'=G{i}-F{i}']]
end=len(ex)+1; bs.get_range(f'A{end+2}').values=[['Total per tube']]; bs.get_range(f'G{end+2}').formulas=[[f'=SUM(G2:G{end})/1000']]; bs.get_range(f'C2:H{end+2}').set_number_format('#,##0.0000')
# Decision and historical KPIs, per site and month; avoid summing quantities across UOM.
sc=sheet('Scenarios',s[['scenario','policy','fill_rate','average_inventory_value','holding','ordering','shortage','expired_value','relevant_cost','lost','production_gap','stockout_dc_days']]); sc.get_range('C2:C17').set_number_format('0.0%'); sc.get_range('D2:K17').set_number_format('#,##0'); sc.get_range('A:A').format.column_width=29; sc.tables.add('A1:L17',True,'Scenarios')
inv=sheet('Item KPI',a[['key','location','class_','uom','ABC','XYZ','CV','closing_qty','last_position','recommended_ROP','recommended_Q','average_inventory_value','aged_value','turns','days_supply','fill_rate','stockout_days','reliability']]); inv.get_range('C:C').format.column_width=28; inv.get_range('G2:R29').set_number_format('#,##0.00'); inv.get_range('P2:P29').set_number_format('0.0%'); inv.get_range('R2:R29').set_number_format('0.0%'); inv.tables.add('A1:R29',True,'ItemKPI')
# monthly historical trend: average daily on hand value, true DC denominator only
f['month']=f.date.str[:7]; daily=f.groupby('date').inventory_value.sum(); d=f[f.location.str.startswith('DC')].groupby('month')[['gross_demand','fulfilled_demand','lost_sales']].sum(); d['Fill rate']=d.fulfilled_demand/d.gross_demand; d['Avg daily inventory PKR']=daily.groupby(daily.index.str[:7]).mean(); d=d.reset_index(); t=sheet('Historical Trend',d); t.get_range('E2:E38').set_number_format('0.0%'); t.get_range('B2:D38').set_number_format('#,##0'); t.get_range('F2:F38').set_number_format('#,##0'); t.get_range('F:F').format.column_width=27
# executive summary chart use compact helper data, separate chart from table
base=s.iloc[0]; imp=s.iloc[1]; execdf=pd.DataFrame({'Metric':['External fill rate','Average on-hand PKR','Relevant cost PKR','Lost tubes','Production gap tubes'],'Baseline':[base.fill_rate,base.average_inventory_value,base.relevant_cost,base.lost,base.production_gap],'Improved':[imp.fill_rate,imp.average_inventory_value,imp.relevant_cost,imp.lost,imp.production_gap]}); dash=sheet('Executive summary',execdf); dash.get_range('A:A').format.column_width=30; dash.get_range('B2:C2').set_number_format('0.0%'); dash.get_range('B3:C6').set_number_format('#,##0'); dash.get_range('A8:C8').values=[['Scenario','Baseline fill','Improved fill']]; dash.get_range('A8:C8').format={'fill':'#16334F','font':{'bold':True,'color':'#FFFFFF'}}; pivot=s.pivot(index='scenario',columns='policy',values='fill_rate').reset_index(); dash.get_range('A9:C16').values=pivot.values.tolist(); dash.get_range('B9:C16').set_number_format('0.0%'); chart=dash.charts.add('bar',dash.get_range('A8:C16')); chart.title_text='Test fill rate by scenario'; chart.set_position('E2','N20'); chart.has_legend=True; chart.y_axis.number_format_code='0%'; dash.get_range('A18:D19').merge(); dash.get_range('A18').values=[[label]]; dash.get_range('A18:D19').format.wrap_text=True; dash.get_range('A18:D19').format.row_height=24
sheet('Validation',pd.read_csv(A/'validation_report.csv'),32); 
for name,fn in [('BOM Header','bom_header'),('BOM Lines','bom_lines'),('Material Master','material_master'),('Equipment Master','equipment_master'),('MRO Links','equipment_material_links'),('Routing','routing_process'),('Evidence','evidence_register'),('Monthly MRP','monthly_requirements')]:
 shx=sheet(name,pd.read_csv(B/(fn+'.csv')),20)
 if name in ['Evidence','BOM Lines']: shx.get_range_by_indexes(1,0,len(pd.read_csv(B/(fn+'.csv'))),len(pd.read_csv(B/(fn+'.csv')).columns)).format.wrap_text=True
# Show an actual independent check of spreadsheet formula results before export.
print(w.inspect({'kind':'table','range':'Policy Calc!T2:AA5','include':'values,formulas','table_max_rows':4,'table_max_cols':8}).ndjson)
print(w.inspect({'kind':'table','range':f'BOM Cost!G{end+2}:G{end+2}','include':'values,formulas'}).ndjson)
try: w.render({'sheet_name':'Executive summary','range':'A1:N20','scale':1}).save(str(R/'03_Dashboards'/'excel_summary_preview.png'))
except Exception as err: print('Preview unavailable:',err)
SpreadsheetFile.export_xlsx(w).save(str(R/'MaxFresh_Inventory_Analytics.xlsx'))
