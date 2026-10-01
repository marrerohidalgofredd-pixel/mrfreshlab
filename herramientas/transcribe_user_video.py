import sys,os,json
from pathlib import Path
sys.path.insert(0,str(Path('video-tools').resolve()))
os.environ['HF_HOME']=str(Path('video-models').resolve())
os.environ['HF_HUB_DISABLE_SYMLINKS_WARNING']='1'
from faster_whisper import WhisperModel
model=WhisperModel('small',device='cpu',compute_type='int8',download_root='video-models')
segments,info=model.transcribe(r'C:\Users\marre\OneDrive\Desktop\videos para implementar a mrfreshlab\NPEM1481.MP4',beam_size=5,vad_filter=True)
rows=[]
for s in segments:
    row={'start':s.start,'end':s.end,'text':s.text};rows.append(row);print(f'{s.start:.1f}-{s.end:.1f}: {s.text}',flush=True)
Path('video-review/transcript.json').write_text(json.dumps({'language':info.language,'probability':info.language_probability,'segments':rows},ensure_ascii=False,indent=2),encoding='utf-8')
