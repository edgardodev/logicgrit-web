"""Shared line icons and a server-rendered before/after sales illustration."""

ICONS = {
    'mail': 'M3 4h18v16H3zM3 5l9 8 9-8',
    'chat': 'M20 8a9 9 0 0 1-11.5 12L2 22l2-6a9 9 0 1 1 16-8ZM8 11h.1m3.9 0h.1m3.9 0h.1',
    'doc': 'M5 2h9l5 5v15H5ZM14 2v6h5M9 12h6m-6 4h4',
    'sheet': 'M3 3h18v18H3zM3 9h18M3 15h18M9 9v12M15 9v12',
    'crm': 'M4 21v-2q0-5 6-5t6 5v2M14 7a4 4 0 1 1-8 0 4 4 0 0 1 8 0ZM17 10h5m-2.5-2.5v5',
    'box': 'M3 7l9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5m-9 5v10M8 5l9 5',
    'cal': 'M3 5h18v16H3ZM8 2v6m8-6v6M3 11h18M9 16l2 2 4-4',
    'ok': 'M21 12a9 9 0 1 1-9-9 9 9 0 0 1 9 9ZM7.5 12l3 3 6-6',
    'clock': 'M21 12a9 9 0 1 1-9-9 9 9 0 0 1 9 9ZM12 7v5l3 2',
    'priority': 'M12 3l10 17H2ZM12 9v4m0 3v.2',
    'ai': 'M10 4Q9 12 2 13q7 0 8 9 1-9 8-9-7-1-8-9ZM19 2v6m-3-3h6',
    'route': 'M2 5h6v6H2zM16 13h6v6h-6zM8 8h8q3 0 3 3M16 16H8q-3 0-3-3',
    'bag': 'M4 8h16l1 13H3ZM8 10V7a4 4 0 0 1 8 0v3',
    'tool': 'M14 6l4 4 4-4a6 6 0 0 1-8 8l-8 8-4-4 8-8a6 6 0 0 1 8-8Z',
    'server': 'M3 4h18v6H3zM3 14h18v6H3zM6 7h1M6 17h1M15 7h3M15 17h3',
    'web': 'M2 4h20v16H2zM2 9h20M5 6.5h.2m3 0h.2M14 12l3 2-3 2m-4-4-3 2 3 2',
    'globe': 'M22 12a10 10 0 1 1-20 0 10 10 0 0 1 20 0ZM2 12h20M12 2q-8 10 0 20 8-10 0-20Z',
    'arrow': 'M4 12h16m-6-6 6 6-6 6',
    'play': 'M6 4l13 8-13 8Z',
    'reset': 'M3 11a9 9 0 1 1 2 7M3 4v7h7',
    'check': 'M4 12l5 5L20 6',
    'payment': 'M3 5h18v14H3zM3 10h18M6 15h4m3 0h3',
}


def icon(name):
    return f'<svg class="lg-icon" aria-hidden="true" viewBox="0 0 24 24"><path d="{ICONS[name]}"/></svg>'


def render(lang):
    def t(es, en):
        return es if lang == 'es' else en

    def app(kind, title, detail):
        return f'<div class="auto-app">{icon(kind)}<div>{title}<small>{detail}</small></div></div>'

    wires = []
    for side in (0, 1):
        for index, y in enumerate((13, 50, 87)):
            d = f'M0 {y}H13C31 {y} 27 50 50 50' if not side else f'M50 50C73 50 69 {y} 87 {y}H100'
            wires.append(f'<path d="{d}"/><path class="auto-packet a{index} b{side}" pathLength="100" d="{d}"/>')

    benefits = [
        ('clock', t('Menos tareas repetitivas', 'Less repetitive work')),
        ('sheet', t('Datos en un solo lugar', 'One source of information')),
        ('cal', t('Seguimiento a tiempo', 'Timely follow-ups')),
        ('ok', t('Menos errores al copiar', 'Fewer data entry errors')),
    ]
    capabilities = [
        ('crm', 'sales', t('Ventas y cotizaciones','Sales and quotes'), t('Registra contactos, prepara cotizaciones y programa seguimientos.','Capture leads, prepare quotes and schedule follow-ups.')),
        ('mail', 'supplier-email', t('Correos y proveedores','Email and suppliers'), t('Clasifica mensajes y adjuntos; avisa a compras o contabilidad.','Sort email and attachments; notify purchasing or accounting.')),
        ('doc', 'documents', t('Documentos e informes','Documents and reports'), t('Genera PDF, organiza archivos y distribuye reportes por correo.','Generate PDFs, organize files and distribute reports by email.')),
        ('chat', 'support', t('Atención al cliente','Customer support'), t('Responde preguntas frecuentes por WhatsApp y deriva casos al equipo.','Answer FAQs on WhatsApp and route cases to your team.')),
        ('cal', 'appointments', t('Citas y recordatorios','Appointments and reminders'), t('Coordina reservas, disponibilidad, confirmaciones y avisos.','Coordinate bookings, availability, confirmations and reminders.')),
        ('box', 'orders', t('Pedidos e inventario','Orders and inventory'), t('Actualiza existencias, prepara pedidos y alerta sobre faltantes.','Update stock, prepare orders and flag shortages.')),
        ('payment', 'payments', t('Cobros y pagos','Billing and payments'), t('Envía enlaces de pago, controla vencimientos y registra confirmaciones.','Send payment links, track due dates and record confirmations.')),
        ('tool', 'software', t('Tareas y aprobaciones','Tasks and approvals'), t('Asigna responsables, establece prioridades y notifica pendientes.','Assign owners, set priorities and notify teams about pending work.')),
        ('route', 'sync', t('Sistemas conectados','Connected systems'), t('Sincroniza tiendas, CRM, hojas de cálculo y aplicaciones sin volver a copiar.','Sync stores, CRM, spreadsheets and apps without re-entering data.')),
    ]
    tiles = ''.join(
        f'<li><a href="#demo-{key}">{icon(kind)}<span><strong>{title}</strong><span>{detail}</span></span>{icon("arrow")}</a></li>'
        for kind, key, title, detail in capabilities)
    return f"""
<section class="auto-section wrap" id="automatizacion" aria-labelledby="auto-title">
  <div class="eyeline">{t('Automatización empresarial', 'Business automation')}</div>
  <h2 id="auto-title">{t('Una solicitud.', 'One inquiry.')} <span>{t('Dos formas de trabajar.', 'Two ways to handle it.')}</span></h2>
  <p class="auto-lead">{t('Automatizar es conectar las herramientas que ya usas para que una acción ponga en marcha la siguiente. Mira qué pasa cuando un cliente pide una cotización.', 'Automation connects the tools you already use so one action triggers the next. See what happens when a customer requests a quote.')}</p>
  <div class="auto-pair">
    <article class="auto-before">
      <h3>{icon('clock')}{t('A mano', 'Manual work')}</h3>
      <div class="auto-art" aria-hidden="true">
        <svg class="auto-tangle" viewBox="0 0 500 230" fill="none"><path d="M85 50C430 95 60 197 245 197S319 13 212 35 218 180 455 106M152 202C71 146 302 -53 375 41S201 83 440 207"/></svg>
        {app('chat',t('Mensaje','Message'),t('¿Precio por 30 unidades?', 'Price for 30 units?'))}
        {app('mail',t('Reenviar a ventas', 'Forward to sales'),t('Borrador', 'Draft'))}
        <div class="auto-sheet">
          <b>{icon('sheet')}{t('Hoja de cálculo','Spreadsheet')}</b>
          <div><span>{t('Cliente','Client')}</span><span>{t('Unidades','Quantity')}</span></div>
          <div><span>Alba</span><span>03</span></div>
        </div>
        <b class="auto-alert">{icon('priority')}{t('Sin asignar','Unassigned')}</b>
      </div>
      <p>{t('Alguien copia el pedido, escribe 3 en lugar de 30 y reenvía el mensaje. Nadie sabe quién debe responder.', 'A teammate copies the order, types 3 instead of 30 and forwards the message. Nobody knows who should reply.')}</p>
    </article>
    <article class="auto-after" data-motion>
      <h3>{icon('route')}{t('Con automatización','Automated workflow')}</h3>
      <div class="auto-art" aria-hidden="true">
        <div class="auto-apps">
          {app('chat',t('Mensaje','Message'),t('30 unidades','30 units'))}
          {app('doc',t('Documento','Document'),'PDF')}
          {app('mail',t('Correo','Email'),t('Cotización','Quote'))}
        </div>
        <svg class="auto-wires" viewBox="0 0 100 100" preserveAspectRatio="none" fill="none" stroke="#2078a0">{''.join(wires)}</svg>
        <div class="auto-hub"><img width="60" height="60" loading="lazy" src="../assets/logicgrit-symbol.webp" alt=""></div>
        <div class="auto-apps">
          {app('crm','CRM',t('Alba · Ventas','Alba · Sales'))}
          {app('box',t('Inventario','Inventory'),t('30 unidades','30 units'))}
          {app('cal',t('Agenda','Calendar'),t('Hoy · 15:00','Today · 3 pm'))}
        </div>
      </div>
      <p>{t('El sistema reúne los datos de Alba, verifica existencias y asigna la consulta a ventas con un recordatorio para hoy.', 'The system gathers Alba’s details, checks stock and assigns the inquiry to sales with a reminder for today.')}</p>
    </article>
  </div>
  <ul class="auto-benefits">{''.join(f'<li>{icon(kind)}{label}</li>' for kind, label in benefits)}</ul>
  <div class="auto-catalog">
    <h3>{t('¿Qué podemos automatizar en tu empresa?', 'What can we automate in your business?')}</h3>
    <ul class="auto-catalog-grid">{tiles}</ul>
  </div>
</section>"""
