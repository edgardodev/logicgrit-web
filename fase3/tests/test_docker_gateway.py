import io
import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(HERE))
sys.path.insert(0,str(HERE.parent/'deploy'))
from gateway import Gateway
from wsgi import public

class ContainerIngress(unittest.TestCase):
    def test_separated_configurations(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)/'db.sqlite'
            with self.assertRaises(ValueError): Gateway(path,['https://logicgrit.test'],mode='queue')
            with self.assertRaises(ValueError): Gateway(path,['http://logicgrit.test'],mode='queue',challenge_secret='a'*32)
            with self.assertRaises(ValueError): Gateway(path,['https://logicgrit.test'],mode='queue',challenge_secret='a'*32,storage_key='b'*32)
            self.assertFalse(Gateway(path,['https://logicgrit.test'],mode='queue',challenge_secret='a'*32).trial)
            with self.assertRaises(ValueError): Gateway(path,mode='worker')
            self.assertFalse(Gateway(path,mode='worker',storage_key='b'*32).trial)

    def test_challenge_hostname_action_and_token(self):
        from gateway import verify_turnstile
        import json
        with patch('gateway.build_opener') as opener:
            response=opener.return_value.open.return_value.__enter__.return_value
            for payload,expected in [
                ({'success':True,'hostname':'logicgrit.com','action':'contact'},True),
                ({'success':True,'hostname':'other.com','action':'contact'},False),
                ({'success':True,'hostname':'logicgrit.com','action':'other'},False),
                ({'success':False},False)
            ]:
                response.read.return_value=json.dumps(payload).encode()
                self.assertEqual(verify_turnstile('token','secret','203.0.113.7','logicgrit.com'),expected)
            count=opener.call_count
            self.assertFalse(verify_turnstile('x'*2049,'secret','','logicgrit.com'))
            self.assertEqual(opener.call_count,count)
    def test_only_configured_proxy_can_supply_client_ip(self):
        env={'REQUEST_METHOD':'POST','REMOTE_ADDR':'172.31.10.2','HTTP_X_LG_CLIENT_IP':'203.0.113.7','wsgi.input':io.BytesIO()}
        with patch.dict(os.environ,{'LG_TRUSTED_PROXY_IP':'172.31.10.3'}), patch('wsgi.application') as app:
            statuses=[]
            public(env,lambda status,headers:statuses.append(status))
            self.assertTrue(statuses[0].startswith('403')); app.assert_not_called()
        with patch.dict(os.environ,{'LG_TRUSTED_PROXY_IP':'172.31.10.2'}), patch('wsgi.application') as app:
            public(env,lambda *_:None)
            self.assertEqual(app.call_args.args[0]['REMOTE_ADDR'],'203.0.113.7')
