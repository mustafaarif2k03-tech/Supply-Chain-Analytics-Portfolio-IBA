# Milestone 2 | 00_BOM | DRAFT v0.9 for student approval (becomes v1.0 after approval). Fixed seed 42 (tables are deterministic).
# Illustrative model built from public information and synthetic data. Not company internal data.
import numpy as np, pandas as pd, json
np.random.seed(42)
BAN = "Illustrative model built from public information and synthetic data. Not company internal data."
VER, EFF = "0.9-draft", "2023-10-01"
FG, SFG, PLANT = "FG-CPP-MFRG-125", "SFG-PASTE-MFRG", "PLANT-KOT"

# ---------------- evidence register (sources actually opened or seen in search results) ----------------
evidence = [
 ("E01","Colgate-Palmolive (Pakistan) Ltd, Third Quarter Report Jul-Mar 2026 (PSX)","https://dps.psx.com.pk/download/document/276247.pdf","p.2 manufacturing facilities (G-6 and H-36(B) S.I.T.E. Kotri; 217 Sundar Industrial Estate, Lahore); p.4 sourcing concentrated in GCC, lead times extended, alternates limited; p.6 turnover 124,121m, net turnover 91,142m, cost of sales 58,473m, gross margin 35.84%; p.12 note 5 stock in trade (raw and packing 8,772.7m, WIP 1,349.5m, FG manufactured 3,400.1m, FG trading 578.2m, provision for obsolete 101.8m at 31 Mar 2026); p.14 LCs 4,271.6m; p.17-18 purchases from associated companies 3,621.5m; personal care 23,125m of 91,142m net turnover","Opened and read in full. Page numbers to be re-checked by student."),
 ("E02","Colgate-Palmolive (Pakistan) Ltd, Annual Report 2025-26 (PSX)","https://dps.psx.com.pk/download/document/282181.pdf","Manufacturing facilities list; net revenue 125,220m vs 116,001m; gross profit 35.01% vs 35.10%; '100% Recyclable Toothpaste Portfolio' milestone","Seen in search excerpts only. Student must open and confirm."),
 ("E03","Colgate Saudi Arabia: Fresh Confidence Gel Xtreme Red product page","https://www.colgate.com/en-sa/products/toothpaste/colgate-fresh-confidence-gel-xtreme-red","Ingredients: sorbitol, aqua, hydrated silica, sodium lauryl sulfate, aroma, PEG-12, cellulose gum, sodium fluoride, sodium saccharin, eugenol, CI 16035; total fluoride 1450 ppm","PROXY: different market and product name from Pakistan MaxFresh Red Gel. Pakistan label not checked."),
 ("E04","foodpanda.pk listing: Colgate MaxFresh Spicy Fresh Toothpaste 125g","https://www.foodpanda.pk/groceries/product/4J257F/colgate-maxfresh-spicy-fresh-toothpaste-125g","Retail list price Rs 325, selling price about Rs 292.5","Retail price evidence; date of listing not verified."),
 ("E05","healthwire.pk: Colgate Maxfresh Red Spicy Fresh (125G+25G) and Maxfresh Red Gel 75G","https://healthwire.pk/pharmacy/medicine/colgate-maxfresh-red-25g","Manufacturer shown as Colgate-Palmolive (Pakistan) Ltd; red gel variants sold in Pakistan","Seen in search excerpt only."),
 ("E06","US patents describing generic toothpaste manufacture and tube filling","https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/9827170 ; .../6613310 ; .../9567138","Hot-process gel premix, vacuum mixing of abrasive then flavour then surfactant, discharge to tube filling; tube blown/vacuum cleaned, capped, filled, sealed, coded, boxed","GENERIC process, not Colgate-specific."),
 ("E07","Retail label: Colgate MaxFresh Fluoride Watermelon Blast & Mint (US)","https://stopandshop.com/groceries/health-beauty/oral-care/toothpaste/baby-childrens-toothpaste/colgate-maxfresh-fluoride-watermelon-blast-mint-toothpaste-45-oz-box.html","Inactive ingredients incl. PEG-12, cellulose gum, glycerin, cocamidopropyl betaine; 'Recyclable Tube & Carton'","PROXY: US formulation."),
 ("E08","Wikipedia: Colgate-Palmolive Pakistan","https://en.wikipedia.org/wiki/Colgate-Palmolive_Pakistan","Kotri plant history; toothpaste launched 1988 with toothpaste plant","Secondary source. Which site makes MaxFresh Red Gel is ASSUMED (Kotri)."),
]
pd.DataFrame(evidence, columns=["evidence_id","source","url","what_it_supports","status_and_limits"]).to_csv("evidence_register.csv", index=False)

# ---------------- products ----------------
prod = pd.DataFrame([
 [FG,"Colgate MaxFresh Red Gel toothpaste 125 g (tube in inner carton)","Colgate MaxFresh","Oral care - toothpaste",0,"tube",125,126.5,72,60,72*60,1.40,36,"REAL product and pack size (E04, E05); fill target, case and pallet configuration ASSUMED"],
 [SFG,"MaxFresh Red Gel bulk paste (semi-finished)","Colgate MaxFresh","Oral care - toothpaste",1,"kg",None,None,None,None,None,1.40,6,"ASSUMED intermediate; density and hold time ASSUMED"],
], columns=["sku_id","sku_name","brand","product_family","bom_level","uom","pack_size_g","target_fill_g","tubes_per_case","cases_per_pallet","tubes_per_pallet","density_g_per_ml","shelf_life_months","provenance_note"])
prod.to_csv("product_master.csv", index=False)

hdr = pd.DataFrame([
 ["BOM-"+FG,VER,EFF,None,FG,"1,000 tubes (125 g each)","Draft for student approval","ASSUMED"],
 ["BOM-"+SFG,VER,EFF,None,SFG,"1,000 kg of paste","Draft for student approval","ASSUMED"]],
 columns=["bom_id","version","effective_from","effective_to","parent_sku","output_basis","status","provenance_tag"])
hdr.to_csv("bom_header.csv", index=False)

# ---------------- materials: id, name, class, uom, hazard, storage, shelf_days, supplier_cat, import, MOQ, lot, cost(low,base,high), LT(low,base,high), crit, note
M = [
 ("RM-SORB70","Sorbitol 70% solution (humectant)","RM-direct","kg","N","Ambient bulk/IBC",720,"CAT-HUMECTANT","Y",5000,1250,(260,310,380),(35,45,70),"High","Label ingredient #1 in proxy (E03)"),
 ("RM-SILICA","Hydrated silica (abrasive and thickener)","RM-direct","kg","N","Ambient dry store",1095,"CAT-SILICA","Y",10000,500,(360,430,520),(40,60,90),"High","Label (E03); grade split not modelled"),
 ("RM-WATER-DM","Demineralised process water","RM-direct","kg","N","In-plant utility",1,"CAT-UTILITY","N",0,1,(0.4,0.6,1.0),(0,0,0),"Medium","Produced on site (RO); costed per kg"),
 ("RM-PEG12","PEG-12 (humectant / solvent)","RM-direct","kg","N","Ambient drums",730,"CAT-HUMECTANT","Y",4000,220,(540,640,780),(35,45,70),"Medium","Label (E03)"),
 ("RM-SLS","Sodium lauryl sulfate powder (foaming agent)","RM-direct","kg","N","Dry store, dust-controlled",730,"CAT-SURF-POLYMER","Y",2000,25,(580,690,820),(35,45,70),"High","Label (E03)"),
 ("RM-CMC","Cellulose gum / CMC (binder)","RM-direct","kg","N","Ambient dry store",730,"CAT-SURF-POLYMER","Y",1000,25,(950,1150,1400),(40,50,75),"Medium","Label (E03)"),
 ("RM-NAF","Sodium fluoride (anticavity active)","RM-direct","kg","Y","Locked toxic-material store",1095,"CAT-FLUORIDE-SWEET","Y",500,25,(1000,1250,1600),(45,60,90),"High","Active; dose DERIVED from 1450 ppm F (E03)"),
 ("RM-SACCH","Sodium saccharin (sweetener)","RM-direct","kg","N","Ambient dry store",1095,"CAT-FLUORIDE-SWEET","Y",500,25,(1500,1900,2400),(40,50,75),"Low","Label (E03)"),
 ("RM-FLAV-RG","Spicy-fresh flavour/aroma blend (incl. eugenol)","RM-direct","kg","Y","Flammable cabinet, cool",365,"CAT-FLAVOR-COLOR","Y",200,25,(4800,6200,8000),(35,50,80),"High","Label 'aroma, eugenol' (E03); blend is ASSUMED"),
 ("RM-CRYSTAL","Cooling crystal granules (menthol-type)","RM-direct","kg","N","Cool dry store",548,"CAT-FLAVOR-COLOR","Y",200,25,(4000,5200,6800),(40,60,90),"Medium","ASSUMED from 'cooling crystals' product claims (India listings); not on proxy label"),
 ("RM-CI16035","Colourant CI 16035 (red)","RM-direct","kg","N","Ambient dry store",1095,"CAT-FLAVOR-COLOR","Y",25,1,(28000,36000,48000),(40,60,90),"Low","Label CI 16035 (E03)"),
 ("PM-TUBE-125","Printed laminated empty tube, 125 g size, with shoulder","PM-primary","each","N","Dry covered store",365,"CAT-TUBE","N",100000,5000,(19,23,28),(20,30,45),"High","Recyclable tube (E02, E07); material grade ASSUMED"),
 ("PM-CAP","Tube cap (PP)","PM-primary","each","N","Dry covered store",1095,"CAT-CAP","N",100000,10000,(4.0,4.8,6.0),(14,21,35),"High","ASSUMED separate purchased cap"),
 ("PM-CARTON-IN","Printed folding carton (inner box)","PM-secondary","each","N","Dry covered store, humidity controlled",365,"CAT-PAPERBOARD","N",50000,2500,(7.5,9.0,11),(10,14,25),"Medium","Tube-in-carton pack (E07 shows carton); Pakistan pack ASSUMED"),
 ("PM-SHIPPER-72","Corrugated shipper case (72 tubes)","PM-tertiary","each","N","Dry covered store",365,"CAT-CORRUGATED","N",2000,100,(280,330,400),(7,10,18),"Medium","72 per case ASSUMED"),
 ("PM-TAPE","Case sealing tape 48 mm","PM-tertiary","m","N","Dry store",365,"CAT-LABEL-TAPE-FILM","N",1000,100,(1.5,1.9,2.4),(10,14,25),"Low","ASSUMED 4 m per case"),
 ("PM-LABEL-CASE","Case label (barcode / batch)","PM-tertiary","each","N","Dry store",365,"CAT-LABEL-TAPE-FILM","N",20000,1000,(2.5,3.5,5.0),(10,14,25),"Low","1 per case ASSUMED"),
 ("PM-STRETCH","Pallet stretch film","PM-tertiary","kg","N","Dry store",365,"CAT-LABEL-TAPE-FILM","N",200,20,(400,480,600),(10,14,25),"Low","0.3 kg per pallet ASSUMED"),
 ("IC-INK-CODING","Inkjet coding ink and make-up fluid","Indirect consumable","ml","Y","Flammable cabinet",365,"CAT-LABEL-TAPE-FILM","Y",10000,1000,(2.2,3.0,4.0),(20,30,60),"Low","0.02 ml per tube ASSUMED"),
 # alternates (excluded from explosion)
 ("RM-GLYCERIN","Glycerin 99.5% (substitute for part of sorbitol)","RM-alternate","kg","N","Ambient drums",1095,"CAT-HUMECTANT","Y",4000,250,(340,420,520),(35,45,70),"Medium","Alternate; partial technical substitute (E07 lists glycerin in other MaxFresh variants)"),
 ("RM-SLS30","Sodium lauryl sulfate 30% solution (substitute for SLS powder)","RM-alternate","kg","N","Ambient drums",365,"CAT-SURF-POLYMER","Y",2000,200,(190,260,330),(35,45,70),"Medium","Alternate; 1 kg powder replaces about 3.33 kg of 30% solution (ASSUMED)"),
 ("RM-SILICA-B","Hydrated silica, second-source grade","RM-alternate","kg","N","Ambient dry store",1095,"CAT-SILICA","Y",10000,500,(370,445,540),(40,65,95),"Medium","Second source; qualification needed (ASSUMED)"),
 ("PM-TUBE-125-B","Printed laminated tube, second converter","PM-alternate","each","N","Dry covered store",365,"CAT-TUBE","N",100000,5000,(20,24.5,30),(20,30,45),"Medium","Second source (ASSUMED)"),
]
mro = [  # id, name, equipment, cost tuple, LT tuple, MOQ, crit, annual_qty
 ("MRO-FILL-NOZ","Filling nozzle and valve seal kit","EQ-TFILL-01",(18000,24000,32000),(30,60,90),2,"High",8),
 ("MRO-SEAL-JAW","Tube sealing jaw / hot-air heater set","EQ-TFILL-01",(60000,85000,120000),(45,75,120),1,"High",3),
 ("MRO-TUBE-CUP","Tube holder cups (set of 10)","EQ-TFILL-01",(9000,12000,16000),(30,45,90),2,"Medium",6),
 ("MRO-SERVO","Servo motor and drive (filler)","EQ-TFILL-01",(250000,340000,480000),(60,90,150),1,"High",1),
 ("MRO-PLC-CARD","PLC I/O card (filler / cartoner)","EQ-TFILL-01",(45000,65000,95000),(60,100,160),1,"High",1),
 ("MRO-VMIX-SEAL","Mechanical seal, vacuum mixer","EQ-VMIX-01",(55000,75000,105000),(45,75,120),1,"High",2),
 ("MRO-GEARBOX-OIL","Gearbox oil, 20 L","EQ-VMIX-01",(14000,18000,24000),(10,14,25),2,"Low",6),
 ("MRO-VAC-OIL","Vacuum pump oil, 20 L","EQ-VACPUMP-01",(16000,21000,28000),(10,14,25),2,"Medium",8),
 ("MRO-VAC-VANE","Vacuum pump vane set","EQ-VACPUMP-01",(30000,42000,60000),(30,60,90),1,"High",2),
 ("MRO-PUMP-ROTOR","Lobe pump rotor and seal kit","EQ-HOLD-01",(70000,95000,135000),(45,75,120),1,"High",2),
 ("MRO-CART-CUPS","Cartoner suction cups (set)","EQ-CARTON-01",(7000,10000,14000),(14,30,60),4,"Medium",12),
 ("MRO-CART-BELT","Cartoner feed belt","EQ-CARTON-01",(12000,16000,22000),(14,30,60),2,"Medium",4),
 ("MRO-CASE-BELT","Case packer belt set","EQ-CASEP-01",(15000,20000,28000),(14,30,60),1,"Medium",3),
 ("MRO-GLUE-NOZ","Case sealer / glue nozzle","EQ-CASEP-01",(5000,7000,10000),(10,21,45),4,"Low",10),
 ("MRO-INK-HEAD","Inkjet print head","EQ-CODER-01",(90000,125000,170000),(30,60,100),1,"Medium",2),
 ("MRO-RO-MEMB","RO membrane element","EQ-RO-01",(80000,110000,150000),(30,60,90),2,"Medium",2),
 ("MRO-RO-FILT","RO cartridge filter","EQ-RO-01",(2500,3500,5000),(7,14,30),20,"Low",40),
 ("MRO-STEAM-TRAP","Steam trap","EQ-STEAM-01",(6000,9000,13000),(7,21,45),2,"Low",4),
 ("MRO-AIR-FILT","Compressed-air filter element","EQ-COMP-01",(8000,12000,17000),(14,30,60),2,"Low",6),
 ("MRO-BEARING","Bearing set (mixer and filler drives)","EQ-VMIX-01",(12000,18000,26000),(7,14,45),2,"Medium",6),
 ("MRO-PHOTO","Photo-electric sensor (line)","EQ-CARTON-01",(5500,8000,11500),(14,30,60),5,"Medium",10),
 ("MRO-CHILL-FILT","Chiller strainer / filter","EQ-CHILL-01",(7000,10000,14000),(14,30,60),2,"Low",3),
]
mm = []
for r in M:
    mm.append([r[0],r[1],r[2],r[3],r[4],r[5],r[6],"TBD",r[7],r[8],r[9],r[10],r[11][1],"|".join(map(str,r[11])),r[12][1],"|".join(map(str,r[12])),r[13],
               "ASSUMED" if not r[0].startswith("RM-NAF") else "DERIVED/ASSUMED",r[14]])
for r in mro:
    mm.append([r[0],r[1],"MRO spare","each","N","Spares store",1825,"TBD","CAT-MRO-OEM" if r[4][1]>=45 else "CAT-MRO-LOCAL","Y" if r[4][1]>=45 else "N",r[5],1,r[3][1],"|".join(map(str,r[3])),r[4][1],"|".join(map(str,r[4])),r[6],"ASSUMED","Linked to "+r[2]])
mat = pd.DataFrame(mm, columns=["material_id","material_name","material_class","uom","hazard_flag","storage_type","shelf_life_days","abc_class","supplier_category","import_flag","MOQ","lot_multiple","unit_cost_PKR","cost_low_base_high","lead_time_days","lt_low_base_high","criticality","provenance_tag","note"])
mat["import_flag"] = mat["import_flag"].where(~mat.supplier_category.str.startswith("CAT-MRO"), mat["import_flag"])
mat.to_csv("material_master.csv", index=False)
MI = mat.set_index("material_id")

# ---------------- BOM lines ----------------
form = [("RM-SORB70",0.45,99.5),("RM-SILICA",0.20,99.2),("RM-PEG12",0.03,99.6),("RM-SLS",0.015,99.3),("RM-CMC",0.009,99.5),
        ("RM-NAF",0.003204,99.8),("RM-SACCH",0.0025,99.6),("RM-FLAV-RG",0.012,99.0),("RM-CRYSTAL",0.003,99.0),("RM-CI16035",0.00003,99.0)]
water = round(1-sum(q for _,q,_ in form),6); form.insert(2,("RM-WATER-DM",water,99.9))
fgl = [(SFG,0.1265,"kg",98.0,"in-house"),("PM-TUBE-125",1,"each",99.0,"purchased"),("PM-CAP",1,"each",99.5,"purchased"),("PM-CARTON-IN",1,"each",98.5,"purchased"),
       ("PM-SHIPPER-72",1/72,"each",99.5,"purchased"),("PM-TAPE",4/72,"m",98.0,"purchased"),("PM-LABEL-CASE",1/72,"each",99.5,"purchased"),
       ("PM-STRETCH",0.3/4320,"kg",98.0,"purchased"),("IC-INK-CODING",0.02,"ml",95.0,"purchased")]
lines = []
def add(bom, parent, parent_uom, cid, qty, cuom, yld, level, ctype, sourcing, alt=0, group="", ratio=1.0, conv=1.0):
    m = MI.loc[cid]; gross = qty*conv; net = gross/(yld/100)
    lines.append(dict(bom_id=bom, version=VER, effective_from=EFF, parent_sku=parent, component_id=cid, component_name=m.material_name if cid in MI.index else cid, level=level, component_type=ctype,
        quantity_per_parent=qty, parent_output_uom=parent_uom, component_uom=cuom, conversion_factor=conv, gross_usage=gross, scrap_yield_percent=yld, net_requirement=net, sourcing_type=sourcing,
        lead_time_days=m.lead_time_days, unit_cost_PKR=m.unit_cost_PKR, MOQ=m.MOQ, criticality=m.criticality, provenance_tag="ASSUMED" if cid!="RM-NAF" else "DERIVED",
        source_or_assumption="Formulation % ASSUMED around ingredient order on label (E03); NaF from 1450 ppm F" if level==2 else "Pack and process quantities ASSUMED; materials per label (E03, E07)",
        low_base_high_range=m.cost_low_base_high, is_alternate=alt, alt_group=group, substitution_ratio=ratio))
for cid,q,y in form: add("BOM-"+SFG, SFG, "kg", cid, q, "kg", y, 2, "ingredient", "purchased" if cid!="RM-WATER-DM" else "in-house utility")
for cid,q,u,y,s in fgl:
    ctype = {"SFG":"semi-finished"}.get(cid[:3], "packaging" if cid.startswith("PM") else "indirect consumable" if cid.startswith("IC") else "semi-finished")
    if cid==SFG:
        lines.append(dict(bom_id="BOM-"+FG, version=VER, effective_from=EFF, parent_sku=FG, component_id=SFG, component_name="MaxFresh Red Gel bulk paste", level=1, component_type="semi-finished", quantity_per_parent=q,
          parent_output_uom="tube", component_uom="kg", conversion_factor=1.0, gross_usage=q, scrap_yield_percent=y, net_requirement=q/(y/100), sourcing_type="in-house", lead_time_days=0, unit_cost_PKR=None, MOQ=None,
          criticality="High", provenance_tag="ASSUMED", source_or_assumption="Target fill 126.5 g for 125 g label (1.2% overfill) and 98% filling yield ASSUMED", low_base_high_range="", is_alternate=0, alt_group="", substitution_ratio=1.0))
    else: add("BOM-"+FG, FG, "tube", cid, q, u, y, 1, ctype, s)
for alt, grp, repl, ratio, conv in [("RM-GLYCERIN","ALT-HUMECT","RM-SORB70",0.2,1.0),("RM-SLS30","ALT-SLS","RM-SLS",1.0,10/3),("RM-SILICA-B","ALT-SILICA","RM-SILICA",1.0,1.0)]:
    q = dict((c,qq) for c,qq,_ in form)[repl]*ratio
    add("BOM-"+SFG, SFG, "kg", alt, q, "kg", 99.0, 2, "alternate", "purchased", 1, grp, ratio, conv)
add("BOM-"+FG, FG, "tube", "PM-TUBE-125-B", 1, "each", 99.0, 1, "alternate", "purchased", 1, "ALT-TUBE", 1.0)
bl = pd.DataFrame(lines); bl.to_csv("bom_lines.csv", index=False)

# ---------------- equipment, links, routing, supplier map ----------------
eq = [
 ("EQ-DISP-01","Powder dispensing booth with scales","Dispensing","production",PLANT,"2000","kg/shift","Medium"),
 ("EQ-PREMIX-01","Jacketed gel premix kettle with high-shear mixer, 1,500 L","Gel premix","production",PLANT,"1500","L","High"),
 ("EQ-VMIX-01","Vacuum mixer-deaerator, 3,000 kg","Vacuum mixing","production",PLANT,"3000","kg/batch","High"),
 ("EQ-VACPUMP-01","Vacuum pump for mixer","Vacuum mixing","utility",PLANT,"1","unit","High"),
 ("EQ-HOLD-01","Paste holding tank and lobe transfer pump","Transfer","production",PLANT,"3000","kg","High"),
 ("EQ-TFILL-01","Rotary tube filling, sealing and coding machine","Tube filling","production",PLANT,"120","tubes/min","High"),
 ("EQ-CODER-01","Inkjet coder (tube and carton)","Tube filling","production",PLANT,"120","tubes/min","Medium"),
 ("EQ-CARTON-01","Cartoner","Cartoning","production",PLANT,"100","cartons/min","High"),
 ("EQ-CASEP-01","Case packer and sealer","Case packing","production",PLANT,"12","cases/min","Medium"),
 ("EQ-PALLET-01","Pallet stretch wrapper","Palletising","production",PLANT,"30","pallets/h","Low"),
 ("EQ-RO-01","RO / demineralised water plant","Utilities","utility",PLANT,"2000","L/h","High"),
 ("EQ-STEAM-01","Boiler / hot water system","Utilities","utility",PLANT,"1","unit","High"),
 ("EQ-CHILL-01","Chiller","Utilities","utility",PLANT,"1","unit","Medium"),
 ("EQ-COMP-01","Compressed air system","Utilities","utility",PLANT,"1","unit","High"),
 ("EQ-ETP-01","Effluent treatment plant","Utilities","utility",PLANT,"1","unit","Medium"),
]
eqm = pd.DataFrame(eq, columns=["equipment_id","equipment_name","process_stage","category","plant_id","rated_capacity","capacity_uom","criticality"])
eqm["provenance_tag"]="ASSUMED"; eqm["source_or_assumption"]="Generic toothpaste line (E06); Colgate has an effluent treatment plant (company briefing, seen in search) but its link to this SKU and all capacities are ASSUMED; plant site Kotri ASSUMED (E01, E08)"
eqm.to_csv("equipment_master.csv", index=False)
links = pd.DataFrame([[f"LNK-{i+1:03d}", r[2], r[0], "MRO spare", r[7], MI.loc[r[0]].criticality, MI.loc[r[0]].lead_time_days, "ASSUMED"] for i,r in enumerate(mro)],
    columns=["link_id","equipment_id","material_id","link_type","expected_annual_usage_qty","criticality","lead_time_days","provenance_tag"])
links.to_csv("equipment_material_links.csv", index=False)
rt = pd.DataFrame([
 ["RT-10","OP10","Receipt, QC and storage of materials","-","-","-",0,100.0,3,0.8,"Includes NaF locked store and flavour flammable cabinet"],
 ["RT-10","OP20","Dispensing / weighing of powders and liquids","EQ-DISP-01","kg",2000,20,99.5,2,0.6,"Dust control"],
 ["RT-10","OP30","Gel premix (binder hydration, humectant, hot process)","EQ-PREMIX-01","kg",1500,30,99.5,2,2.0,"E06"],
 ["RT-10","OP40","Vacuum mixing: silica, flavour, SLS, then deaerate","EQ-VMIX-01","kg",3000,45,99.0,2,4.5,"E06; batch 2,500 kg ASSUMED"],
 ["RT-10","OP50","QC release (pH, viscosity, fluoride, micro) and hold","-","-","-",0,100.0,2,0.1,"Quality hold ASSUMED 8-24 h"],
 ["RT-20","OP60","Transfer to filler hopper","EQ-HOLD-01","kg",3000,15,99.8,1,0.3,""],
 ["RT-20","OP70","Tube filling, sealing and coding","EQ-TFILL-01","tubes/min",120,30,98.0,3,6.0,"E06"],
 ["RT-20","OP80","Cartoning","EQ-CARTON-01","cartons/min",100,20,99.5,2,2.2,""],
 ["RT-20","OP90","Case packing, sealing, labelling","EQ-CASEP-01","cases/min",12,15,99.9,3,1.2,"72 tubes per case ASSUMED"],
 ["RT-20","OP100","Palletising, stretch wrap and dispatch to warehouse","EQ-PALLET-01","pallets/h",30,10,99.9,2,0.4,"60 cases per pallet ASSUMED"],
], columns=["routing_id","operation","description","equipment_id","rate_uom","std_rate","setup_minutes","yield_percent","labour_heads","kwh_per_1000_tubes","note"])
rt["provenance_tag"]="ASSUMED"; rt.to_csv("routing_process.csv", index=False)
sup = pd.DataFrame([
 ["CAT-HUMECTANT","Humectants (sorbitol, PEG, glycerin)","Imported (region assumed GCC hub)",45,"Company reports primary sourcing concentrated in GCC (E01 p.4); mapping to this category ASSUMED"],
 ["CAT-SILICA","Silica abrasives","Imported (Asia assumed)",60,"ASSUMED"],
 ["CAT-SURF-POLYMER","Surfactants and polymers (SLS, CMC)","Imported (GCC / Asia assumed)",45,"ASSUMED; E01 p.4 for GCC concentration"],
 ["CAT-FLUORIDE-SWEET","Fluoride and sweetener","Imported",60,"ASSUMED"],
 ["CAT-FLAVOR-COLOR","Flavour, cooling crystals, colour","Imported (possibly via associated companies)",50,"Associated-company purchases exist (E01 p.17-18); mapping ASSUMED"],
 ["CAT-TUBE","Laminated tube converters","Local / regional",30,"ASSUMED"],
 ["CAT-CAP","Injection-moulded caps","Local",21,"ASSUMED"],
 ["CAT-PAPERBOARD","Folding cartons","Local",14,"ASSUMED"],
 ["CAT-CORRUGATED","Corrugated cases","Local",10,"ASSUMED"],
 ["CAT-LABEL-TAPE-FILM","Labels, tape, film, coding ink","Local / imported",14,"ASSUMED"],
 ["CAT-MRO-OEM","Machine OEM spares","Imported",75,"ASSUMED"],
 ["CAT-MRO-LOCAL","Local MRO (belts, bearings, filters, oils)","Local",21,"ASSUMED"],
 ["CAT-UTILITY","On-site utilities (RO water)","In-house",0,"ASSUMED"]],
 columns=["supplier_category","description","sourcing_region","typical_lead_time_days","provenance_note"])
sup.to_csv("supplier_category_map.csv", index=False)

# ---------------- explosion for 1,000 tubes ----------------
base = bl[bl.is_alternate==0]
fg = base[base.level==1].set_index("component_id"); ing = base[base.level==2].set_index("component_id")
paste_net_per_tube = fg.loc[SFG,"net_requirement"]
rows = []
for cid,r in fg.iterrows():
    if cid==SFG: continue
    rows.append((cid,r.component_name,1,r.component_uom,r.gross_usage,r.net_requirement,MI.loc[cid].unit_cost_PKR))
for cid,r in ing.iterrows():
    gross_per_tube = r.gross_usage*fg.loc[SFG,"gross_usage"]; net_per_tube = r.net_requirement*paste_net_per_tube
    rows.append((cid,r.component_name,2,r.component_uom,gross_per_tube,net_per_tube,MI.loc[cid].unit_cost_PKR))
ex = pd.DataFrame(rows, columns=["component_id","component_name","level","uom","gross_per_tube","net_per_tube","unit_cost_PKR"])
ex["gross_per_1000_tubes"]=ex.gross_per_tube*1000; ex["net_per_1000_tubes"]=ex.net_per_tube*1000; ex["process_loss_per_1000"]=ex.net_per_1000_tubes-ex.gross_per_1000_tubes
ex["cost_per_1000_tubes_PKR"]=ex.net_per_1000_tubes*ex.unit_cost_PKR; ex["share_of_material_cost_pct"]=ex.cost_per_1000_tubes_PKR/ex.cost_per_1000_tubes_PKR.sum()*100
ex.to_csv("requirements_1000_units.csv", index=False)

# ---------------- validation (Phase D) ----------------
V = []
def chk(name, ok, detail): V.append((name, "PASS" if ok else "FAIL", detail))
ids = set(prod.sku_id)|set(mat.material_id)
chk("All component_ids exist in material or product master", set(bl.component_id)<=ids, f"{bl.component_id.nunique()} components")
chk("All parent_sku exist in product master", set(bl.parent_sku)<=set(prod.sku_id), ", ".join(sorted(set(bl.parent_sku))))
chk("BOM header exists for every bom_id", set(bl.bom_id)<=set(hdr.bom_id), "")
chk("No negative quantities, yields in (0,100]", (bl.quantity_per_parent>0).all() and ((bl.scrap_yield_percent>0)&(bl.scrap_yield_percent<=100)).all(), "")
chk("Formulation sums to 1.000000 kg per kg paste", abs(ing.quantity_per_parent.sum()-1)<1e-9, f"sum={ing.quantity_per_parent.sum():.6f}")
ppm = ing.loc["RM-NAF","quantity_per_parent"]*(18.998403/41.988173)*1e6
chk("Fluoride dose reproduces about 1450 ppm F (E03)", abs(ppm-1450)<5, f"{ppm:.1f} ppm")
chk("gross_usage = quantity x conversion", np.allclose(bl.gross_usage, bl.quantity_per_parent*bl.conversion_factor), "")
chk("net_requirement = gross / (yield/100)", np.allclose(bl.net_requirement, bl.gross_usage/(bl.scrap_yield_percent/100)), "")
# circularity: build edges and test DAG
edges = [(r.parent_sku, r.component_id) for r in bl.itertuples()]
def has_cycle():
    g = {}
    for p,c in edges: g.setdefault(p,[]).append(c)
    seen, stack = set(), set()
    def dfs(n):
        if n in stack: return True
        if n in seen: return False
        seen.add(n); stack.add(n)
        if any(dfs(m) for m in g.get(n,[])): return True
        stack.discard(n); return False
    return any(dfs(n) for n in list(g))
chk("No circular BOM (DAG test)", not has_cycle(), f"{len(edges)} parent-child edges")
chk("Effective dates valid", pd.to_datetime(bl.effective_from).notna().all(), EFF)
chk("Primary UOM consistent with material master", all(MI.loc[r.component_id].uom==r.component_uom for r in bl.itertuples() if r.component_id in MI.index and r.component_type!="alternate"), "")
tot_cost = ex.cost_per_1000_tubes_PKR.sum()
rec = (ex.net_per_1000_tubes*ex.unit_cost_PKR).sum()
chk("Cost roll-up reconciles (sum of lines = total)", abs(tot_cost-rec)<1e-6, f"PKR {tot_cost:,.0f} per 1,000 tubes = PKR {tot_cost/1000:,.2f} per tube")
paste_kg = ex[ex.level==2].net_per_1000_tubes.sum()
implied_yield = paste_net_per_tube*1000/paste_kg*100
chk("Implied compounding yield (paste net / ingredient net) is between 98.5% and 100%", 98.5 <= implied_yield <= 100, f"{paste_kg:.2f} kg ingredients vs {paste_net_per_tube*1000:.2f} kg paste net = {implied_yield:.2f}% (CORRECTED test: first version used a wrong expected band)")
chk("Every MRO spare links to an existing equipment_id", set(links.equipment_id)<=set(eqm.equipment_id), f"{len(links)} links")
chk("Every equipment_id in routing exists", set(rt.equipment_id)-{"-"}<=set(eqm.equipment_id), "")
chk("Every material has a supplier category", set(mat.supplier_category)-{"TBD"}<=set(sup.supplier_category), "")
# calibration sanity vs public financials
net_rev_ratio = 91141854/124121223; cogs_ratio = 58472559/91141854; sales_tax = 20675763/124121223; trade_disc = 12303606/124121223
mat_per_tube = tot_cost/1000
chk("Materials cost per tube is below public cost-of-sales ratio at plausible net price", mat_per_tube < cogs_ratio*0.74*275, f"materials PKR {mat_per_tube:.1f}; COGS ratio {cogs_ratio:.1%}; net/gross {net_rev_ratio:.1%}")
vd = pd.DataFrame(V, columns=["check","result","detail"]); vd.to_csv("bom_validation.csv", index=False)

# ---------------- monthly demand-driven requirement from Milestone 1 demand ----------------
import os
m1 = "../../colgate_maxfresh_weekly_synthetic.csv"
if os.path.exists(m1):
    d = pd.read_csv(m1, parse_dates=["Week_Start_Date"], keep_default_na=False)
    d["month"] = d.Week_Start_Date.dt.to_period("M").astype(str)
    mo = d[d.month.isin(["2026-02","2026-03","2026-04"])].groupby("month").Actual_Demand.sum()
    out = ex[["component_id","component_name","uom","net_per_tube","unit_cost_PKR"]].copy()
    for m, q in mo.items(): out[f"net_req_{m}"] = out.net_per_tube*q
    out.to_csv("monthly_requirements_demo.csv", index=False)
    mo.to_csv("monthly_demand_used.csv")
summary = dict(total_cost_per_tube=tot_cost/1000, paste_net_per_tube_kg=paste_net_per_tube, ppm=ppm, fail=int((vd.result=="FAIL").sum()), checks=len(vd))
json.dump(summary, open("bom_summary.json","w")); print(vd.to_string(index=False)); print(summary)
