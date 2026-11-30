from pathlib import Path
import zipfile
r=Path(__file__).resolve().parent
with zipfile.ZipFile(r.parent/'MaxFresh_Milestone2_Final.zip','w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(r.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts and p.name!='m1_frozen.csv': z.write(p,p.relative_to(r))
