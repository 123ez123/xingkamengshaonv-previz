from PIL import Image, ImageOps, ImageDraw
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'审核'
files=sorted(root.glob('frame_*.png'))
sheet=Image.new('RGB',(4*384,((len(files)+3)//4)*238),(24,28,35))
d=ImageDraw.Draw(sheet)
for i,p in enumerate(files):
 im=Image.open(p).convert('RGB').resize((384,216))
 x=(i%4)*384;y=(i//4)*238;sheet.paste(im,(x,y))
 f=int(p.stem.split('_')[1]);d.text((x+8,y+219),f'{(f-1)/24:.2f}s | F{f:03}',fill='white')
sheet.save(root/'关键帧总览.jpg')
