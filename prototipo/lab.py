"""Bilingual, progressively enhanced process examples."""
from html import escape
from json import dumps

_CASES = {
'es': [
('Ventas','Distribución','Una consulta llega por correo y queda entre mensajes sin asignar.','Una tienda pide una cotización de 30 unidades.','La regla de volumen deriva la solicitud a ventas mayoristas.','La oportunidad C-021 queda asignada con una tarea de seguimiento.','El asesor recibe la solicitud, el volumen y el siguiente paso en un mismo lugar.'),
('Documentos','Contabilidad','El equipo transcribe cada factura y busca su orden de compra en otra carpeta.','Se recibe la factura F-128 por 12 cajas.','El sistema compara la cantidad con la orden de 10 cajas.','La diferencia de 2 cajas queda marcada para revisión.','El responsable puede revisar la excepción antes de autorizar el pago.'),
('Atención inteligente','Soporte','El cliente repite su problema cada vez que cambia de agente.','Una persona informa que su terminal muestra el error E-07.','La IA identifica una incidencia técnica sin solución documentada.','El caso S-044 pasa a un especialista con el código y el historial.','El especialista retoma la conversación con el contexto necesario.'),
('Pedidos','Comercio electrónico','La tienda acepta compras y luego confirma existencias por teléfono.','Entra el pedido P-016 por 3 lámparas.','El catálogo muestra 8 disponibles y reserva 3 para el pedido.','El almacén recibe la lista de preparación. Quedan 5 disponibles.','La tienda y el almacén trabajan con la misma cantidad disponible.'),
('Citas','Salud','Recepción coordina por mensajes y copia los horarios a una agenda.','Una persona elige una consulta a las 10:30.','La agenda verifica que el horario sigue libre y bloquea el turno.','La cita A-035 queda agendada con un recordatorio pendiente.','Recepción puede consultar la reserva y el recordatorio desde la agenda.'),
('Integraciones','Logística','El equipo copia estados de entrega del transportista al ERP.','Un webhook indica que el envío L-302 fue entregado.','La integración valida el evento y comprueba que no esté duplicado.','El ERP actualiza el pedido y el CRM refleja la entrega.','Ventas y operaciones ven el mismo estado sin volver a digitarlo.'),
('Software a medida','Operaciones','Una planta coordina las reparaciones con hojas de cálculo dispersas.','Un técnico abre una solicitud para la máquina M-08.','El portal aplica las reglas de prioridad y consulta el turno disponible.','Se crea la orden T-082 con responsable y lista de inspección.','El equipo sigue cada reparación desde la solicitud hasta el cierre.')],
'en': [
('Sales','Distribution','An email inquiry gets buried in an unassigned inbox.','A store requests a quote for 30 units.','The volume rule routes the request to wholesale sales.','Opportunity C-021 is assigned with a follow-up task.','The rep sees the request, quantity and next step in one place.'),
('Documents','Accounting','Staff retype each invoice and search another folder for the purchase order.','Invoice F-128 arrives for 12 boxes.','The system compares the quantity with the order for 10 boxes.','The 2-box discrepancy is flagged for review.','The reviewer can investigate the exception before approving payment.'),
('Intelligent support','Customer service','Customers repeat their issue every time a new agent joins.','A customer reports error E-07 on a terminal.','AI identifies a technical issue with no documented solution.','Case S-044 goes to a specialist with the error code and history.','The specialist picks up the conversation with the context they need.'),
('Orders','E-commerce','The store accepts orders and then checks stock by phone.','Order P-016 arrives for 3 lamps.','The catalog shows 8 available and reserves 3 for the order.','The warehouse receives a pick list. There are 5 lamps left.','The storefront and warehouse share the same stock count.'),
('Appointments','Healthcare','Reception coordinates by message and copies times into a calendar.','A visitor selects a 10:30 appointment.','The calendar checks availability and locks the slot.','Appointment A-035 is booked with a reminder pending.','Reception can see both the booking and the reminder in the calendar.'),
('Integrations','Logistics','Staff copy delivery updates from the carrier into the ERP.','A webhook reports that shipment L-302 was delivered.','The integration validates the event and checks for duplicates.','The ERP updates the order and the CRM reflects delivery.','Sales and operations see the same status without retyping it.'),
('Custom software','Operations','A plant coordinates repairs across scattered spreadsheets.','A technician opens a request for machine M-08.','The portal applies priority rules and checks the available shift.','Work order T-082 now has an owner and an inspection checklist.','The team tracks each repair from request to completion.')]
}


# Two inputs per industry illustrate a decision and its consequences.
_ALTERNATES = {
'es': [
 ('30 unidades','4 unidades','Una tienda pide una cotización de 4 unidades.', 'La regla de volumen envía las solicitudes de menos de 20 unidades al canal minorista.', 'Se prepara una propuesta con tarifa minorista para revisión.', 'El vendedor puede revisar la cotización antes de compartirla.'),
 ('12 cajas','10 cajas','Se recibe la factura F-129 por 10 cajas.', 'La cantidad coincide con la orden de compra y el comprobante de entrega.', 'La factura pasa a la bandeja de aprobación.', 'Contabilidad recibe la factura conciliada y decide si autoriza el pago.'),
 ('Fallo técnico','Horario','Un cliente pregunta por el horario del sábado.', 'La IA encuentra el horario en la guía de atención de la tienda.', 'El asistente responde que el sábado se atiende de 9 a 13 h.', 'El cliente resuelve su consulta sin esperar a un agente.'),
 ('3 lámparas','10 lámparas','Entra el pedido P-017 por 10 lámparas.', 'El inventario solo tiene 8. Faltan 2 para completar el pedido.', 'Se avisa a compras y se solicita una fecha de reposición.', 'La tienda evita confirmar una entrega que no puede cumplir.'),
 ('10:30 libre','11:00 ocupada','La persona elige las 11:00.', 'La agenda detecta una reserva anterior y propone las 11:30.', 'La solicitud queda pendiente de que la persona acepte el nuevo horario.', 'Recepción evita asignar dos citas al mismo turno.'),
 ('Evento nuevo','Duplicado','El transportista vuelve a notificar la entrega L-302.', 'El sistema reconoce el identificador del evento ya procesado.', 'El ERP conserva el registro existente y no genera otro aviso.', 'El cliente recibe una sola notificación de entrega.'),
 ('Mantenimiento','Parada de línea','Un técnico notifica que la máquina M-08 detuvo la línea.', 'El portal reconoce la prioridad alta y busca al responsable de turno.', 'Se asigna la incidencia urgente T-083 y se avisa al supervisor.', 'El equipo distingue la incidencia urgente del mantenimiento programado.')],
'en': [
 ('30 units','4 units','A store requests a quote for 4 units.', 'The volume rule routes requests below 20 units to retail sales.', 'A draft quote with retail pricing goes to a sales rep for review.', 'The rep can check the quote before sharing it.'),
 ('12 boxes','10 boxes','Invoice F-129 arrives for 10 boxes.', 'The quantity matches both the purchase order and delivery note.', 'The invoice moves to the approval queue.', 'Accounting receives a matched invoice and decides whether to authorize payment.'),
 ('Technical issue','Opening hours','A customer asks about Saturday hours.', 'AI finds the hours in the store’s support guide.', 'The assistant replies that the store is open from 9 am to 1 pm on Saturdays.', 'The customer gets an answer without waiting for an agent.'),
 ('3 lamps','10 lamps','Order P-017 arrives for 10 lamps.', 'Only 8 are available. The order is 2 lamps short.', 'Purchasing gets an alert and a request for a restock date.', 'The store avoids promising a delivery it cannot fulfill.'),
 ('10:30 free','11:00 booked','The visitor chooses 11:00.', 'The calendar finds an existing booking and offers 11:30.', 'The request waits for the visitor to accept the new time.', 'Reception avoids double-booking the appointment.'),
 ('New event','Duplicate','The carrier sends another delivery update for shipment L-302.', 'The integration recognizes the event ID as already processed.', 'The ERP keeps the existing record and skips the second alert.', 'The customer receives a single delivery notification.'),
 ('Maintenance','Line stopped','A technician reports that machine M-08 has stopped the line.', 'The portal recognizes the high priority and finds the shift lead.', 'Urgent ticket T-083 is assigned and the supervisor is notified.', 'The team can distinguish the urgent incident from scheduled maintenance.')]
}

_ICONS = [
'M3 18l6-7 4 3 8-10m-6 0h6v6',
'M5 2h9l5 5v15H5ZM14 2v6h5M9 12h6m-6 5h4',
'M3 4h18v13H9l-6 4ZM8 10h.5m3.5 0h.5m3.5 0h.5',
'M3 7l9-5 9 5v10l-9 5-9-5ZM3 7l9 5 9-5m-9 5v10M8 5l9 5',
'M3 5h18v16H3ZM8 2v6m8-6v6M3 11h18M9 16l2 2 4-4',
'M10 8l4-4a4.3 4.3 0 0 1 6 6l-4 4m-2 2-4 4a4.3 4.3 0 0 1-6-6l4-4m0 6 8-8',
'M7 7l-5 5 5 5m10-10 5 5-5 5M14 3l-4 18'
]


def render(lang):
    es = lang == 'es'
    title, accent, intro, before, after, labels, cta, reset, advance = (
        ('Del trabajo manual', 'al flujo conectado.', 'Elige un proceso y recorre el ejemplo paso a paso. Son datos ficticios. Nada se envía a sistemas externos.', 'Antes', 'Después', ('Entrada', 'Proceso', 'Resultado'), 'Solicitar una demostración', 'Volver al inicio', 'Siguiente paso')
        if es else
        ('From manual work', 'to connected workflows.', 'Choose a process and explore each step. The data is fictional. Nothing is sent to external systems.', 'Before', 'After', ('Input', 'Process', 'Result'), 'Request a demo', 'Start over', 'Next step'))
    cases = []
    for i, case in enumerate(_CASES[lang]):
        name, sector, problem, *steps, result = map(escape, case)
        a, b, *alternative = _ALTERNATES[lang][i]
        data = escape(dumps(alternative, ensure_ascii=False))
        caption = 'Prueba otro caso' if es else 'Try another scenario'
        stages = ''.join(f'<li><strong>{label}</strong><p>{step}</p></li>' for label, step in zip(labels, steps))
        cases.append(f'''<details class="lab-case" {'open' if not i else ''}>
          <summary><svg viewBox="0 0 24 24" aria-hidden="true"><path d="{_ICONS[i]}"/></svg>{name}</summary>
          <div class="lab-panel">
            <div class="lab-id"><span>0{i+1} / 07</span> {sector}</div>
            <p class="lab-compare"><b>{before}</b>{problem}</p>
            <div class="lab-track">
              <div class="lab-options" hidden role="group" aria-label="{caption}" data-alt="{data}">
                <span>{caption}</span>
                <button type="button" aria-pressed="true">{a}</button>
                <button type="button" aria-pressed="false">{b}</button>
              </div>
              <ol>{stages}</ol>
              <button type="button" hidden data-next="{advance}" data-reset="{reset}">{advance}</button>
            </div>
            <p class="lab-compare lab-after"><b>{after}</b><span>{result}</span></p>
          </div>
        </details>''')
    return f'''<section class="lab-section" id="lab" aria-labelledby="lab-title">
      <div class="wrap">
        <div class="lab-eyebrow">LogicGrit Automation Lab</div>
        <h2 id="lab-title">{title} <span>{accent}</span></h2>
        <p class="lab-intro">{intro}</p>
        <div class="lab-console">{''.join(cases)}</div>
        <a class="lab-cta" href="#contacto" data-interest="demo">{cta} <span aria-hidden="true" class="lg-arrow"></span></a>
      </div>
    </section>'''
