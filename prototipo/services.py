"""Bilingual service catalog. Keep every service accessible without scripting."""
SERVICES = [
    ('software', 'M4 3h16v18H4zM4 8h16M9 12l-3 3 3 3m6-6 3 3-3 3M13 11l-2 8',
     ('Software a medida', 'Aplicaciones web, sistemas administrativos y SaaS',
      'Los pedidos están en una hoja y las aprobaciones en otra. ¿Cuál está al día?',
      'Diseñamos una aplicación con permisos, estados e historial por pedido. Cada persona sabe qué tiene pendiente y quién debe aprobarlo.'),
     ('Custom software', 'Web apps, internal tools and SaaS platforms',
      'Orders live in one spreadsheet and approvals in another. Which one is up to date?',
      'We build an application with permissions, status updates and an order history. Everyone can see what needs attention and who can approve it.')),
    ('automation', 'M3 5h5v5H3zM16 14h5v5h-5zM8 7.5h8a3 3 0 0 1 3 3M16 16.5H8a3 3 0 0 1-3-3M17 2v6m-3-3h6',
     ('Automatización e IA', 'Procesos y análisis de documentos',
      'Revisar cada archivo a mano retrasa la respuesta al cliente.',
      'Combinamos reglas e inteligencia artificial para extraer los datos clave y señalar discrepancias. Tu equipo revisa las excepciones antes de continuar.'),
     ('Automation and AI', 'Business processes and document review',
      'Reading every file by hand keeps customers waiting.',
      'We combine business rules and AI to extract key details and flag discrepancies. Your team can check exceptions before moving forward.')),
    ('web', 'M3 10l2-7h14l2 7a3 3 0 0 1-6 0 3 3 0 0 1-6 0 3 3 0 0 1-6 0M5 13v8h14v-8M10 21v-5h4v5',
     ('Desarrollo web', 'Sitios corporativos y comercio electrónico',
      'Los visitantes encuentran un producto, pero tienen que escribirte para saber si está disponible.',
      'Conectamos el catálogo, el inventario y los pagos para que el cliente pueda consultar existencias y completar la compra en el mismo sitio.'),
     ('Web development', 'Business websites and e-commerce',
      'Shoppers find a product but have to contact you to check availability.',
      'We connect your catalog, inventory and checkout so shoppers can check stock and complete a purchase on the same site.')),
    ('crm', 'M3 3h6v6H3zM15 3h6v6h-6zM9 15h6v6H9zM6 9v3h12V9M12 12v3',
     ('CRM e integraciones', 'Sistemas empresariales, APIs y webhooks',
      'Ventas cierra un trato, pero operaciones solo se entera cuando recibe un correo.',
      'Un webhook avisa del cierre. Una API crea la orden y devuelve su estado al CRM. Ambos equipos pueden seguir el pedido sin volver a escribir los datos.'),
     ('CRM and integrations', 'Business systems, APIs and webhooks',
      'Sales closes a deal, but operations has to wait for an email to get started.',
      'A webhook signals the sale. An API creates the order and sends updates back to your CRM. Both teams can track progress without entering data twice.')),
    ('support', 'M3 4h18v6H3zM3 14h18v6H3zM6 7h1M6 17h1M15 7h3M15 17h3',
     ('Infraestructura y soporte', 'Despliegues, monitoreo y recuperación',
      'Una interrupción deja al equipo sin saber qué falló ni cómo recuperar el servicio.',
      'Configuramos alertas y copias de seguridad. Probamos la restauración con tu equipo para que sepa cómo responder ante un incidente.'),
     ('Infrastructure and support', 'Deployment, monitoring and recovery',
      'A service goes down and nobody knows what happened or how to restore it.',
      'We configure alerts, set up backups and test recovery procedures with your team so they know how to respond to incidents.')),
    ('agency', 'M8 9H6a5 5 0 0 0 0 10h5l2-2M16 15h2a5 5 0 0 0 0-10h-5l-2 2M8 12h8',
     ('Alianzas internacionales', 'Desarrollo de marca blanca (White Label) para agencias',
      'Tu agencia necesita capacidad técnica adicional y quiere conservar la relación con el cliente.',
      'Acordamos el alcance, los hitos y los horarios de trabajo entre países. Desarrollamos y documentamos la solución bajo tu marca para que tu equipo pueda entregarla y mantenerla.'),
     ('Global partnerships', 'White-label development for agencies',
      'Your agency needs extra engineering capacity while keeping client relationships in-house.',
      'We agree on scope, milestones and working hours across time zones. We build and document the solution under your brand so you can deliver and support it.')),
]


def render(lang):
    es = lang == 'es'
    title = '¿Qué necesita <span>tu empresa?</span>' if es else 'What does <span>your business need?</span>'
    rows = []
    for key, icon, spanish, english in SERVICES:
        name, scope, problem, solution = spanish if es else english
        if key == 'agency':
            action = 'Proponer una alianza' if es else 'Partner with us'
            interest = 'partner'
        else:
            action = 'Solicitar cotización' if es else 'Request a quote'
            interest = 'quote'
        rows.append(f"""
        <details class="svc-item" {'open' if not rows else ''}>
          <summary>
            <svg aria-hidden="true" width="26" height="26" viewBox="0 0 24 24"><path d="{icon}"/></svg>
            <strong>{name}</strong><span>{scope}</span><i aria-hidden="true"></i>
          </summary>
          <div class="svc-more">
            <p>{problem}</p>
            <div>
              <p>{solution}</p>
              <a href="#contacto" data-interest="{interest}" data-service="{key}" aria-label="{action} · {name}">{action} <span aria-hidden="true">→</span></a>
            </div>
          </div>
        </details>""")
    return f"""
    <section id="servicios" class="svc-catalog" aria-labelledby="svc-title">
      <div class="wrap">
        <p class="eyeline">{'Servicios' if es else 'Services'}</p>
        <h2 id="svc-title">{title}</h2>
{''.join(rows)}
      </div>
    </section>"""
