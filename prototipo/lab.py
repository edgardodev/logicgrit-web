"""Bilingual, progressively enhanced process examples."""
from html import escape
from json import dumps
from automation import icon

_CASES = {
'es': [
('Ventas','Distribución','Una consulta llega por correo y queda entre mensajes sin asignar.','Una tienda pide una cotización de 30 unidades.','El sistema identifica un pedido al por mayor.','El equipo mayorista recibe la consulta y una tarea para hoy.','El asesor recibe la solicitud, el volumen y el siguiente paso en un mismo lugar.'),
('Documentos','Contabilidad','El equipo transcribe cada factura y busca su orden de compra en otra carpeta.','Se recibe la factura F-128 por 12 cajas.','El sistema compara la cantidad con la orden de 10 cajas.','La diferencia de 2 cajas queda marcada para revisión.','El responsable puede revisar la excepción antes de autorizar el pago.'),
('Atención al cliente','Soporte','El cliente repite su problema cada vez que cambia de agente.','Una persona informa que su terminal muestra el error E-07.','La IA identifica una incidencia técnica sin solución documentada.','El caso S-044 pasa a un especialista con el código y el historial.','El especialista retoma la conversación con el contexto necesario.'),
('Pedidos','Comercio electrónico','La tienda acepta compras y luego confirma existencias por teléfono.','Entra el pedido P-016 por 3 lámparas.','El catálogo muestra 8 disponibles y reserva 3 para el pedido.','El almacén recibe la lista de preparación. Quedan 5 disponibles.','La tienda y el almacén trabajan con la misma cantidad disponible.'),
('Citas','Salud','Recepción coordina por mensajes y copia los horarios a una agenda.','Una persona elige una consulta a las 10:30.','La agenda verifica que el horario sigue libre y bloquea el turno.','La cita A-035 queda agendada con un recordatorio pendiente.','Recepción puede consultar la reserva y el recordatorio desde la agenda.'),
('Integraciones','Logística','El equipo copia a mano el estado de cada envío en su sistema.','El transportista confirma la entrega del envío L-302.','El sistema comprueba si ya recibió ese aviso.','El pedido se actualiza y ventas ve la entrega en la ficha del cliente.','Ventas y operaciones ven el mismo estado sin volver a digitarlo.'),
('Software a medida','Operaciones','Una planta coordina las reparaciones con hojas de cálculo dispersas.','Un técnico abre una solicitud para la máquina M-08.','El portal aplica las reglas de prioridad y consulta el turno disponible.','Se crea la orden T-082 con responsable y lista de inspección.','El equipo sigue cada reparación desde la solicitud hasta el cierre.'),
 ('Correo y proveedores','Compras y administración','Las facturas, cotizaciones y novedades de proveedores llegan al mismo correo. ¿Quién se encarga de cada una?','Un proveedor envía la factura F-204 con el PDF adjunto.','El flujo identifica al proveedor, guarda el adjunto y registra la fecha y el estado de la factura.','Contabilidad recibe una tarea de revisión y un aviso antes del vencimiento.','Documentos organizados, responsables claros y menos correos pendientes. El equipo conserva el control de las aprobaciones.'),
 ('Cobros y pagos','Administración','El equipo comprueba pagos a mano y recuerda vencimientos buscando mensajes antiguos.','La factura V-018 está pendiente y vence mañana.','El flujo comprueba el estado y recupera el enlace de pago autorizado.','Se envía un recordatorio y el equipo ve la factura pendiente.','Seguimiento de cobros en un solo lugar, sin volver a avisar cuando el pago ya está confirmado.')],
'en': [
('Sales','Distribution','An email inquiry gets buried in an unassigned inbox.','A store requests a quote for 30 units.','The order size qualifies the store for wholesale pricing.','The wholesale team gets the inquiry and a follow-up task for today.','The rep sees the request, quantity and next step in one place.'),
('Documents','Accounting','Staff retype each invoice and search another folder for the purchase order.','Invoice F-128 arrives for 12 boxes.','The system compares the quantity with the order for 10 boxes.','The 2-box discrepancy is flagged for review.','The reviewer can investigate the exception before approving payment.'),
('Customer support','Customer service','Customers repeat their issue every time a new agent joins.','A customer reports error E-07 on a terminal.','AI identifies a technical issue with no documented solution.','Case S-044 goes to a specialist with the error code and history.','The specialist picks up the conversation with the context they need.'),
('Orders','E-commerce','The store accepts orders and then checks stock by phone.','Order P-016 arrives for 3 lamps.','The catalog shows 8 available and reserves 3 for the order.','The warehouse receives a pick list. There are 5 lamps left.','The storefront and warehouse share the same stock count.'),
('Appointments','Healthcare','Reception coordinates by message and copies times into a calendar.','A visitor selects a 10:30 appointment.','The calendar checks availability and locks the slot.','Appointment A-035 is booked with a reminder pending.','Reception can see both the booking and the reminder in the calendar.'),
('Integrations','Logistics','Staff copy delivery updates from the carrier into their order system.','The carrier confirms delivery of shipment L-302.','The order system checks whether this alert has already arrived.','The order is updated and sales sees the delivery in the customer record.','Sales and operations see the same status without retyping it.'),
('Custom software','Operations','A plant coordinates repairs across scattered spreadsheets.','A technician opens a request for machine M-08.','The portal applies priority rules and checks the available shift.','Work order T-082 now has an owner and an inspection checklist.','The team tracks each repair from request to completion.'),
 ('Email and suppliers','Purchasing and administration','Invoices, quotes and supplier updates arrive in one inbox. Who is responsible for each one?','A supplier sends invoice F-204 with a PDF attached.','The workflow identifies the supplier, saves the attachment and records the invoice date and status.','Accounting receives a review task and a reminder before the due date.','Organized documents, clear ownership and fewer pending emails. Your team retains control of approvals.'),
 ('Billing and payments','Administration','Staff check payments manually and search old messages for due dates.','Invoice V-018 is unpaid and due tomorrow.','The workflow checks its status and retrieves the approved payment link.','A reminder is sent and the team sees the pending invoice.','Track payments in one place without sending reminders after payment is confirmed.')]
}


# Two inputs per industry illustrate a decision and its consequences.
_ALTERNATES = {
'es': [
 ('30 unidades','4 unidades','Una tienda pide una cotización de 4 unidades.', 'Los pedidos de menos de 20 unidades reciben la tarifa minorista.', 'Se prepara una propuesta con tarifa minorista para revisión.', 'El vendedor puede revisar la cotización antes de compartirla.'),
 ('12 cajas','10 cajas','Se recibe la factura F-129 por 10 cajas.', 'La cantidad coincide con la orden de compra y el comprobante de entrega.', 'La factura pasa a la bandeja de aprobación.', 'Contabilidad recibe la factura conciliada y decide si autoriza el pago.'),
 ('Fallo técnico','Horario','Un cliente pregunta por el horario del sábado.', 'La IA encuentra el horario en la guía de atención de la tienda.', 'El asistente responde que el sábado se atiende de 9 a 13 h.', 'El cliente resuelve su consulta sin esperar a un agente.'),
 ('3 lámparas','10 lámparas','Entra el pedido P-017 por 10 lámparas.', 'El inventario solo tiene 8. Faltan 2 para completar el pedido.', 'Se avisa a compras y se solicita una fecha de reposición.', 'La tienda evita confirmar una entrega que no puede cumplir.'),
 ('10:30 libre','11:00 ocupada','La persona elige las 11:00.', 'La agenda detecta una reserva anterior y propone las 11:30.', 'La solicitud queda pendiente de que la persona acepte el nuevo horario.', 'Recepción evita asignar dos citas al mismo turno.'),
 ('Evento nuevo','Duplicado','El transportista vuelve a notificar la entrega L-302.', 'El sistema encuentra la misma entrega en el historial.', 'El pedido conserva su estado y se descarta el aviso repetido.', 'El cliente recibe una sola notificación de entrega.'),
 ('Mantenimiento','Parada de línea','Un técnico notifica que la máquina M-08 detuvo la línea.', 'El portal reconoce la prioridad alta y busca al responsable de turno.', 'Se asigna la incidencia urgente T-083 y se avisa al supervisor.', 'El equipo distingue la incidencia urgente del mantenimiento programado.'),
 ('Factura recibida','Entrega retrasada','Un proveedor avisa que la entrega del pedido OC-032 se retrasa.','El flujo clasifica la novedad, vincula el mensaje al pedido y registra la fecha pendiente de confirmar.','Compras recibe una alerta y una tarea para confirmar la nueva fecha con el proveedor.','El equipo puede actuar a tiempo y consultar el historial sin buscar en toda la bandeja de entrada.'),
 ('Por vencer','Pago confirmado','La plataforma de pagos confirma la factura V-018.','El flujo verifica la referencia y que la confirmación no se haya registrado antes.','Se actualiza la factura y se cancela el recordatorio pendiente.','Administración ve el estado actualizado; no se envían recordatorios de una factura ya pagada.')],
'en': [
 ('30 units','4 units','A store requests a quote for 4 units.', 'Orders under 20 units qualify for retail pricing.', 'A draft quote with retail pricing goes to a sales rep for review.', 'The rep can check the quote before sharing it.'),
 ('12 boxes','10 boxes','Invoice F-129 arrives for 10 boxes.', 'The quantity matches both the purchase order and delivery note.', 'The invoice moves to the approval queue.', 'Accounting receives a matched invoice and decides whether to authorize payment.'),
 ('Technical issue','Opening hours','A customer asks about Saturday hours.', 'AI finds the hours in the store’s support guide.', 'The assistant replies that the store is open from 9 am to 1 pm on Saturdays.', 'The customer gets an answer without waiting for an agent.'),
 ('3 lamps','10 lamps','Order P-017 arrives for 10 lamps.', 'Only 8 are available. The order is 2 lamps short.', 'Purchasing gets an alert and a request for a restock date.', 'The store avoids promising a delivery it cannot fulfill.'),
 ('10:30 free','11:00 booked','The visitor chooses 11:00.', 'The calendar finds an existing booking and offers 11:30.', 'The request waits for the visitor to accept the new time.', 'Reception avoids double-booking the appointment.'),
 ('New event','Duplicate','The carrier sends another delivery update for shipment L-302.', 'The system finds the same delivery in the order history.', 'The order stays unchanged and the second alert is skipped.', 'The customer receives a single delivery notification.'),
 ('Maintenance','Line stopped','A technician reports that machine M-08 has stopped the line.', 'The portal recognizes the high priority and finds the shift lead.', 'Urgent ticket T-083 is assigned and the supervisor is notified.', 'The team can distinguish the urgent incident from scheduled maintenance.'),
 ('Invoice received','Delayed delivery','A supplier reports a delay for purchase order PO-032.','The workflow classifies the update, links the email to the order and records the date as pending confirmation.','Purchasing receives an alert and a task to confirm the new date with the supplier.','The team can act promptly and see the history without searching the entire inbox.'),
 ('Due soon','Payment confirmed','The payment platform confirms invoice V-018.','The workflow verifies the payment reference and checks for a previous confirmation.','The invoice is updated and its pending reminder is cancelled.','Administration sees the latest status; reminders stop when the invoice is paid.')]
}

# App type, title, two rows per screen. Variants change the business data, not just the caption.
def screens(t):
    return [
        [('mail', t('Correo', 'Email'), ('Alba Market', t('Cotizar 30 unidades', 'Quote for 30 units')), ('Alba Market', t('Cotizar 4 unidades', 'Quote for 4 units'))),
         ('route', t('Ventas','Sales'), (t('30 unidades','30 units'),t('Mayorista','Wholesale')), (t('4 unidades','4 units'),t('Minorista','Retail'))),
         ('crm', 'CRM', ('Alba Market',t('Llamar hoy','Call today')), ('Alba Market',t('Revisar oferta','Review quote')))],
        [('doc', t('Factura','Invoice'), ('F-128', t('12 cajas','12 boxes')), ('F-129',t('10 cajas','10 boxes'))),
         ('sheet', t('Orden de compra','Purchase order'), (t('Pedido · 10','Ordered · 10'), t('Factura · 12','Invoiced · 12')), (t('Pedido · 10','Ordered · 10'),t('Factura · 10','Invoiced · 10'))),
         ('check',t('Contabilidad','Accounting'), (t('2 cajas de más','2 extra boxes'),t('Revisar','Review')), (t('Coincidencia','Matched'),t('Por aprobar','For approval')))],
        [('chat','WhatsApp',(t('Mi terminal falla','My terminal is down'),t('Error E-07','Error E-07')), (t('¿Abren el sábado?', 'Open Saturday?'),t('¿A qué hora?', 'What time?'))),
         ('ai',t('Asistente IA','AI assistant'),(t('Falla técnica','Technical issue'),t('Necesita ayuda','Needs support')), (t('Horario','Hours'),t('Sábado · 9–13 h','Sat · 9 am–1 pm'))),
         ('crm',t('Atención','Support'), ('S-044 · E-07', t('Asignado a soporte','Sent to support')), (t('Sábado · 9–13 h','Sat · 9 am–1 pm'),t('Consulta resuelta','Answered')))],
        [('bag',t('Tienda','Store'),('P-016', t('3 lámparas','3 lamps')), ('P-017', t('10 lámparas','10 lamps'))),
         ('box', t('Inventario','Inventory'), (t('8 disponibles','8 in stock'),t('3 reservadas','3 reserved')), (t('8 disponibles','8 in stock'),t('Faltan 2','2 short'))),
         ('check',t('Almacén','Warehouse'), (t('Quedan 5','5 remaining'), t('Preparar pedido','Pick order')), (t('Stock insuficiente','Insufficient stock'), t('Pedir reposición','Restock request')))],
        [('web', t('Portal de citas','Booking page'),(t('Consulta','Visit'),'10:30'),(t('Consulta','Visit'),'11:00')),
         ('cal', t('Agenda','Calendar'),('10:30', t('Disponible','Available')),('11:00', t('Ocupada','Booked'))),
         ('chat',t('Recordatorio','Reminder'),(t('Cita · 10:30','Visit · 10:30'),t('Reservada','Booked')), (t('¿Te sirve 11:30?','How about 11:30?'),t('Por confirmar','Pending reply')))],
        [('box',t('Transportista','Carrier'),('L-302',t('Entregado','Delivered')),('L-302',t('Segundo aviso','Second alert'))),
         ('server', t('Pedidos','Orders'),('L-302',t('Entrega nueva','New delivery')),('L-302',t('Ya registrado','Already logged'))),
         ('crm','CRM',('L-302',t('Entrega registrada','Delivery logged')),('L-302',t('Sin duplicados','No duplicates')))],
        [('tool',t('Planta','Factory'),('M-08', t('Inspección','Inspection')),('M-08', t('Línea detenida','Line stopped'))),
         ('web',t('Portal interno','Staff portal'),(t('Turno de tarde','Afternoon shift'),t('Prioridad normal','Normal priority')),(t('Turno actual','Current shift'),t('Prioridad alta','High priority'))),
         ('check',t('Orden de trabajo','Work order'),('T-082',t('Programada','Scheduled')),('T-083',t('Urgente','Urgent')))],
        [('mail',t('Correo','Email'),(t('Factura F-204','Invoice F-204'),t('PDF adjunto','PDF attached')),(t('Pedido OC-032','Order PO-032'),t('Entrega retrasada','Delayed delivery'))),
         ('route',t('Organización','Organization'),(t('Factura registrada','Invoice logged'),t('Adjunto guardado','Attachment saved')),(t('Mensaje vinculado','Email linked'),t('Fecha por confirmar','Date pending'))),
         ('check',t('Notificaciones','Notifications'),(t('Contabilidad','Accounting'),t('Revisar vencimiento','Review due date')),(t('Compras','Purchasing'),t('Confirmar entrega','Confirm delivery')))],
        [('doc',t('Factura','Invoice'),('V-018',t('Vence mañana','Due tomorrow')),('V-018',t('Pago confirmado','Payment confirmed'))),
         ('route',t('Control de cobro','Payment tracking'),(t('Pendiente','Unpaid'),t('Enlace de pago','Payment link')),(t('Referencia validada','Reference verified'),t('Sin duplicados','No duplicates'))),
         ('check',t('Seguimiento','Follow-up'),(t('Aviso enviado','Reminder sent'),t('Por cobrar','Outstanding')),(t('Factura pagada','Invoice paid'),t('Aviso cancelado','Reminder cancelled')))],
    ]


KEYS = ('sales', 'documents', 'support', 'orders', 'appointments', 'sync', 'software', 'supplier-email', 'payments')
MENU_ICONS = ('crm', 'doc', 'chat', 'bag', 'cal', 'route', 'web', 'mail', 'payment')


def screen(app, caption, waiting):
    kind, title, base, other = app
    first, second = [f'<span data-other="{escape(alt)}">{escape(text)}</span>'
                     for text, alt in zip(base, other)]
    if kind == 'cal':
        decoration = '<i></i>' * 7
    elif kind in ('doc','sheet','mail'):
        decoration = '<i></i>' * 3
    elif kind == 'ai':
        decoration = '<i></i>' * 9
    else:
        decoration = icon(kind)
    return f'''<li class="lab-station">
       <div class="app-window app-{kind}">
         <div class="app-bar">{icon(kind)}{title}<span aria-hidden="true"></span></div>
         <div class="app-wait">{waiting}</div>
         <div class="app-content">
           <div class="app-art" aria-hidden="true">{decoration}</div>
           {first}{second}
         </div>
       </div>
       <p>{escape(caption)}</p>
    </li>'''


def render(lang):
    def t(es, en):
        return es if lang == 'es' else en

    applications = screens(t)
    cases = []
    for i in (2, 0, 7, 1, 8, 3, 4, 5, 6):
        key = KEYS[i]
        name, sector, problem, *steps, benefit = _CASES[lang][i]
        a, b, *alternate = _ALTERNATES[lang][i]
        data = escape(dumps(alternate, ensure_ascii=False))
        stations = ''.join(screen(app, steps[n], t('En espera', 'Waiting')) for n, app in enumerate(applications[i]))
        cases.append(f'''
        <details class="lab-case" id="demo-{key}" {'open' if not cases else ''}>
          <summary>{icon(MENU_ICONS[i])}{name}</summary>
          <div class="lab-panel">
            <div class="lab-question">
              <h3>{problem}</h3>
              <div class="lab-options" hidden role="group" aria-label="{t('Elegir situación','Choose a scenario')}" data-alt="{data}">
                <button type="button" aria-pressed="true">{a}</button>
                <button type="button" aria-pressed="false">{b}</button>
              </div>
            </div>
            <ol class="lab-screens">{stations}</ol>
            <p class="lab-benefit">{icon('ok')}<span>{benefit}</span></p>
          </div>
        </details>''')
    stage_labels = (t('Entrada', 'Input'), t('Acción automática','Automatic action'), t('Resultado','Result'))
    tracks = ''.join(f'<button type="button" aria-pressed="false"><span>0{i+1}</span>{label}</button>'
                     for i, label in enumerate(stage_labels))
    return f'''
<section class="lab-section" id="lab" aria-labelledby="lab-title">
  <div class="wrap">
    <div class="eyeline">LogicGrit Automation Lab</div>
    <h2 id="lab-title">{t('Elige un proceso.', 'Pick a process.')} <span>{t('Míralo en acción.', 'See it in action.')}</span></h2>
    <p class="auto-lead">{t('Elige un proceso de negocio y descubre cómo automatizarlo. Pulsa cualquier paso para explorarlo.', 'Choose a business process and discover how to automate it. Select any step to explore it.')}</p>
    <div class="lab-shell">
      <div class="lab-toolbar">
        <strong>{icon('route')} <span>{t('Procesos <i>en acción</i>', 'Processes <i>in action</i>')}</span></strong>
        <span>{len(KEYS)} {t('casos de negocio','business scenarios')}</span>
      </div>
      <div class="lab-console">{''.join(cases)}</div>
      <div class="lab-player" hidden>
        <button type="button" class="lab-repeat" aria-label="{t('Reiniciar proceso','Restart process')}">{icon('reset')}</button>
        <div class="lab-seek" role="group" aria-label="{t('Explorar pasos','Explore steps')}">{tracks}</div>
      </div>
      <p class="lab-announcement" aria-live="polite" aria-atomic="true"></p>
    </div>
    <a class="lab-cta" href="#contacto" data-interest="demo">{t('Solicitar una demostración personalizada', 'Request a tailored demo')} {icon('arrow')}</a>
  </div>
</section>'''
