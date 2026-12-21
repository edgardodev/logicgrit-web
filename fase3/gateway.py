"""Public intake and separate private storage WSGI applications."""
from functools import lru_cache
from http import HTTPStatus
import json
import os
from pathlib import Path
import secrets
from urllib.parse import urlsplit
from urllib.request import Request, build_opener, HTTPRedirectHandler

from contract import Invalid, validate
from storage import Store, Conflict

MAX_BODY = 24576


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def post_webhook(url, key, lead):
    request = Request(url, data=json.dumps(lead).encode(), headers={
        'Content-Type': 'application/json', 'Authorization': 'Bearer ' + key, 'Idempotency-Key': lead['id']})
    with build_opener(NoRedirect()).open(request, timeout=10) as result:
        if result.status not in (200, 201, 202):
            raise OSError('webhook')


def read_json(env):
    if env.get('CONTENT_TYPE', '').split(';')[0].strip().lower() != 'application/json':
        raise Invalid('invalid')
    length = int(env.get('CONTENT_LENGTH') or 0)
    if not 0 < length <= MAX_BODY:
        raise Invalid('invalid')
    data = json.loads(env['wsgi.input'].read(length).decode('utf-8'))
    if not isinstance(data, dict):
        raise Invalid('invalid')
    return data


class Gateway:
    def __init__(self, db, origins, *, mode='test', webhook='', secret='', storage_key='', allow_internal_webhook=False):
        if mode not in ('test', 'n8n') or not origins:
            raise ValueError('Intake configuration missing')
        self.trial = mode == 'test'
        if not self.trial:
            url = urlsplit(webhook)
            internal_url = allow_internal_webhook and webhook == 'http://n8n:5678/webhook/logicgrit-intake-v1'
            if ((url.scheme != 'https' and not internal_url) or not url.hostname or url.username or url.fragment
                    or min(len(secret), len(storage_key)) < 32 or secret == storage_key
                    or any(not origin.startswith('https://') for origin in origins)):
                raise ValueError('Secure integration configuration required')
        self.store = Store(db)
        self.origins, self.webhook = origins, webhook
        self.secret, self.storage_key = secret, storage_key

    def accept(self, env):
        if env['PATH_INFO'] != '/api/requests':
            return 404, {'error': 'missing'}
        if env.get('HTTP_ORIGIN') not in self.origins:
            return 403, {'error': 'origin'}
        if not self.store.allow('ip:' + env.get('REMOTE_ADDR', ''), 20, 600):
            return 429, {'error': 'limit'}
        data = read_json(env)
        if data.pop('website', None) != '' or data.pop('test', None) is not self.trial:
            raise Invalid('invalid')
        lead = validate(data, self.trial)
        if env.get('HTTP_IDEMPOTENCY_KEY') != lead['id']:
            raise Invalid('invalid')
        ref = self.store.receipt(lead)
        if not ref:
            if not self.store.allow('email:' + lead['email'], 5, 3600):
                return 429, {'error': 'limit'}
            if self.trial:
                # Local substitute for the n8n intake. Test jobs have no outbound worker.
                self.store.record(lead)
            else:
                post_webhook(self.webhook, self.secret, lead)
            # Neither a 2xx nor a webhook response body constitutes a durable receipt.
            ref = self.store.receipt(lead)
        if not ref:
            return 503, {'error': 'unavailable'}
        return 201, {'stored': True, 'test': self.trial, 'id': ref}

    def private(self, env):
        # This app must only be served on the private listener.
        auth = env.get('HTTP_AUTHORIZATION', '')
        if self.trial or not secrets.compare_digest(auth, 'Bearer ' + self.storage_key):
            return 403, {'error': 'denied'}
        data = read_json(env)
        route = env['PATH_INFO']
        if route == '/store':
            return 201, {'stored': True, 'id': self.store.record(validate(data, False))}
        if route == '/claim' and data.get('channel') in ('crm', 'mail'):
            return 200, self.store.claim(data['channel'])
        if route == '/finish' and data.get('result') in ('done', 'retry', 'failed'):
            return 200, self.store.finish(data.get('lease'), data['result'])
        raise Invalid('invalid')


def serve(handler, env, start):
    try:
        if env['REQUEST_METHOD'] != 'POST':
            status, obj = 405, {'error': 'method'}
        else:
            status, obj = handler(env)
    except Conflict:
        status, obj = 409, {'error': 'conflict'}
    except Invalid as error:
        status, obj = 422, {'error': str(error)}
    except (ValueError, UnicodeError, RecursionError):
        status, obj = 400, {'error': 'invalid'}
    except Exception:
        # Never log payloads, authorization headers or provider responses.
        status, obj = 503, {'error': 'unavailable'}
    body = json.dumps(obj).encode()
    start(f'{status} {HTTPStatus(status).phrase}', [
        ('Content-Type', 'application/json'), ('Content-Length', str(len(body))),
        ('Cache-Control', 'no-store'), ('X-Content-Type-Options', 'nosniff'),
        ('Content-Security-Policy', "default-src 'none'; frame-ancestors 'none'")])
    return [body]


@lru_cache
def configured():
    database = Path(os.environ['LEADS_DB'])
    if not database.is_absolute():
        raise ValueError('Use an absolute path outside the web root')
    return Gateway(database, [os.environ['WEB_ORIGIN']], mode='n8n',
                   webhook=os.environ['N8N_INTAKE_URL'], secret=os.environ['N8N_TOKEN'],
                   storage_key=os.environ['STORAGE_TOKEN'],
                   allow_internal_webhook=os.environ.get('LG_ALLOW_INTERNAL_WEBHOOK') == '1')


def application(env, start):
    return serve(configured().accept, env, start)


def internal(env, start):
    return serve(configured().private, env, start)
