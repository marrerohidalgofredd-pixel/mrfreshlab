import sys,os,json
from pathlib import Path
sys.path.insert(0,str(Path('video-tools').resolve()))
from faster_whisper import WhisperModel
out=Path('video-review/update-2026-09-30');model=WhisperModel('small',device='cpu',compute_type='int8',download_root='video-models',local_files_only=True)
for item in json.loads((out/'inventory.json').read_text(encoding='utf-8')):
 target=out/item['id']/'transcript.json'
 segments,info=model.transcribe(item['path'],beam_size=5,vad_filter=True)
 rows=[dict(start=s.start,end=s.end,text=s.text) for s in segments]
 target.write_text(json.dumps(dict(language=info.language,probability=info.language_probability,segments=rows),ensure_ascii=False,indent=2),encoding='utf-8');print(item['id']+' DONE',flush=True)
