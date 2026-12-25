import sqlite3
import io
import json
import secrets
import sys
import tempfile
import unittest
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(HERE))
from contract import validate, Invalid
from gateway import Gateway, serve
from storage import Conflict, Store
from mail import message

ORIGIN = 'https://example.invalid'


def request(app, path, data, **overrides):
    raw = json.dumps(data).encode()
    env = dict(REQUEST_METHOD='POST', HTTP_ORIGIN=ORIGIN, PATH_INFO=path, CONTENT_TYPE='application/json',
               CONTENT_LENGTH=str(len(raw)), HTTP_IDEMPOTENCY_KEY=data.get('id'), **{'wsgi.input':io.BytesIO(raw)})
    response = []
    body = serve(app, {**env,**overrides}, lambda s,h:response.append(int(s[:3])))
    return response[0], json.loads(body[0])


class Intake(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.path = Path(folder.name)/'test.sqlite'
        self.g = Gateway(self.path,[ORIGIN])
        self.db = self.g.store
        self.lead = json.loads((HERE/'integracion/solicitud.json').read_text())

    def submit(self, lead=None, **env):
        return request(self.g.accept, '/api/requests', {**(lead or self.lead),'test':self.g.trial,'website':''}, **env)

    def test_both_languages(self):
        for sample in ['solicitud','request']:
            data = json.loads((HERE/f'integracion/{sample}.json').read_text())
            self.assertEqual(self.submit(data), (201,{'id':data['id'],'stored':True,'test':True}))
            self.assertEqual(Store(self.path).receipt(data), data['id'])
            for kind in ('staff','customer','admin'):
                template = message(kind,data,5)
                self.assertIn(data['id'],template['text'])
                self.assertNotIn(data['goal'],template['text'])

    def test_validation(self):
        for key,value in [('language','de'),('service',[]),('consent',1),('consent',False),
                          ('name',' '),('budget','-1'),('budget','11.234'),('currency',''),('id','not-a-uuid'),
                          ('phone','x'),('company','a\nb'),('email','a@b'),('goal','x'*2001),
                          ('email','a@example.co'),('source',{'path':'/','referrer':'','other':'secret'})]:
            with self.subTest(key=key):
                self.assertEqual(self.submit({**self.lead, key:value})[0],422)
        self.assertIsNone(self.db.receipt(self.lead))

    def test_restrictions(self):
        self.assertEqual(self.submit(REQUEST_METHOD='GET')[0],405)
        self.assertEqual(self.submit(HTTP_ORIGIN='https://other.invalid')[0],403)
        for settings in [dict(CONTENT_TYPE='text/plain'),dict(HTTP_IDEMPOTENCY_KEY=''),
                         dict(CONTENT_LENGTH='26000')]:
            self.assertEqual(self.submit(**settings)[0],422)
        trapped = {**self.lead,'website':'spam','test':True}
        self.assertEqual(request(self.g.accept,'/api/requests',trapped)[0],422)
        self.assertEqual(request(self.g.accept,'/store',self.lead)[0],404)
        self.assertEqual(request(self.g.private,'/store',self.lead)[0],403)
        self.assertIsNone(self.db.receipt(self.lead))

    def test_race_and_duplicate(self):
        with ThreadPoolExecutor(max_workers=6) as pool:
            ids = list(pool.map(self.db.record,[self.lead]*12))
        self.assertEqual(set(ids),{self.lead['id']})
        retry = {**self.lead,'id':str(uuid.uuid4())}
        self.assertEqual(self.db.record(retry),self.lead['id'])
        self.assertEqual(self.db.receipt(retry),self.lead['id'])
        self.assertEqual(self.submit({**self.lead,'goal':'changed'})[0],409)
        self.assertTrue(self.db.claim('crm')['available'])
        self.assertFalse(self.db.claim('crm')['available'])

    def test_limits(self):
        for i in range(5):
            self.assertEqual(self.submit({**self.lead,'id':str(uuid.uuid4()),'goal':str(i)})[0],201)
        self.assertEqual(self.submit()[0],429)
        for i in range(14):
            self.submit(CONTENT_TYPE='text/plain')
        self.assertEqual(self.submit(CONTENT_TYPE='text/plain')[0],429)

    def test_queue_independent_and_challenge(self):
        key = secrets.token_hex(24)
        self.g = Gateway(self.path,[ORIGIN],mode='queue',challenge_secret='s'*32)
        worker = Gateway(self.path,mode='worker',storage_key=key)
        lead = {**self.lead,'turnstile_token':'test-token'}
        with patch('gateway.verify_turnstile',return_value=False):
            self.assertEqual(self.submit(lead)[0],403)
        with patch('gateway.verify_turnstile',side_effect=TimeoutError):
            self.assertEqual(self.submit(lead)[0],503)
        with patch('gateway.verify_turnstile',return_value=True) as verify:
            self.assertEqual(self.submit(lead)[0],201)
            self.assertEqual(self.submit(lead)[0],201)
            self.assertEqual(verify.call_count, 1)
        self.assertEqual(request(worker.private,'/claim',{'channel':'crm'})[0],403)
        self.assertEqual(request(worker.private,'/store',self.lead,HTTP_AUTHORIZATION='Bearer '+key)[0],422)
        status, job = request(worker.private,'/claim',{'channel':'crm'},HTTP_AUTHORIZATION='Bearer '+key)
        self.assertEqual(status,200)
        self.assertTrue(job['available'])
        self.assertNotIn('turnstile_token',job['payload'])
        self.assertEqual(job['payload']['id'],self.lead['id'])
        self.assertFalse(request(worker.private,'/claim',{'channel':'crm'},HTTP_AUTHORIZATION='Bearer '+key)[1]['available'])

    def test_global_bounds_and_queue_full(self):
        with patch('storage.MAX_DAILY',1):
            self.assertEqual(self.submit()[0],201)
            self.assertEqual(self.submit({**self.lead,'id':str(uuid.uuid4()),'goal':'other'})[0],503)
            self.assertEqual(self.submit()[0],201)
        with patch.object(self.db,'allow',wraps=self.db.allow) as allow:
            with self.db.transaction() as db:
                db.execute('DELETE FROM limits')
            for i in range(120):
                self.submit(CONTENT_TYPE='text/plain',REMOTE_ADDR=str(i))
            before = allow.call_count
            self.assertEqual(self.submit(REMOTE_ADDR='new')[0],429)
            self.assertEqual(allow.call_count,before+1)

    def test_db_error_not_success(self):
        with patch.object(self.db,'record',side_effect=OSError('private data')):
            self.assertEqual(self.submit(),(503,{'error':'unavailable'}))
        self.assertIsNone(self.db.receipt(self.lead))

    def drain_notifications(self):
        kinds = set()
        for _ in range(2):
            mail = self.db.claim('mail')
            self.assertEqual(mail['id'], self.lead['id'])
            kinds.add(mail['kind'])
            self.db.finish(mail['lease'], 'done')
        self.assertEqual(kinds, {'staff', 'customer'})
        self.assertFalse(self.db.claim('mail')['available'])

    def test_atomic_jobs(self):
        with self.db.transaction() as db:
            db.execute("""CREATE TRIGGER fail_mail BEFORE INSERT ON jobs
                          WHEN NEW.kind='customer' BEGIN SELECT RAISE(ABORT,'test'); END""")
        self.assertRaises(sqlite3.IntegrityError, self.db.record, self.lead)
        with self.db.transaction() as db:
            for table in ('leads', 'tokens', 'jobs'):
                self.assertEqual(db.execute('SELECT count(*) FROM '+table).fetchone()[0], 0)

    def test_suspend_recover_and_notify(self):
        self.submit()
        job = self.db.claim('crm')
        self.assertEqual(job['payload'], {**self.lead, 'received_at': job['payload']['received_at']})
        self.db.finish(job['lease'],'retry')
        self.assertFalse(self.db.claim('crm')['available'])
        self.drain_notifications()
        with patch('storage.time.time',return_value=job['payload']['received_at']+90):
            recovered = Store(self.path).claim('crm')
            self.assertEqual(recovered['payload'],job['payload'])
            self.db.finish(recovered['lease'],'done')
            self.assertRaises(Conflict,self.db.finish,recovered['lease'],'done')
            self.assertFalse(self.db.claim('mail')['available'])

    def test_permanent_failure_and_recovery(self):
        self.submit()
        self.drain_notifications()
        self.db.finish(self.db.claim('crm')['lease'], 'failed')
        alert = self.db.claim('mail')
        self.assertEqual(alert['kind'], 'admin')
        self.db.finish(alert['lease'], 'done')
        with self.db.transaction() as db:
            db.execute("UPDATE jobs SET status='queued',due=0,attempts=0 WHERE kind='crm'")
        self.db.finish(self.db.claim('crm')['lease'], 'done')
        self.submit()
        self.assertFalse(self.db.claim('mail')['available'])

    def test_crash_and_expired_leases(self):
        with patch('storage.time.time') as now:
            now.return_value = 1000
            self.submit()
            self.drain_notifications()
            for i in range(5):
                job = self.db.claim('crm')
                self.assertTrue(job['available'])
                now.return_value += 200
                self.assertRaises(Conflict,self.db.finish,job['lease'],'done')
            self.assertFalse(self.db.claim('crm')['available'])
            self.assertEqual(self.db.claim('mail')['kind'],'admin')

    def test_failed_sync_alert(self):
        with patch('storage.time.time') as now:
            now.return_value = 100
            self.submit()
            self.drain_notifications()
            for delay in [60,300,1800,7200,0]:
                job = self.db.claim('crm')
                self.db.finish(job['lease'],'retry')
                self.assertFalse(self.db.claim('crm')['available'])
                now.return_value += delay
            self.assertEqual(self.db.claim('mail')['kind'],'admin')
            self.assertFalse(self.db.claim('mail')['available'])
            self.assertEqual(self.db.receipt(self.lead),self.lead['id'])

    def test_configuration(self):
        self.assertRaises(ValueError,Gateway,self.path,[ORIGIN],mode='queue')
        for file in (HERE/'integracion').glob('0*.json'):
            flow=json.loads(file.read_text())
            self.assertFalse(flow['active'])
            if file.name == '02-crm.json':
                params = next(n['parameters'] for n in flow['nodes'] if n['name']=='Entregar')
                self.assertEqual(params['method'], 'POST')
                self.assertEqual(params['url'], '={{ $vars.LG_CRM_URL }}/api/v1/integrations/prospects')
                self.assertEqual(params['genericAuthType'], 'httpBearerAuth')
                self.assertEqual(params['jsonBody'], '={{ $json.payload }}')
            names={node['name'] for node in flow['nodes']}
            for key,links in flow['connections'].items():
                self.assertIn(key,names)
                for output in links['main']:
                    for edge in output:
                        self.assertIn(edge['node'],names)
