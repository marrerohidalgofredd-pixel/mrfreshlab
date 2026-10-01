"""Public RSS headlines, fixed sources and explicit freshness. No trade signals."""
import json,sqlite3,threading,hashlib,re
from contextlib import closing
from datetime import datetime,timezone
from email.utils import parsedate_to_datetime
from urllib.request import Request,urlopen
from urllib.parse import urlparse
from xml.etree import ElementTree as ET
FEEDS={'CoinDesk':('https://www.coindesk.com/arc/outboundfeeds/rss/','crypto'),'CNBC':('https://www.cnbc.com/id/100003114/device/rss/rss.html','stocks'),'Federal Reserve':('https://www.federalreserve.gov/feeds/press_all.xml','indices_futures')}
def utc():return datetime.now(timezone.utc)
def parse(raw,source):
    root=ET.fromstring(raw);rows=[]
    for item in root.findall('.//item')[:30]:
        title=(item.findtext('title') or '').strip()[:300];url=(item.findtext('link') or '').strip()
        if not title or urlparse(url).scheme not in ('http','https'):continue
        published=None
        try:published=parsedate_to_datetime(item.findtext('pubDate')).astimezone(timezone.utc).isoformat()
        except (TypeError,ValueError,AttributeError):pass
        words=set(re.findall(r'\b\w+\b',title.lower()));positive=bool(words&{'rally','rallies','gains','gain','surge','surges','rise','rises'});negative=bool(words&{'crash','falls','fall','losses','decline','drops','drop','slump'})
        tone='mixed' if positive and negative else 'positive_words' if positive else 'negative_words' if negative else 'unclassified'
        rows.append({'id':hashlib.sha256(url.encode()).hexdigest(),'title':title,'url':url,'published':published,'source':source,'market':FEEDS[source][1],'tone':tone,'fetched_at':utc().isoformat()})
    return rows
class NewsContext:
    def __init__(self,path):
        self.path=path;self.stop=threading.Event();self.worker=None;self.lock=threading.Lock()
        with closing(sqlite3.connect(path)) as db:db.executescript('CREATE TABLE IF NOT EXISTS headlines(id TEXT PRIMARY KEY,payload TEXT); CREATE TABLE IF NOT EXISTS feed_status(source TEXT PRIMARY KEY,payload TEXT);')
    def refresh(self):
        if not self.lock.acquire(blocking=False):return {'status':'BUSY'}
        try:
            for name,(url,_) in FEEDS.items():
                status={'at':utc().isoformat(),'ok':False}
                try:
                    with urlopen(Request(url,headers={'User-Agent':'MRFRESHlab/0.21 RSS reader'}),timeout=12) as response:raw=response.read(2_000_001)
                    if len(raw)>2_000_000:raise ValueError('Fuente demasiado grande')
                    rows=parse(raw,name)
                    if not rows:raise ValueError('No se encontraron titulares RSS')
                    with closing(sqlite3.connect(self.path,timeout=30)) as db:
                        for row in rows:db.execute('INSERT OR REPLACE INTO headlines VALUES(?,?)',(row['id'],json.dumps(row)))
                        db.commit()
                    status.update(ok=True,count=len(rows))
                except Exception as exc:status['error']=str(exc)[:180]
                with closing(sqlite3.connect(self.path,timeout=30)) as db:db.execute('INSERT OR REPLACE INTO feed_status VALUES(?,?)',(name,json.dumps(status)));db.commit()
            return {'status':'UPDATED'}
        finally:self.lock.release()
    def snapshot(self):
        with closing(sqlite3.connect(self.path)) as db:
            rows=[json.loads(r[0]) for r in db.execute('SELECT payload FROM headlines')];statuses={s:json.loads(p) for s,p in db.execute('SELECT * FROM feed_status')}
        for r in rows:
            try:age=(utc()-datetime.fromisoformat(r['published'])).total_seconds();r['fresh']=0<=age<=72*3600
            except (TypeError,ValueError):r['fresh']=False
        rows.sort(key=lambda r:r['published'] or '',reverse=True)
        return {'headlines':rows[:90],'sources':statuses,'interval_seconds':300,'note':'Consulta cada 5 minutos mientras la oficina está abierta; no streaming garantizado. El tono solo detecta palabras del titular en inglés: no mide sentimiento de mercado ni genera señales. Titulares de más de 72h o sin fecha no se consideran recientes.'}
    def start(self):
        def loop():
            while not self.stop.is_set():
                self.refresh()
                if self.stop.wait(300):break
        self.worker=threading.Thread(target=loop,daemon=True);self.worker.start()
    def close(self):
        self.stop.set()
        if self.worker:self.worker.join()
