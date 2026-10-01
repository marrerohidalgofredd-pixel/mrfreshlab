import sys,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path('video-tools').resolve()))
import av
from PIL import Image,ImageDraw
src=Path(r'C:\Users\marre\OneDrive\Desktop\videos para implementar a mrfreshlab');out=Path('video-review/update-2026-09-30');out.mkdir(exist_ok=True)
rows=[]
for index,f in enumerate(sorted(src.glob('*.mp4')),1):
 ident=f'V{index:02d}';folder=out/ident;folder.mkdir(exist_ok=True)
 with av.open(str(f)) as c:
  row=dict(id=ident,name=f.name,path=str(f),sha256=hashlib.sha256(f.read_bytes()).hexdigest(),bytes=f.stat().st_size,duration=c.duration/av.time_base,audio=bool(c.streams.audio));rows.append(row)
  target=0;thumbs=[]
  for frame in c.decode(video=0):
   t=float(frame.time or 0)
   if t<target:continue
   im=frame.to_image();im.save(folder/f'{int(target):04d}.jpg');im.thumbnail((300,430));tile=Image.new('RGB',(320,460),'#10202b');tile.paste(im,((320-im.width)//2,25));ImageDraw.Draw(tile).text((10,7),f'{ident} {t:.1f}s',fill='white');thumbs.append(tile);target+=5
  for start in range(0,len(thumbs),12):
   group=thumbs[start:start+12];sheet=Image.new('RGB',(1280,460*((len(group)+3)//4)),'#10202b')
   for j,im in enumerate(group):sheet.paste(im,((j%4)*320,(j//4)*460))
   sheet.save(folder/f'contact-{start//12}.jpg')
(out/'inventory.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(rows,ensure_ascii=False))
imgs=list(sorted(src.glob('*.jpeg')));sheet=Image.new('RGB',(1200,800),'#10202b')
for i,f in enumerate(imgs):
 im=Image.open(f);im.thumbnail((590,740));sheet.paste(im,((i%2)*600,(i//2)*400))
 # Individual files viewed separately; preserve original names in inventory.
 Image.open(f).save(out/f'image-{i+1}.jpg')
