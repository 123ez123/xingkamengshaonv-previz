from pathlib import Path
import sys
from PIL import Image,ImageDraw
P=Path(__file__).resolve().parent/('构图复查_v04' if '--v04' in sys.argv else '独立复核_v03' if '--v03' in sys.argv else '独立导演复核_v02')
OUT=Path(__file__).resolve().parent/'独立复核_v04' if '--v04' in sys.argv else P
OUT.mkdir(exist_ok=True)
for sid in ([3,5,10,13,15] if '--v04' in sys.argv else [3,6,10,13,15]):
    paths=sorted(P.glob('%02d_*.png'%sid))
    if not paths:continue
    w,h=480,270
    cols=2;rows=(len(paths)+1)//2
    sheet=Image.new('RGB',(w*cols,(h+26)*rows),(28,28,28));draw=ImageDraw.Draw(sheet)
    for j,path in enumerate(paths):
        x=j%cols*w;y=j//cols*(h+26)
        im=Image.open(path).convert('RGB').resize((w,h))
        sheet.paste(im,(x,y+26));draw.text((x+8,y+5),path.stem,fill='white')
    sheet.save(OUT/('SHEET_%02d.jpg'%sid))
