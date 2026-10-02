import hashlib,json,sqlite3,tempfile,unittest
from contextlib import contextmanager
from pathlib import Path
from conciliar import reconcile
from operacion import InstanceLock

@contextmanager
def database(path):
    db=sqlite3.connect(path)
    try:
        with db:yield db
    finally:db.close()

def create(root):
    (root/'data').mkdir(parents=True)
    for file,tables in [('research_desk.db',['proposals']),('news_context.db',['headlines','feed_status'])]:
        with database(root/'data'/file) as db:
            for table in tables:db.execute(f'CREATE TABLE {table}({"source" if table=="feed_status" else "id"} TEXT PRIMARY KEY,payload TEXT)')
def insert(root,file,table,identity,value):
    with database(root/'data'/file) as db:db.execute(f'INSERT INTO {table} VALUES(?,?)',(identity,json.dumps(value)))
class ReconciliationTests(unittest.TestCase):
    def test_repeat_variants_and_no_settings_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'old',Path(tmp)/'new';create(a);create(b)
            insert(a,'research_desk.db','proposals','p',{'id':'p','state':'NEEDS_REVIEW','reviewed':False})
            url='https://example.com/story';key=hashlib.sha256(url.encode()).hexdigest()
            insert(a,'news_context.db','headlines',key,{'id':key,'url':url,'title':'old'})
            insert(b,'news_context.db','headlines',key,{'id':key,'url':url,'title':'new'})
            insert(a,'news_context.db','feed_status','RSS',{'ok':True})
            r=reconcile(b,[a]);self.assertEqual(r['counts']['inserted_proposals'],1)
            self.assertEqual(reconcile(b,[a])['counts']['new_provenance'],0)
            with database(b/'data/news_context.db') as db:
                self.assertEqual(json.loads(db.execute('SELECT payload FROM headlines').fetchone()[0])['title'],'new')
                self.assertEqual(db.execute('SELECT count(*) FROM feed_status').fetchone()[0],0)
            with database(b/'data/reconciliation.db') as db:self.assertEqual(db.execute('SELECT count(*) FROM observations').fetchone()[0],3)

    def test_linked_and_approved_states_archived_not_activated(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'old',Path(tmp)/'new';create(a);create(b)
            insert(a,'research_desk.db','proposals','p',{'id':'p','state':'PAPER_QUEUED','job_id':'j'})
            self.assertEqual(reconcile(b,[a])['counts']['deferred'],1)
            with database(b/'data/research_desk.db') as db:self.assertEqual(db.execute('SELECT count(*) FROM proposals').fetchone()[0],0)

    def test_rollback_across_targets_on_write_failure(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'old',Path(tmp)/'new';create(a);create(b)
            insert(a,'research_desk.db','proposals','p',{'id':'p','state':'INBOX'})
            with database(b/'data/research_desk.db') as db:db.execute("CREATE TRIGGER veto BEFORE INSERT ON proposals BEGIN SELECT RAISE(ABORT,'test failure'); END")
            url='https://example.com/story';key=hashlib.sha256(url.encode()).hexdigest()
            insert(a,'news_context.db','headlines',key,{'id':key,'url':url})
            with self.assertRaises(sqlite3.IntegrityError):reconcile(b,[a])
            with database(b/'data/news_context.db') as db:self.assertEqual(db.execute('SELECT count(*) FROM headlines').fetchone()[0],0)
            with database(b/'data/reconciliation.db') as db:self.assertEqual(db.execute('SELECT count(*) FROM observations').fetchone()[0],0)

    def test_active_destination_and_invalid_payload_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            a,b=Path(tmp)/'old',Path(tmp)/'new';create(a);create(b)
            with InstanceLock(b):
                with self.assertRaises(RuntimeError):reconcile(b,[a])
            insert(a,'research_desk.db','proposals','p',{'id':'wrong','state':'INBOX'})
            with self.assertRaises(ValueError):reconcile(b,[a])
            with database(b/'data/research_desk.db') as db:self.assertEqual(db.execute('SELECT count(*) FROM proposals').fetchone()[0],0)
