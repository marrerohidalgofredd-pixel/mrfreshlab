"""Archive released MRFRESH ZIPs without replacing different existing files."""
import argparse, hashlib, json, re, shutil, zipfile
from datetime import datetime, timezone
from pathlib import Path

BASE=Path(__file__).resolve().parent
DEST=Path(r'C:\Users\marre\OneDrive\Desktop\mrfreshlab')

def digest(path):
    with path.open('rb') as f: return hashlib.file_digest(f,'sha256').hexdigest()

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('archives',nargs='*',type=Path)
    args=parser.parse_args()
    policy_path=BASE/'POLITICA_ENTREGAS.json'
    if not policy_path.exists(): policy_path=BASE.parent/'POLITICA_ENTREGAS.json'
    policy=json.loads(policy_path.read_text(encoding='utf-8'))
    allowed=set(policy['retained_versions'])
    sources=list(args.archives)
    if not sources:
        sources.extend(p for p in DEST.glob('*.zip') if (m:=re.search(r'v(\d+\.\d+)',p.name,re.I)) and m.group(1) in allowed)
    DEST.mkdir(exist_ok=True)
    registry=DEST/'REGISTRO_VERSIONES.json'
    prior=json.loads(registry.read_text(encoding='utf-8')) if registry.exists() else {}
    retired=prior.get('retired_archives',[])
    records=[]
    for record in prior.get('archives',[]):
        if record['version'] in allowed: records.append(record)
        else:
            if not any(r['sha256']==record['sha256'] for r in retired):
                retired.append({**record,'retired_at':datetime.now(timezone.utc).isoformat(),'reason':'Política de hitos confirmada por usuario 2026-10-02'})
    seen={r['sha256'] for r in records}
    copied=0
    for source in sources:
        if not source.is_file(): raise FileNotFoundError(source)
        match=re.search(r'v(\d+\.\d+)',source.name,re.I)
        if not match: continue
        if match.group(1) not in allowed: raise ValueError(f'Versión fuera de POLITICA_ENTREGAS.json: {source.name}; no publicar avances intermedios')
        sha=digest(source)
        if sha in seen: continue
        with zipfile.ZipFile(source) as archive:
            bad=archive.testzip()
            if bad: raise ValueError(f'ZIP dañado: {source}: {bad}')
        target=DEST/source.name
        if target.exists() and digest(target)!=sha:
            target=DEST/f'{source.stem}__{sha[:12]}{source.suffix}'
        if source.resolve()!=target.resolve() and not target.exists():
            with source.open('rb') as incoming,target.open('xb') as outgoing: shutil.copyfileobj(incoming,outgoing)
            copied+=1
        if digest(target)!=sha: raise ValueError(f'Copia incorrecta: {target}')
        records.append({'version':match.group(1),'file':target.name,'source':str(source.resolve()),'bytes':target.stat().st_size,'sha256':sha,'verified_at':datetime.now(timezone.utc).isoformat(),'zip_crc':'ok'})
        seen.add(sha)
    records.sort(key=lambda r:tuple(map(int,r['version'].split('.'))))
    available={r['version'] for r in records}
    missing=sorted(allowed-available)
    for r in records:
        if digest(DEST/r['file'])!=r['sha256']: raise ValueError(f"Archivo registrado alterado: {r['file']}")
    covered=['0.5','0.6','0.7','0.8','0.10']
    confirmation='El usuario confirmó que no descargó v0.5–v0.8 ni v0.10 y que v0.11 contiene lo anterior. No requieren recuperación. Declaración del usuario, no comparación independiente del código.'
    data={'updated_at':datetime.now(timezone.utc).isoformat(),'directory':str(DEST),'archives':records,'retired_archives':retired,'retention_policy':policy,'not_located':missing,'recovery_pending':missing,'covered_by_v011_per_user':covered,'note':confirmation}
    registry.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Versiones guardadas de MRFRESHlab','',f'Carpeta: {DEST}','','Cada ZIP está comprobado por CRC y SHA-256. Origen y hash completos en REGISTRO_VERSIONES.json.','','| Versión | Descargable local | Tamaño |','|---|---|---|']
    lines.extend(f"| {r['version']} | [{r['file']}]({r['file']}) | {r['bytes']:,} bytes |" for r in records)
    lines.extend(['','Hitos requeridos ausentes: '+(', '.join(missing) or 'ninguno')+'.',confirmation,f'ZIP intermedios retirados del registro activo: {len(retired)}. Historial de hashes conservado en JSON.','','No buscar ni reimportar versiones intermedias. Para entregar v0.40, primero completar aceptación conjunta y añadirla a retained_versions en POLITICA_ENTREGAS.json; después ejecutar el archivador con el ZIP final.'])
    (DEST/'REGISTRO_VERSIONES.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'copied':copied,'versions':len(available),'archives':len(records),'not_located':missing,'directory':str(DEST)},ensure_ascii=False))

if __name__=='__main__': main()
