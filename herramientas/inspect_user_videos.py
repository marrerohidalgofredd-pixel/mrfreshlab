import sys,os,json,hashlib
from pathlib import Path
sys.path.insert(0,str(Path('video-tools').resolve()))
import av
from PIL import Image,ImageDraw
src=Path(r'C:\Users\marre\OneDrive\Desktop\videos para implementar a mrfreshlab')
out=Path('video-review');out.mkdir(exist_ok=True)
inventory=[]
for f in sorted(src.iterdir()):
    if not f.is_file():continue
    row={'name':f.name,'bytes':f.stat().st_size,'sha256':hashlib.sha256(f.read_bytes()).hexdigest()}
    if f.open('rb').read(3)==b'\xff\xd8\xff':
        im=Image.open(f);row.update(actual_type='JPEG',width=im.width,height=im.height);im.save(out/(f.stem+'.jpg'))
    else:
        c=av.open(str(f));row.update(actual_type='video',duration=c.duration/av.time_base)
        frames=[];target=0
        for frame in c.decode(video=0):
            t=float(frame.time or 0)
            if t>=target:
                im=frame.to_image();im.thumbnail((400,500));canvas=Image.new('RGB',(420,535),'#101920');canvas.paste(im,((420-im.width)//2,25));ImageDraw.Draw(canvas).text((12,8),f'{t:.1f}s',fill='white');frames.append(canvas);im.save(out/f'frame-{int(target):03d}.jpg');target+=4
        c.close()
        for start in range(0,len(frames),12):
            group=frames[start:start+12];sheet=Image.new('RGB',(420*4,535*3),'#101920')
            for i,im in enumerate(group):sheet.paste(im,((i%4)*420,(i//4)*535))
            sheet.save(out/f'contact-{start//12+1}.jpg')
    inventory.append(row)
(out/'inventory.json').write_text(json.dumps(inventory,indent=2),encoding='utf-8')
print(json.dumps(inventory,indent=2))
