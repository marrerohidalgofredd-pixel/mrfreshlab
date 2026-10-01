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
    sources=list(args.archives)
    if not sources:
        sources.extend(DEST.glob('*.zip'))
        sources.extend((BASE/'Mrfresh_Trading_Floor_v0.30/CONTINUIDAD/versiones_originales').glob('*.zip'))
        sources.extend((BASE/'outputs').glob('*v0*.zip'))
        sources.append(BASE.parent/'referenced-chatgpt-conversation-this-is-an-2/outputs/Mrfresh_Trading_Floor_v0.13.zip')
    DEST.mkdir(exist_ok=True)
    registry=DEST/'REGISTRO_VERSIONES.json'
    records=json.loads(registry.read_text(encoding='utf-8'))['archives'] if registry.exists() else []
    seen={r['sha256'] for r in records}
    copied=0
    for source in sources:
        if not source.is_file(): raise FileNotFoundError(source)
        match=re.search(r'v(\d+\.\d+)',source.name,re.I)
        if not match: continue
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
    missing=[f'0.{i}' for i in range(1,31) if f'0.{i}' not in available]
    for r in records:
        if digest(DEST/r['file'])!=r['sha256']: raise ValueError(f"Archivo registrado alterado: {r['file']}")
    covered=['0.5','0.6','0.7','0.8','0.10']
    confirmation='El usuario confirmó que no descargó v0.5–v0.8 ni v0.10 y que v0.11 contiene lo anterior. No requieren recuperación. Declaración del usuario, no comparación independiente del código.'
    data={'updated_at':datetime.now(timezone.utc).isoformat(),'directory':str(DEST),'archives':records,'not_located':missing,'recovery_pending':[v for v in missing if v not in covered],'covered_by_v011_per_user':covered,'note':confirmation}
    registry.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines=['# Versiones guardadas de MRFRESHlab','',f'Carpeta: {DEST}','','Cada ZIP está comprobado por CRC y SHA-256. Origen y hash completos en REGISTRO_VERSIONES.json.','','| Versión | Descargable local | Tamaño |','|---|---|---|']
    lines.extend(f"| {r['version']} | [{r['file']}]({r['file']}) | {r['bytes']:,} bytes |" for r in records)
    lines.extend(['','Numeraciones sin ZIP individual: '+', '.join(missing)+'.',confirmation,'Estas cinco versiones no son pendientes ni bloquean la continuidad.','','Próximas entregas: ejecutar guardar_versiones_escritorio.py con la ruta del ZIP publicado. Conserva archivos distintos y actualiza este registro.'])
    (DEST/'REGISTRO_VERSIONES.md').write_text('\n'.join(lines)+'\n',encoding='utf-8')
    print(json.dumps({'copied':copied,'versions':len(available),'archives':len(records),'not_located':missing,'directory':str(DEST)},ensure_ascii=False))

if __name__=='__main__': main()
