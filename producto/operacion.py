"""Identity and exclusive service ownership; no trading/network side effects."""
from pathlib import Path
import hashlib
import html
import json
import os

ROOT = Path(__file__).resolve().parent

class InstanceLock:
    def __init__(self, root=ROOT):
        self.root = Path(root).resolve()
        self.handle = None

    def __enter__(self):
        directory = self.root / 'runtime'
        directory.mkdir(exist_ok=True)
        self.handle = (directory / 'service.lock').open('a+b')
        self.handle.seek(0, 2)
        if self.handle.tell() == 0:
            self.handle.write(b'0'); self.handle.flush()
        self.handle.seek(0)
        try:
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_NBLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError as exc:
            self.handle.close(); self.handle = None
            raise RuntimeError('Esta carpeta ya tiene una instancia activa. No se inicia otra.') from exc
        return self

    def __exit__(self, *args):
        if self.handle:
            self.handle.seek(0)
            if os.name == 'nt':
                import msvcrt
                msvcrt.locking(self.handle.fileno(), msvcrt.LK_UNLCK, 1)
            else:
                import fcntl
                fcntl.flock(self.handle, fcntl.LOCK_UN)
            self.handle.close(); self.handle = None

def identity(root=ROOT, *, port=None, source='local', db_path=None, workers=False, network=False):
    root = Path(root).resolve()
    version = json.loads((root / 'VERSION.json').read_text(encoding='utf-8-sig'))
    memory = Path(db_path).resolve() if db_path else root/'data'/f'{source}_memory.db'
    return {'service':'MRFRESHlab','version':version['version'],'mode':'PAPER_ONLY',
            'development':version.get('development',False),'target_version':version.get('target_version'),
            'live_orders_enabled':False,'root':str(root),'data_root':str(memory.parent),
            'instance_id':hashlib.sha256(str(root).casefold().encode()).hexdigest()[:16],
            'memory_db':str(memory),'source':source,'port':port,'pid':os.getpid(),
            'workers_enabled':workers,'research_network_enabled':network,
            'market_connected':False,'finzon_context':'Lectura manual /finzon; caché separada, no feed de ejecución','data_origin':'Copia consistente por base de v0.30; FinZon aislado como contexto externo',
            'legacy_merge':('Propuestas/noticias conciliadas con procedencia; saldos y órdenes no importados. Ver reconciliation.db y CONTINUIDAD/conciliacion.' if (memory.parent/'reconciliation.db').is_file() else 'Sin conciliación registrada en esta base; ver inventario y archivos preservados'),
            'databases':[p.name for p in sorted(memory.parent.glob('*.db'))]}

def render_status(info):
    safe = html.escape(json.dumps(info, ensure_ascii=False, indent=2))
    capture=info.get('btc_capture',{})
    label={'FRESH':'Observaciones recientes','STALE':'Datos caducados: falta actualizar la captura','BLOCKED':'Captura bloqueada: revisar conexión o datos','CATCHING_UP':'Recuperando observaciones pendientes','EMPTY':'Todavía no hay observaciones'}.get(capture.get('status'),'Estado no disponible')
    capture_summary=f'<h2>Captura BTC / USDT</h2><p>{html.escape(label)}. Solo observación; no habilita operaciones.</p>'
    return f'''<!doctype html><html lang="es"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MRFRESHlab · Estado del servicio</title>
<style>body{{background:#101e23;color:#e6f1f0;font:16px system-ui;max-width:1000px;margin:32px auto;padding:16px}}a{{color:#7ae4cf}}pre{{white-space:pre-wrap;overflow-wrap:anywhere;background:#182d34;padding:20px;border-radius:12px}}p{{line-height:1.6}}</style>
<a href="/">← Oficina</a><h1>Estado del servicio · v{html.escape(info['version'])}</h1>
<p>PAPER_ONLY · Sin operaciones reales ni datos actuales conectados.</p>
<p>Esta entrega usa su propia copia de datos. Los servicios anteriores siguen separados.
La cola de investigación está pausada en el arranque estándar; habilitar trabajadores requiere el lanzador con --workers.</p>
{capture_summary}<pre>{safe}</pre></html>'''
