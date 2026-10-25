from pathlib import Path
import json,shutil,hashlib
R=Path(__file__).resolve().parents[1]
files=json.loads((R/'05_内部审核/source_inventory.json').read_text(encoding='utf-8'))
indices=[2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,20,23,28,30,31,32,34,35,39,43,46]
records=[]
for i in indices:
 p=Path(files[i]); rel=p.relative_to(Path(r'V:\TG真人剧\资产清单\集数资产\第30集')); dst=R/'02_资产'/rel
 dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dst)
 a=hashlib.sha256(p.read_bytes()).hexdigest();b=hashlib.sha256(dst.read_bytes()).hexdigest();assert a==b
 records.append({'source':str(p),'local':str(dst.relative_to(R)),'sha256':b,'verified':True})
(R/'02_资产/复制校验.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')
print('Copied and SHA256 verified',len(records))
