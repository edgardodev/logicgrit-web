"""Transfer generated web security headers to nginx (not hosting-specific files)."""
import json
from pathlib import Path
root = Path(__file__).resolve().parents[1]
headers = json.loads((root / 'dist/release/vercel.json').read_text())['headers'][0]['headers']
lines = ['server {', '  listen 80;', '  server_name _;', '  server_tokens off;', '  root /usr/share/nginx/html;', '  index index.html;']
for header in headers:
    key, value = header['key'], header['value']
    if any(ch in value for ch in ('\n', '\r', '"', '\\', '$')):
        raise ValueError('Unsafe generated header')
    lines.append(f'  add_header {key} "{value}" always;')
lines.extend(['  location = /healthz { access_log off; return 200 "ok"; }',
              '  location /api/ { return 404; }',
              '  location / { try_files $uri $uri/ =404; }', '}'])
(root / 'dist/logicgrit-nginx.conf').write_text('\n'.join(lines)+'\n')
