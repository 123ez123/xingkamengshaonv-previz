import sys,json
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];mode=sys.argv[1] if len(sys.argv)>1 else 'mids';folder=ROOT/'审核'/mode
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',17)
files=sorted([*folder.glob('*.png'),*folder.glob('*.jpg')]);out=folder/'sheets';out.mkdir(exist_ok=True)
for i in range(0,len(files),9):
 canvas=Image.new('RGB',(1440,870),'#202630');d=ImageDraw.Draw(canvas)
 for j,p in enumerate(files[i:i+9]):
  im=Image.open(p).convert('RGB');im.thumbnail((480,270));x=j%3*480;y=j//3*290;canvas.paste(im,(x,y));d.text((x+5,y+270),f'{p.stem} | {(int(p.stem)-1)/24:.2f}s',font=font,fill='white')
 canvas.save(out/f'sheet_{i//9+1:02}.jpg',quality=91)
print(len(files),'frames',len(list(out.glob('*.jpg'))),'sheets')
