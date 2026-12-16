"""Build a single, self-contained copy for local review from a browser."""
import re,hashlib,base64
from pathlib import Path
import argparse

parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument('output', type=Path, help='Directory for LogicGrit.html')
out = parser.parse_args().output
out.mkdir(parents=True, exist_ok=True)
P = Path(__file__).resolve().parent

def b64(data):
 return base64.b64encode(data).decode()
def digest(text):
 return "'sha256-"+b64(hashlib.sha256(text.encode()).digest())+"'"
def inline(m):
 path=m[1].replace('logicgrit-mark.png','logicgrit-mark.webp')
 return 'data:image/webp;base64,'+b64((P/'assets'/path).read_bytes())
pages=[]
for name in ['es','en','politica-de-privacidad','eliminacion-de-datos']:
 text=(P/name/('index.html' if name in ('es','en') else 'offline.html')).read_text()
 body=re.search('<body[^>]*>(.+)</body>',text,re.S)[1]
 body=re.sub('<source [^>]*>','',body)
 body=re.sub(r'\.\./assets/([\w.-]+\.(?:png|webp))',inline,body)
 body=re.sub(r'href="\.\./([\w-]+)/(?:offline.html)?"',r'href="?view=\1"',body)
 body=body.replace('href="../index.html"','href="?view=home"')
 pages.append(f'<template id="page-{name}">{body}</template>')
css=(P/'assets/preview.css').read_text()
legal=(P/'styles/styles.css').read_text()+'\n'+(P/'styles/legal.css').read_text()
boot="""(() => {
 const view = new URLSearchParams(location.search).get('view');
 let lang = /^es(-|$)/i.test(navigator.language) ? 'es' : 'en';
 try {
  const stored = localStorage.getItem('logicgrit-language');
  if(['en','es'].includes(stored)) lang = stored;
 } catch {}
 const target = ['es','en','politica-de-privacidad','eliminacion-de-datos'].includes(view) ? view : lang;
 const doc = document.getElementById('page-'+target);
 const isLegal = !['es','en'].includes(target);
 document.getElementById(isLegal?'normal':'legal').remove();
 document.getElementById(isLegal?'legal':'normal').media='all';
 document.documentElement.lang=isLegal ? 'es' : target;
 document.body.replaceChildren(doc.content.cloneNode(true));
 if (isLegal) return;
 document.body.id='inicio';
"""
js=boot+(P/'assets/preview.js').read_text()+"\n})();"
doc=f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex,nofollow">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src {digest(css)} {digest(legal)}; script-src {digest(js)}; form-action 'none'; base-uri 'none'">
<title>LogicGrit · Software</title>
<style id="normal" media="not all">{css}</style>
<style id="legal" media="not all">{legal}</style>
</head><body><noscript>Esta copia portátil requiere JavaScript. Las versiones del ZIP también incluyen contenido sin JavaScript. / Enable JavaScript for the portable edition.</noscript>
{''.join(pages)}
<script>{js}</script></body></html>'''
(out/'LogicGrit.html').write_text(doc)
