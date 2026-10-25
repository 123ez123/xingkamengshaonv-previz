from PIL import Image, ImageDraw
from pathlib import Path
import json
folder=Path(__file__).resolve().parents[1]/'审核'/'v04'
shots=json.loads((folder/'镜头表.json').read_text(encoding='utf-8'))
for suffix in ['a','b','c']:
 files=sorted(folder.glob(f'shot_*_{suffix}_*.png'))
 sheet=Image.new('RGB',(4*384,4*238),(20,24,30));d=ImageDraw.Draw(sheet)
 for i,p in enumerate(files):
  im=Image.open(p).convert('RGB').resize((384,216));x=i%4*384;y=i//4*238;sheet.paste(im,(x,y))
  q=shots[i];d.text((x+8,y+219),f"SHOT {q['shot']:02} | {q['start_frame']} - {q['end_frame']} | {q['lens_mm']} mm",fill='white')
 sheet.save(folder/f'contact_{suffix}.jpg')
