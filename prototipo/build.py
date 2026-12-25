"""Build the isolated bilingual preview. Run python -B build.py here."""
from importlib import import_module
from pathlib import Path
from shutil import copyfile
from PIL import Image

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
LEGAL = ('politica-de-privacidad', 'eliminacion-de-datos')
MODULES = ('orbita', 'automation', 'lab', 'services', 'contacto')


def assets():
    for directory in ('assets', 'styles', *LEGAL, 'es', 'en'):
        (HERE / directory).mkdir(exist_ok=True)
    for file in ('styles/styles.css', 'styles/legal.css', 'assets/logicgrit-logo.png',
                 'assets/logicgrit-mark.png', *(f'{d}/index.html' for d in LEGAL)):
        copyfile(ROOT / file, HERE / file)
    for directory in LEGAL:
        # Offline equivalents retain the approved text. HTTP copies are byte-identical.
        page = (HERE / directory / 'index.html').read_text()
        page = page.replace('href="/"', 'href="../index.html"')
        for route in LEGAL:
            page = page.replace(f'href="/{route}/', f'href="../{route}/offline.html')
        page = page.replace('href="/', 'href="../').replace('src="/', 'src="../')
        (HERE / directory / 'offline.html').write_text(page)
    for source, target, size in [('mark', 'mark', 360), ('logo', 'logo', 128), ('mark', 'symbol', 128)]:
        with Image.open(ROOT / f'assets/logicgrit-{source}.png') as img:
            img.thumbnail((size, size), Image.Resampling.LANCZOS)
            img.save(HERE / f'assets/logicgrit-{target}.webp', quality=91, method=6)


def bundle():
    """Ship just one stylesheet and one script per localized page."""
    for ext in ('css', 'js'):
        blocks = []
        for name in ('main', *MODULES):
            source = HERE / f'{name}.{ext}'
            if source.exists():
                blocks.append(f'/* {source.name} */\n' + source.read_text())
        (HERE / 'assets' / f'preview.{ext}').write_text('\n'.join(blocks))


def head(title, desc, prefix, lang=None):
    name = 'assets/preview' if lang else 'main'
    links = f'<link rel="stylesheet" href="{prefix}{name}.css">'
    scripts = f'<script defer src="{prefix}{name}.js"></script>'
    # Absolute alternates are staged only when a public origin is approved.
    canonical = f'{prefix}{lang}/' if lang else prefix
    page_title = f'{title} | LogicGrit' if lang else title
    return f"""<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="robots" content="noindex, nofollow">
<meta name="theme-color" content="#03111f">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; base-uri 'none'; object-src 'none'; form-action 'none'; connect-src 'none'; img-src 'self' data:">
<title>{page_title}</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{canonical}">
<meta property="og:type" content="website">
<meta property="og:title" content="{page_title}">
<meta property="og:description" content="{desc}">
<link rel="icon" href="{prefix}assets/logicgrit-symbol.webp">
<link rel="alternate" hreflang="es" href="{prefix}es/">
<link rel="alternate" hreflang="en" href="{prefix}en/">
<link rel="alternate" hreflang="x-default" href="{prefix}">
{links}{scripts}</head>"""


def process(t):
    phases = [
        (t("Diagnóstico", "Discovery"), t("Identificamos dónde se frena el trabajo y qué quieres mejorar.", "We pinpoint where work slows down and what you want to improve.")),
        (t("Prioridades", "Priorities"), t("Comparamos el beneficio y el esfuerzo de cada cambio.", "We weigh the benefit of each change against the effort it takes.")),
        (t("Diseño", "Design"), t("Definimos datos, permisos y decisiones que requieren criterio humano.", "We define data, permissions and decisions that need human judgment.")),
        (t("Piloto", "Pilot"), t("Integramos las herramientas y probamos casos reales con tu equipo.", "We connect your tools and test real scenarios with your team.")),
        (t("Medición", "Measurement"), t("Medimos tiempos y errores antes de ampliar el alcance.", "We measure turnaround times and errors before expanding the scope.")),
    ]
    items = ''.join(f'<li><span>0{i}</span><h3>{title}</h3><p>{body}</p></li>'
                    for i, (title, body) in enumerate(phases, 1))
    faq = [
        (t("¿Tengo que cambiar mis herramientas?", "Do I need to replace my tools?"),
         t("Primero revisamos lo que usas. Conectamos las herramientas compatibles y desarrollamos las piezas que hagan falta.", "We review what you use first. We connect compatible tools and build any missing pieces.")),
        (t("¿La automatización reemplaza a mi equipo?", "Will automation replace my team?"),
         t("Automatizamos tareas repetitivas. Tu equipo puede conservar el control de las decisiones sensibles y atender las excepciones.", "We automate repetitive tasks. Your team can keep control of sensitive decisions and handle exceptions.")),
        (t("¿Pueden conectar WhatsApp, CRM, calendarios o ERP?", "Can you connect WhatsApp, CRM, calendars or ERP systems?"),
         t("Sí, cuando las API, los permisos y las políticas del proveedor lo permiten. Evaluamos webhooks e integraciones a medida en cada caso.", "Yes, when provider APIs, permissions and policies allow it. We assess webhooks and custom integrations for each project.")),
        (t("¿Por dónde conviene empezar?", "Where should we start?"),
         t("Elige una tarea frecuente que retrase una decisión o genere errores. Por ejemplo, conciliar pedidos entre tu tienda y el inventario.", "Choose a recurring task that delays decisions or causes errors, such as reconciling orders between your store and inventory system.")),
    ]
    questions = ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q, a in faq)
    return f"""<section id="proceso" class="wrap">
      <div class="eyeline">{t('Proceso', 'Our process')}</div>
      <h2>{t('De la idea al piloto.', 'From idea to pilot.')}</h2>
      <ol>{items}</ol>
      <div class="questions"><h2>{t('Preguntas frecuentes', 'Frequently asked questions')}</h2><div>{questions}</div></div>
    </section>"""


def capabilities(t):
    icons = [
        (t('Software a medida','Custom software'), 'M7 6l-6 6 6 6M17 6l6 6-6 6M14 3l-4 18'),
        (t('Automatización', 'Automation'), 'M2 4h6v6H2zM16 14h6v6h-6zM8 7h8q3 0 3 4m-3-3 3 3 3-3M16 17H8q-3 0-3-4m3 3-3-3-3 3'),
        (t('IA aplicada', 'Applied AI'), 'M5 5h14v14H5zM9 9h6v6H9zM9 2v3m6-3v3M9 19v3m6-3v3M2 9h3m-3 6h3m14-6h3m-3 6h3'),
        (t('Diseño web','Web design'), 'M2 4h20v16H2zM2 9h20M5 6.5h.3m3 0h.3'),
        (t('Integraciones', 'Integrations'), 'M9 8l4-4a5 5 0 017 7l-4 4m-1 1-4 4a5 5 0 01-7-7l4-4m0 7 8-8'),
        (t('Infraestructura', 'Infrastructure'), 'M6 19a5 5 0 010-10 7 7 0 0113 2 4 4 0 010 8Z'),
    ]
    anchors = ('software','automation','ai','web','crm','support')
    return ''.join(f'<li><a href="#service-{key}"><svg aria-hidden="true" viewBox="0 0 24 24"><path d="{path}"/></svg>{label}</a></li>' for key, (label, path) in zip(anchors, icons))


def page(lang, modules):
    def t(es, en):
        return es if lang == 'es' else en

    parts = {name: module.render(lang) for name, module in modules.items()}
    description = t('Desarrollo de software a medida, páginas web premium y automatización empresarial con n8n e inteligencia artificial.',
                    'Custom software development, premium web design and business automation with n8n and AI.')
    title = t('Software a medida, diseño web y automatización', 'Custom software, web design and automation')
    return f"""<!doctype html>
<html lang="{lang}">
{head(title, description, '../', lang=lang)}
<body id="inicio">
{header(lang, t)}
{homepage(t, parts)}
{parts['contacto']}
</body></html>"""


def header(lang, t, routes=None, home='', prefix='../'):
    localized = routes is not None
    routes = routes or {key: f'../{key}/' for key in ('es', 'en')}
    nav = [('automatizacion', t('Automatización', 'Automation')), ('lab', t('Ejemplos', 'Examples')), ('servicios', t('Servicios', 'Services')),
           ('proceso', t('Proceso', 'Process'))]
    links = ''.join(f'<a href="{home}#{anchor}">{label}</a>' for anchor, label in nav)
    links += f'<a class="lg-nav-contact" href="#contacto">{t("Contacto", "Contact")}</a>'
    switch = ''.join(f'<a href="{routes[key]}" data-lang="{key}" lang="{key}" aria-label="{label}" aria-current="{str(key == lang).lower()}">{key.upper()}</a>'
                     for key, label in [('es', 'ES · Español' if localized else 'Español'), ('en', 'EN · English' if localized else 'English')])
    return f"""<a class="lg-skip" href="#principal">{t('Saltar al contenido', 'Skip to content')}</a>
<header class="lg-header">
  <div class="wrap lg-row">
    <a class="lg-brand" href="{home}#inicio"><img src="{prefix}assets/logicgrit-symbol.webp" alt="" width="46" height="46">LogicGrit</a>
    <button type="button" class="lg-toggle" hidden aria-controls="lg-nav" aria-label="{t('Menú', 'Menu')}" aria-expanded="false"><span></span><span></span></button>
    <nav id="lg-nav" aria-label="{t('Principal','Main')}">{links}</nav>
    <div class="lg-actions">
      <div class="lg-lang">{switch}</div>
      <a class="lg-action solid" href="#contacto">{t('Hablemos', 'Let’s talk')} <span aria-hidden="true" class="lg-arrow"></span></a>
    </div>
  </div>
</header>"""


def homepage(t, parts):
    return f"""<main id="principal">
  <section class="lg-hero">
    <div class="wrap lg-stage">
      <div class="lg-copy">
        <div class="eyeline">BUILD SMARTER. SCALE FASTER.</div>
        <h1>{t('Software a medida.<br>Web premium.<br><span>Automatización.</span>', 'Custom software.<br>Premium websites.<br><span>Automation.</span>')}</h1>
        <p>{t('Creamos sistemas que se adaptan a tu negocio, sitios web que reflejan tu marca y automatizaciones que organizan tu trabajo. Conectamos tus clientes, ventas y operaciones en un solo flujo.', 'We build software around your business, websites that reflect your brand and automation that organizes your work. Connect your customers, sales and operations in one flow.')}</p>
        <div class="lg-buttons">
          <a class="lg-action solid" href="#contacto" data-interest="project">{t('Cuéntanos tu proyecto', 'Tell us about your project')} <span aria-hidden="true" class="lg-arrow"></span></a>
          <a class="lg-action outline" href="#lab"><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3L16 10L5 17Z"/></svg>{t('Ver ejemplos', 'See examples')}</a>
        </div>
      </div>
      <div class="orbit-area">{parts['orbita']}</div>
    </div>
  </section>
  <div class="lg-strip"><ul class="wrap">{capabilities(t)}</ul></div>
{parts['automation']}
{parts['lab']}
{parts['services']}
  {process(t)}
</main>"""


if __name__ == '__main__':
    assets()
    bundle()
    modules = {name: import_module(name) for name in MODULES}
    (HERE / "servicios-seo.md").write_text(modules["services"].seo_plan())
    for language in ('es', 'en'):
        (HERE / language / 'index.html').write_text(page(language, modules))
    (HERE / 'index.html').write_text(f"""<!doctype html>
<html lang="en">{head('LogicGrit', 'Select a language · Selecciona un idioma', './')}
<body class="lg-root"><main>
<img src="./assets/logicgrit-symbol.webp" width="62" height="62" alt="LogicGrit">
<h1>LogicGrit</h1>
<a class="lg-action solid" href="./es/" data-lang="es" lang="es">Español</a>
<a class="lg-action outline" href="./en/" data-lang="en">English</a>
</main></body></html>""")
