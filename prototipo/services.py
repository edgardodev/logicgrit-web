"""Bilingual service catalog and route plan. Only existing anchors are linked."""
from dataclasses import dataclass

from automation import icon
from illustrations import scene


@dataclass(frozen=True)
class Service:
    slug: str
    title: str
    problem: str
    solution: str
    benefit: str


# Each pair shares a stable ID across the navigation, inquiry form and demos.
SERVICES = {
    'software': ('software',
        Service('software-a-medida', 'Desarrollo de software a medida',
                'Cada negocio trabaja de una manera distinta. Tu software debe adaptarse a ti, no al revés.',
                'Desarrollamos aplicaciones, sistemas de gestión, portales y plataformas empresariales desde la idea hasta su puesta en marcha.',
                'Organiza tu operación, centraliza la información y añade nuevas funciones cuando crezca tu negocio.'),
        Service('custom-software-development', 'Custom software development',
                'Every business works differently. Your software should adapt to you, not the other way around.',
                'We develop custom applications, management systems, portals and business platforms from idea to launch.',
                'Organize operations, centralize information and add new features as your business grows.')),
    'automation': ('sales',
        Service('automatizacion-empresarial-n8n', 'Automatización empresarial con n8n',
                '¿Se acumulan correos de clientes, proveedores y facturas sin asignar?',
                'Conectamos tus herramientas para clasificar mensajes, guardar documentos, registrar prospectos y enviar alertas al equipo adecuado.',
                'Menos trabajo manual, documentos organizados y seguimiento oportuno.'),
        Service('business-process-automation-n8n', 'Business automation with n8n',
                'Are customer inquiries, supplier emails and invoices piling up without an owner?',
                'We connect your tools to classify emails, save documents, capture leads and notify the right team.',
                'Less manual work, organized documents and timely follow-up.')),
    'ai': ('documents',
        Service('inteligencia-artificial-empresas', 'Inteligencia artificial aplicada',
                'Comparar facturas con órdenes de compra ocupa horas de revisión.',
                'Usamos IA para leer cada documento y señalar cantidades que no coinciden.',
                'Tu equipo revisa las diferencias antes de autorizar el pago.'),
        Service('ai-document-processing', 'Applied AI for business',
                'Matching invoices to purchase orders can take hours of manual review.',
                'We use AI to read documents and flag quantities that don’t match.',
                'Your team can focus on discrepancies before approving payment.')),
    'web': ('orders',
        Service('desarrollo-web-saas', 'Páginas web premium y desarrollo web',
                'Tu página web es la primera impresión que muchos clientes tienen de tu empresa.',
                'Creamos sitios corporativos, landing pages y tiendas online con un diseño propio, inspirado en tu identidad de marca.',
                'Una web atractiva, adaptable a móviles y preparada para recibir consultas y posicionarse en buscadores.'),
        Service('web-and-saas-development', 'Premium web design and development',
                'Your website is often a customer’s first impression of your business.',
                'We design corporate websites, landing pages and online stores with a distinctive look inspired by your brand.',
                'A distinctive, mobile-friendly website built to generate inquiries and support search visibility.')),
    'crm': ('sync',
        Service('integracion-crm-erp', 'CRM e integraciones',
                'Ventas cierra un trato y operaciones sigue esperando los datos del cliente.',
                'Conectamos tu sistema de ventas (CRM) con el de gestión de pedidos.',
                'Los dos equipos ven el mismo pedido sin escribir los datos dos veces.'),
        Service('crm-erp-integration', 'CRM and system integration',
                'Sales closes a deal, but operations is still waiting for the customer details.',
                'We connect your sales platform (CRM) to your order management system.',
                'Both teams can track the same order without entering the details twice.')),
    'support': (None,
        Service('infraestructura-tecnologica', 'Infraestructura tecnológica',
                'Si una aplicación deja de funcionar, ¿cómo recuperas los datos?',
                'Configuramos alertas y copias de seguridad, y probamos la restauración con tu equipo.',
                'Ante una interrupción, sabes qué falló y cómo recuperar el servicio.'),
        Service('it-infrastructure-support', 'IT infrastructure and support',
                'If an application goes down, how do you recover the data?',
                'We set up monitoring and backups and run recovery tests with your team.',
                'When an outage occurs, you know what went wrong and how to restore service.')),
    'agency': (None,
        Service('desarrollo-marca-blanca', 'Alianzas internacionales y marca blanca',
                'Tu agencia tiene un proyecto nuevo y necesita más capacidad de desarrollo.',
                'Trabajamos bajo tu marca (White Label) y coordinamos las entregas entre zonas horarias.',
                'Recibes el código y la documentación para dar soporte directo a tu cliente.'),
        Service('white-label-software-development', 'International white-label partnerships',
                'Your agency has a new project and needs more engineering capacity.',
                'We develop software under your brand and coordinate delivery across time zones.',
                'You get the source code and documentation to support your clients directly.')),
}


def seo_plan():
    """Prepare localized pages without publishing empty routes or unapproved origins."""
    lines = ['# LogicGrit · Arquitectura de servicios', '',
             'Plan de fase 2 para búsquedas comerciales en Estados Unidos y Europa. Los prefijos indican idiomas. '
             'No se presupone presencia local ni se crean variantes regionales sin contenido propio.', '',
             'Las rutas futuras no están publicadas. Cada fila indica el enlace actual y la ruta canónica prevista. '
             'Al activar cada pareja, usar su dominio aprobado y las dos rutas absolutas como alternativos '
             'recíprocos es y en, con la versión inglesa como x-default. Enlazar las fichas desde el catálogo '
             'y conservar el regreso al caso del laboratorio y a la consulta del servicio.', '',
             '| Enlace actual | Ruta prevista | Título | Descripción |',
             '| --- | --- | --- | --- |']
    for key, (_, es, en) in SERVICES.items():
        for lang, segment, copy in [('es', 'servicios', es), ('en', 'services', en)]:
            lines.append(f'| /{lang}/#service-{key} | /{lang}/{segment}/{copy.slug}/ | '
                         f'{copy.title} · LogicGrit | {copy.solution} {copy.benefit} |')
    return '\n'.join(lines) + '\n'


def render(lang, routes=None):
    es = lang == 'es'
    title = '¿Qué necesita <span>tu empresa?</span>' if es else 'What does <span>your business need?</span>'
    rows = []
    for key in ('software', 'web', 'automation', 'ai', 'crm', 'support', 'agency'):
        demo, spanish, english = SERVICES[key]
        copy = spanish if es else english
        if key == 'agency':
            action = 'Proponer una alianza' if es else 'Partner with us'
            interest = 'partner'
        else:
            action = 'Solicitar cotización' if es else 'Request a quote'
            interest = 'quote'
        example = ''
        if demo:
            label = 'Ver cómo funciona' if es else 'See how it works'
            example = f'<a href="#demo-{demo}" aria-label="{label} · {copy.title}">{icon("play")}{label}</a>'
        if key == 'web':
            label = 'Ver ejemplo de tienda' if es else 'See store example'
            example = f'<a href="#demo-orders">{icon("play")}{label}</a>'
        if key == 'automation':
            label = 'Ver gestión de correos' if es else 'See email management'
            example += f'<a href="#demo-supplier-email">{icon("mail")}{label}</a>'
        features = {
            'software': (('Sistemas de gestión y CRM', 'Aplicaciones web y portales', 'Plataformas SaaS e integraciones'),
                         ('Management systems and CRM', 'Web applications and portals', 'SaaS platforms and integrations')),
            'web': (('Diseño adaptado a tu marca', 'Web corporativa, landing pages y tiendas', 'Experiencia móvil y SEO técnico'),
                    ('Design tailored to your brand', 'Corporate sites, landing pages and stores', 'Mobile experience and technical SEO')),
        }.get(key)
        feature_list = ''
        if features:
            items = ''.join(f'<li>{icon("check")}{label}</li>' for label in features[0 if es else 1])
            feature_list = f'<ul class="svc-features">{items}</ul>'
        heading = copy.title
        if routes:
            heading = f'<a href="{routes[key]}">{copy.title} {icon("arrow")}</a>'
            if key == 'automation':
                label = 'Automatización con n8n' if es else 'n8n automation'
                example += f'<a href="{routes["n8n"]}">{label}{icon("arrow")}</a>'
        rows.append(f"""
        <article class="svc-item" id="service-{key}" aria-labelledby="title-{key}">
          <div class="svc-visual" data-motion aria-hidden="true">
            {scene(key, lang)}
          </div>
          <div class="svc-copy">
            <h3 id="title-{key}">{heading}</h3>
            <p>{copy.problem} {copy.solution}</p>
            {feature_list}
            <p class="svc-outcome">{icon('ok')}{copy.benefit}</p>
            <div class="svc-links">
              <a href="#contacto" data-interest="{interest}" data-service="{key}" aria-label="{action} · {copy.title}">{action}{icon('arrow')}</a>
{example}
            </div>
          </div>
        </article>""")
    return f"""
    <section id="servicios" class="svc-catalog" aria-labelledby="svc-title">
      <div class="wrap">
        <p class="eyeline">{'Servicios' if es else 'Services'}</p>
        <h2 id="svc-title">{title}</h2>
        <div class="svc-grid">{''.join(rows)}</div>
      </div>
    </section>"""
