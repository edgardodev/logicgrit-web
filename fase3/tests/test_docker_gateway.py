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
    def test_internal_http_is_exact_opt_in(self):
        with tempfile.TemporaryDirectory() as directory:
            args=(Path(directory)/'db.sqlite',['https://logicgrit.test'])
            keys=dict(mode='n8n',secret='a'*32,storage_key='b'*32)
            url='http://n8n:5678/webhook/logicgrit-intake-v1'
            with self.assertRaises(ValueError): Gateway(*args,webhook=url,**keys)
            self.assertFalse(Gateway(*args,webhook=url,allow_internal_webhook=True,**keys).trial)
            for bad in ('http://example.com/webhook/logicgrit-intake-v1','http://n8n:5678/other','http://n8n:5678/webhook/logicgrit-intake-v1?x=1'):
                with self.assertRaises(ValueError):
                    Gateway(*args,webhook=bad,allow_internal_webhook=True,**keys)
    def test_only_configured_proxy_can_supply_client_ip(self):
        env={'REQUEST_METHOD':'POST','REMOTE_ADDR':'172.31.10.2','HTTP_X_LG_CLIENT_IP':'203.0.113.7','wsgi.input':io.BytesIO()}
        with patch.dict(os.environ,{'LG_TRUSTED_PROXY_IP':'172.31.10.3'}), patch('wsgi.application') as app:
            statuses=[]
            public(env,lambda status,headers:statuses.append(status))
            self.assertTrue(statuses[0].startswith('403')); app.assert_not_called()
        with patch.dict(os.environ,{'LG_TRUSTED_PROXY_IP':'172.31.10.2'}), patch('wsgi.application') as app:
            public(env,lambda *_:None)
            self.assertEqual(app.call_args.args[0]['REMOTE_ADDR'],'203.0.113.7')
