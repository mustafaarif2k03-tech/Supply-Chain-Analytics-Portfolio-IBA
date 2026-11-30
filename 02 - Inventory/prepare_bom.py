"""Regenerate original draft in temporary directory; preserve IDs, correct units/version for candidate."""
import tempfile, subprocess, sys, shutil
from pathlib import Path
import pandas as pd
B=Path(__file__).resolve().parent/'00_BOM'
with tempfile.TemporaryDirectory() as d:
 subprocess.run([sys.executable,str(B/'generate_bom_original.py')],cwd=d,check=True,stdout=subprocess.DEVNULL)
 for p in Path(d).glob('*.csv'): shutil.copy(p,B/p.name)
for n in ['bom_header','bom_lines']:
 p=B/(n+'.csv'); df=pd.read_csv(p); df['version']='1.0-candidate'
 if n=='bom_header':
  df['output_basis']=['1 tube; example scales to 1,000 tubes','1 kg paste; example scales to 1,000 kg']; df['status']='Candidate; student approval pending'
 else:
  df['physical_usage_per_parent']=df.gross_usage; df['loss_adjusted_input_per_parent']=df.net_requirement
 df.to_csv(p,index=False)
