"""Build two isolated static bundles, without writing to the original public site."""
from base64 import b64encode
from hashlib import sha256
from html import escape
import json
import os
from pathlib import Path
import re
import sys

from pages import PAGES, route
import form

ROOT = Path(__file__).resolve().parents[1]
SOURCE = ROOT / 'prototipo'
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(SOURCE))
import automation, build, contacto, lab, orbita, services
from illustrations import scene

ORIGIN = 'https://logicgrit.com'
LANGS = ('es', 'en')
LEGAL = ('politica-de-privacidad', 'eliminacion-de-datos')


def put(directory, name, value):
    file = directory / name.lstrip('/')
    file.parent.mkdir(parents=True, exist_ok=True)
    file.write_bytes(value if isinstance(value, bytes) else value.encode())


def bundle(out, ext, detail):
    names = ['main', 'automation', 'services', 'contacto']
    if not detail:
        names += ['orbita', 'lab']
    paths = [SOURCE / f'{item}.{ext}' for item in names if not (ext == 'js' and item == 'contacto')]
    paths.append(HERE / ('inquiry.js' if ext == 'js' else 'detail.css'))
    data = '\n'.join(p.read_text() for p in paths if p.is_file())
    name = '/assets/site-' + sha256(data.encode()).hexdigest()[:12] + '.' + ext
    put(out, name, data)
    return name


def policy(hashes, trial):
    cf = ' https://challenges.cloudflare.com' if form.site_key(trial) else ''
    frames = cf.strip() or "'none'"
    return ("default-src 'self'; base-uri 'none'; object-src 'none'; script-src 'self' "
            + ' '.join(hashes) + cf + "; style-src 'self'; img-src 'self' data:; font-src 'self'; "
              "connect-src 'self'" + cf + "; form-action 'self'; frame-src " + frames)


def headers(hashes, trial):
    values = {
        'Content-Security-Policy': policy(hashes, trial) + "; frame-ancestors 'none'",
        'X-Content-Type-Options': 'nosniff', 'X-Frame-Options': 'DENY',
        'Cross-Origin-Opener-Policy': 'same-origin-allow-popups',
        'Referrer-Policy': 'strict-origin-when-cross-origin',
        'Permissions-Policy': 'camera=(), microphone=(), geolocation=(), payment=(), usb=()',
    }
    if trial:
        values.update({'X-Robots-Tag': 'noindex, nofollow', 'Cache-Control': 'no-store'})
    else:
        values['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
    return values


def seo(lang, key, trial, resources, hashes):
    en = lang == 'en'
    if key:
        item = PAGES[key][int(en)]
        title, desc = item.title, item.description
    else:
        title = 'Custom software, web design and automation' if en else 'Software a medida, diseño web y automatización'
        desc = ('Custom software development, premium websites and online stores. Automate email, sales and operations with n8n and AI. Connect your CRM and business tools.'
                if en else 'Desarrollo de software a medida, páginas web premium y tiendas online. Automatizamos ventas, correos y operaciones con n8n e IA e integramos tu CRM.')
    url = ORIGIN + route(key, lang)
    image = ORIGIN + '/assets/logicgrit-logo.png'
    org = {'@type':'Organization', '@id':ORIGIN+'/#organization', 'name':'LogicGrit',
           'url':ORIGIN+'/', 'logo':image, 'legalName':'Edgardo Luis Florez Otero'}
    entity = {'@type':'Service','name':title, 'serviceType':title, 'provider':{'@id':org['@id']}} if key else {
        '@type':'WebSite','name':'LogicGrit','publisher':{'@id':org['@id']},'inLanguage':lang}
    entity.update({'url':url,'description':desc})
    graph = [org, entity]
    if not key:
        offers = []
        for service_key, pair in PAGES.items():
            page = pair[int(en)]
            service_url = ORIGIN + route(service_key,lang)
            offers.append({'@type':'Offer', 'itemOffered':{
                '@type':'Service', 'name':page.title, 'serviceType':page.title,
                'url':service_url, 'description':page.description,
                'provider':{'@id':org['@id']}}})
        org['hasOfferCatalog'] = {
            '@type':'OfferCatalog',
            'name':'LogicGrit services' if en else 'Servicios de LogicGrit',
            'itemListElement':offers}
    ld = json.dumps({'@context':'https://schema.org','@graph':graph},ensure_ascii=False,
                    separators=(',', ':')).replace('<',r'\u003c')
    token = "'sha256-" + b64encode(sha256(ld.encode()).digest()).decode() + "'"
    hashes.append(token)
    title = escape(title + ' | LogicGrit')
    desc = escape(desc)
    alternate = '\n'.join(f'<link rel="alternate" hreflang="{code}" href="{ORIGIN}{route(key,locale)}">'
                           for code,locale in [('es','es'),('en','en'),('x-default','en')])
    verification = ''
    if not trial and not key:
        for env, name in [('GOOGLE_SITE_VERIFICATION','google-site-verification'), ('BING_SITE_VERIFICATION','msvalidate.01')]:
            value = os.getenv(env, '')
            if value:
                if not re.fullmatch(r'[A-Za-z0-9_-]{5,256}', value):
                    raise ValueError(env)
                verification += f'<meta name="{name}" content="{value}">'
    challenge_script = ('<script src="https://challenges.cloudflare.com/turnstile/v0/api.js" async defer></script>'
                        if form.site_key(trial) else '')
    return f'''<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="theme-color" content="#03111f">
<meta name="robots" content="{'noindex, nofollow' if trial else 'index, follow, max-image-preview:large'}">
<meta http-equiv="Content-Security-Policy" content="{policy([token], trial)}">
<title>{title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{url}">
{alternate}
<meta property="og:site_name" content="LogicGrit">
<meta property="og:type" content="website">
<meta property="og:locale" content="{'en_US' if en else 'es_CO'}">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{image}">
<meta property="og:image:alt" content="LogicGrit">
<meta name="twitter:card" content="summary">
{verification}
<link rel="icon" href="/assets/logicgrit-symbol.webp">
<link rel="stylesheet" href="{resources['css']}">
<script type="application/ld+json">{ld}</script>
{challenge_script}
<script src="{resources['js']}" defer></script></head>'''


def detail(lang, key, t):
    en = lang == 'en'
    item = PAGES[key][int(en)]
    related = {'software':'web','automation':'n8n','n8n':'automation','web':'crm',
               'ai':'automation','crm':'n8n','support':'software','agency':'software'}[key]
    graphic = 'automation' if key == 'n8n' else key
    demo = 'supplier-email' if key == 'n8n' else services.SERVICES[graphic][0]
    action = (f'<a class="lg-action outline" href="/{lang}/#demo-{demo}">{t("Ver cómo funciona","See how it works")}</a>'
              if demo else '')
    steps = ''.join(f'<li><span>0{i}</span><h3>{heading}</h3><p>{text}</p></li>'
                    for i,(heading,text) in enumerate(item.steps,1))
    return f'''<main id="principal">
  <section class="lg-hero detail-intro">
    <div class="wrap">
      <div><a class="eyeline" href="/{lang}/#servicios">{t('Servicios','Services')}</a>
      <h1>{item.title}</h1><p>{item.problem}</p>
      <div class="lg-buttons"><a class="lg-action solid" href="#contacto">{t('Hablemos del proyecto','Discuss your project')} <span class="lg-arrow" aria-hidden="true"></span></a>{action}</div></div>
      <div class="svc-visual" data-motion aria-hidden="true">{scene(graphic,lang)}</div>
    </div>
  </section>
  <section id="proceso" class="wrap detail-process">
    <div class="eyeline">{t('Cómo funciona','How it works')}</div>
    <h2>{item.headline}</h2>
    <ol>{steps}</ol>
    <div class="questions"><h2>{t('Antes de empezar','Before you start')}</h2>
      <div><h3>{item.question}</h3><p>{item.answer}</p>
      <a href="{route(related,lang)}">{PAGES[related][int(en)].title} {automation.icon('arrow')}</a></div>
    </div>
  </section>
</main>'''


def render(lang, key, trial, assets, hashes):
    def t(es, en):
        return es if lang == 'es' else en
    routes = {code:route(key, code) for code in LANGS}
    home = f'/{lang}/' if key else ''
    if key:
        body = detail(lang, key, t)
    else:
        links = {k:route(k,lang) for k in PAGES}
        parts = {'orbita':orbita.render(lang), 'automation':automation.render(lang),
                 'lab':lab.render(lang), 'services':services.render(lang, links)}
        body = build.homepage(t, parts)
        # Preserve deep links used by the original single-page site.
        for old, new in [('soluciones','servicios'),('software','service-software'),
                         ('industrias','lab'),('flujo','automatizacion')]:
            tag = 'article' if old == 'software' else 'section'
            body = re.sub(r'(<'+tag+r' [^>]*id="'+new+r'"[^>]*>)', r'\1<span class="old-anchor" id="'+old+r'"></span>', body, count=1)
    contact = contacto.render(lang, form.render(lang,trial,key or 'advice'))
    html = (seo(lang,key,trial,assets,hashes)+'\n<body id="inicio"><span id="top"></span>\n'
            +build.header(lang,t,routes,home,'/')+body+contact+'</body></html>')
    return html.replace('../assets/', '/assets/').replace('../politica-de-privacidad/', '/politica-de-privacidad/').replace('../eliminacion-de-datos/', '/eliminacion-de-datos/')


def build_site(trial):
    out = ROOT / 'dist' / ('preview' if trial else 'release')
    out.mkdir(parents=True, exist_ok=True)
    for old in (out/'assets').glob('site-*.*'):
        if re.fullmatch('site-[a-f0-9]{12}[.](css|js)',old.name):
            old.unlink()
    for path in ('assets/logicgrit-logo.png','assets/logicgrit-mark.png','styles/legal.css','styles/styles.css',
                 *(f'{name}/index.html' for name in LEGAL)):
        put(out,path,(ROOT/path).read_bytes())
    for file in (SOURCE/'assets').glob('logicgrit-*.webp'):
        put(out,'assets/'+file.name,file.read_bytes())
    resources = {kind: {ext:bundle(out,ext,kind) for ext in ('css','js')} for kind in (False,True)}
    hashes, urls = [], []
    for key in (None, *PAGES):
        for lang in LANGS:
            html = render(lang,key,trial,resources[bool(key)],hashes)
            path = route(key,lang)
            urls.append(path)
            put(out,path+'index.html',html)
            if not key and lang=='es':
                put(out,'index.html',html)
    urls.extend('/'+name+'/' for name in LEGAL)
    xml = ''.join(f'  <url><loc>{ORIGIN}{path}</loc></url>\n' for path in urls)
    put(out,'sitemap.xml','<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+xml+'</urlset>\n')
    put(out,'robots.txt','User-agent: *\n'+('Disallow: /\n' if trial else 'Allow: /\nDisallow: /api/\nSitemap: '+ORIGIN+'/sitemap.xml\n'))
    security = headers(hashes,trial)
    put(out, '_headers','/*\n'+''.join(f'  {k}: {v}\n' for k,v in security.items())+
        ('' if trial else '/assets/site-*\n  Cache-Control: public, max-age=31536000, immutable\n'))
    put(out, 'vercel.json',json.dumps({'headers':[{'source':'/(.*)','headers':[
        {'key':k,'value':v} for k,v in security.items()]}]},indent=2))
    print(out, len(urls), 'canonical URLs')


if __name__ == '__main__':
    for test in (True, False):
        build_site(test)
