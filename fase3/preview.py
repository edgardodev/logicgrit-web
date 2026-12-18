"""Private development only. Hosts the trial build and an isolated local receiver."""
import gzip
import json
import mimetypes
import os
from pathlib import Path
from socketserver import ThreadingMixIn
from wsgiref.simple_server import make_server, WSGIServer, WSGIRequestHandler
from gateway import Gateway, serve

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / 'dist' / 'preview'


class Quiet(WSGIRequestHandler):
    def log_message(self, *args):
        pass


class Server(ThreadingMixIn, WSGIServer):
    daemon_threads = True


def preview(receiver, downloads=None):
    config = json.loads((SITE / 'vercel.json').read_text())
    headers = [(v['key'], v['value']) for v in config['headers'][0]['headers']]

    def app(env, start):
        route = env['PATH_INFO']
        if route == '/api/requests':
            return serve(receiver.accept, env, start)
        root = SITE
        name = route.lstrip('/')
        extra = []
        if downloads and route.startswith('/entrega/') and '/' not in route[9:]:
            root = downloads
            name = route[9:]
            if name == 'Informe-LogicGrit.pdf' or name.endswith(('.zip','.html','.md')):
                extra.append(('Content-Disposition',f'attachment; filename="{name}"'))
        path = (root/name).resolve()
        if root == SITE and path.is_dir() and path.is_relative_to(root):
            if not route.endswith('/'):
                start('308 Permanent Redirect',headers+[('Location','/'+name+'/')])
                return [b'']
            path = path / 'index.html'
        suffixes = {'.html','.css','.js','.webp','.png','.xml','.txt'} if root == SITE else {
            '.pdf','.zip','.jpg','.png','.html','.md','.txt','.mp4'}
        if (not path.is_relative_to(root) or not path.is_file() or path.suffix not in suffixes
                or env['REQUEST_METHOD'] not in ('GET','HEAD')):
            start('404 Not Found', headers+[('Content-Type','text/plain')])
            return [b'Not Found']
        content = path.read_bytes()
        mime = mimetypes.guess_type(path.name)[0] or 'application/octet-stream'
        if path.suffix in ('.html','.css','.js','.xml','.txt'):
            mime += '; charset=utf-8'
            extra.append(('Vary','Accept-Encoding'))
            if 'gzip' in env.get('HTTP_ACCEPT_ENCODING',''):
                content = gzip.compress(content, compresslevel=5)
                extra.append(('Content-Encoding','gzip'))
        start('200 OK',headers+extra+[('Content-Type',mime),('Content-Length',str(len(content)))])
        return [b''] if env['REQUEST_METHOD']=='HEAD' else [content]
    return app


if __name__ == '__main__':
    os.umask(0o077)
    port = int(os.getenv('PORT','3000'))
    folder = ROOT / 'var'
    folder.mkdir(exist_ok=True)
    origins = [f'http://{name}:{port}' for name in ('localhost','127.0.0.1')]
    if os.getenv('PREVIEW_ORIGIN'):
        origins.append(os.environ['PREVIEW_ORIGIN'].rstrip('/'))
    receiver = Gateway(folder/f'trial-{port}.sqlite',origins)
    folder = os.getenv('REVIEW_FILES')
    with make_server(os.getenv('BIND','127.0.0.1'), port, preview(receiver,Path(folder) if folder else None),
                     server_class=Server,handler_class=Quiet) as server:
        print('Local review · test data only',port,flush=True)
        server.serve_forever()
