import sys
sys.path.insert(0,'video-tools')
import av
c=av.open(r'C:\Users\marre\OneDrive\Desktop\videos para implementar a mrfreshlab\NPEM1481.MP4')
wanted=iter([0,24,40,48,60,68,84]);t=next(wanted)
for f in c.decode(video=0):
    if float(f.time or 0)>=t:
        f.to_image().save(f'video-review/detail-{t:03d}.jpg')
        t=next(wanted,9999)
