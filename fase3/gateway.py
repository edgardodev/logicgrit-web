"""Public intake and separate private storage WSGI applications."""
from functools import lru_cache
from http import HTTPStatus
import json
import os
from pathlib import Path
import secrets
from urllib.parse import urlsplit, urlencode
from urllib.request import Request, build_opener, HTTPRedirectHandler

from contract import Invalid, validate
from storage import Store, Conflict, QueueFull

MAX_BODY = 24576


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def verify_turnstile(token, secret, ip, host):
    if not isinstance(token, str) or not 0 < len(token) <= 2048:
        return False
    body = urlencode({'secret': secret, 'response': token, 'remoteip': ip}).encode()
    req = Request('https://challenges.cloudflare.com/turnstile/v0/siteverify', data=body)
    with build_opener(NoRedirect()).open(req, timeout=5) as response:
        result = json.loads(response.read(8192))
    if 'internal-error' in (result.get('error-codes') or []):
        raise OSError('challenge unavailable')
    return (result.get('success') is True and result.get('hostname') == host
            and result.get('action') == 'contact')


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
    def __init__(self, db, origins=(), *, mode='test', challenge_secret='', storage_key=''):
        if mode not in ('test', 'queue', 'worker'):
            raise ValueError('Intake configuration missing')
        self.trial = mode == 'test'
        self.mode = mode
        if mode == 'worker':
            if len(storage_key) < 32 or challenge_secret or origins:
                raise ValueError('Private configuration required')
        elif not origins or storage_key:
            raise ValueError('Public configuration required')
        if mode == 'queue':
            if len(origins) != 1 or not challenge_secret or len(challenge_secret) < 16:
                raise ValueError('Challenge configuration required')
            url = urlsplit(origins[0])
            if url.scheme != 'https' or not url.hostname or url.netloc != url.hostname or url.path or url.query or url.fragment:
                raise ValueError('Exact HTTPS origin required')
            self.host = url.hostname
        self.store = Store(db)
        self.origins = origins
        self.challenge_secret, self.storage_key = challenge_secret, storage_key

    def accept(self, env):
        if self.mode == 'worker' or env['PATH_INFO'] != '/api/requests':
            return 404, {'error': 'missing'}
        if env.get('HTTP_ORIGIN') not in self.origins:
            return 403, {'error': 'origin'}
        if not self.store.allow('global', 120, 600):
            return 429, {'error': 'limit'}
        if not self.store.allow('ip:' + env.get('REMOTE_ADDR', ''), 20, 600):
            return 429, {'error': 'limit'}
        data = read_json(env)
        if data.pop('website', None) != '' or data.pop('test', None) is not self.trial:
            raise Invalid('invalid')
        token = data.pop('turnstile_token', None)
        lead = validate(data, self.trial)
        if env.get('HTTP_IDEMPOTENCY_KEY') != lead['id']:
            raise Invalid('invalid')
        ref = self.store.receipt(lead)
        if not ref:
            if not self.store.allow('email:' + lead['email'], 5, 3600):
                return 429, {'error': 'limit'}
            if not self.trial and not verify_turnstile(token, self.challenge_secret, env.get('REMOTE_ADDR', ''), self.host):
                return 403, {'error': 'challenge'}
            # Atomic durable write, with no connection to n8n or CRM.
            ref = self.store.record(lead)
        if not ref:
            return 503, {'error': 'unavailable'}
        return 201, {'stored': True, 'test': self.trial, 'id': ref}

    def private(self, env):
        # This app must only be served on the private listener.
        auth = env.get('HTTP_AUTHORIZATION', '')
        if self.mode != 'worker' or not secrets.compare_digest(auth, 'Bearer ' + self.storage_key):
            return 403, {'error': 'denied'}
        data = read_json(env)
        route = env['PATH_INFO']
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
    except QueueFull:
        status, obj = 503, {'error': 'unavailable'}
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


def database_path():
    database = Path(os.environ['LEADS_DB'])
    if not database.is_absolute():
        raise ValueError('Use an absolute path outside the web root')
    return database


@lru_cache
def configured():
    return Gateway(database_path(), [os.environ['WEB_ORIGIN']], mode='queue',
                   challenge_secret=os.environ['TURNSTILE_SECRET'])


@lru_cache
def worker():
    return Gateway(database_path(), mode='worker', storage_key=os.environ['STORAGE_TOKEN'])


def application(env, start):
    return serve(lambda e: configured().accept(e), env, start)


def internal(env, start):
    return serve(lambda e: worker().private(e), env, start)
