"""Text-only templates. Recipient roles are resolved inside the authorized n8n flow."""
from contract import SERVICES


def message(kind, lead, attempts):
    english = lead['language'] == 'en'
    def t(es, en):
        return en if english else es
    ref = lead['id']
    service = SERVICES[lead['service']][int(english)]
    if kind == 'customer':
        subject = t('Recibimos tu consulta', 'We received your inquiry')
        text = t(f"Hola, {lead['name']}.\n\nGracias por contactar a LogicGrit sobre {service}. "
                 "Nuestro equipo revisará tu solicitud. Puedes responder a este correo para añadir información.",
                 f"Hello {lead['name']},\n\nThank you for contacting LogicGrit about {service}. "
                 "Our team will review your inquiry. You can reply to this email to add details.")
    elif kind == 'staff':
        subject = t('Nueva solicitud comercial', 'New business inquiry')
        text = t('Solicitud registrada en el CRM. Consulta la ficha para ver los datos del cliente.',
                 'Inquiry recorded in the CRM. Open the record for customer details.')
        text += f"\n{service} · {lead['language'].upper()}"
    elif kind == 'admin':
        subject = t('Revisar sincronización del CRM', 'CRM synchronization needs attention')
        text = t(f'La solicitud sigue almacenada tras {attempts} intento(s). Revisa la cola antes de reintentar.',
                 f'The inquiry remains stored after {attempts} attempt(s). Check the queue before retrying.')
    else:
        raise ValueError('invalid role')
    return {'recipient': lead['email'] if kind == 'customer' else kind,
            'subject': 'LogicGrit · ' + subject, 'text': text + '\n\n' + t('Referencia', 'Reference') + ' ' + ref}
