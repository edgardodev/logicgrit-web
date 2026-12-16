"""v1 wire format. No application or network side effects."""
import re
import uuid

INTEREST = {
    'quote': ('Solicitar cotización', 'Request a quote'),
    'project': ('Presentar proyecto', 'Discuss a project'),
    'demo': ('Solicitar demostración', 'Request a demo'),
    'partner': ('Proponer una alianza', 'Discuss a partnership'),
}
SERVICES = {
    'advice': ('Necesito orientación', 'I need advice'),
    'software': ('Software a medida', 'Custom software'),
    'automation': ('Automatización empresarial', 'Business automation'),
    'n8n': ('Automatización con n8n', 'n8n automation'),
    'ai': ('Inteligencia artificial', 'Artificial intelligence'),
    'web': ('Web y SaaS', 'Web and SaaS'),
    'crm': ('CRM e integraciones API', 'CRM and API integration'),
    'support': ('Infraestructura tecnológica', 'IT infrastructure'),
    'agency': ('Desarrollo de marca blanca', 'White-label development'),
}
LIMITS = {'name': 100, 'company': 120, 'email': 254, 'phone': 30, 'country': 80,
          'goal': 2000, 'budget': 16, 'currency': 3, 'timeline': 100}
CAMPAIGN = ('utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content')
FIELDS = set(LIMITS) | {'id', 'version', 'interest', 'service', 'language', 'consent', 'source'}
EMAIL = re.compile(r"[a-zA-Z0-9_+%.'-]+@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")
TEST_DOMAINS = {'example.com', 'example.org', 'example.net'}


class Invalid(ValueError):
    pass


def clean(value, limit, multiline=False):
    if not isinstance(value, str) or len(value) > limit:
        raise Invalid('invalid')
    if multiline:
        value = value.replace('\r\n', '\n')
    if any(ord(c) < 32 and not (multiline and c == '\n') or ord(c) == 127 for c in value):
        raise Invalid('invalid')
    return value.strip()


def validate(data, trial):
    if not isinstance(data, dict) or set(data) != FIELDS or data['consent'] is not True:
        raise Invalid('invalid')
    if type(data['version']) is not int or data['version'] != 1:
        raise Invalid('invalid')
    try:
        rid = uuid.UUID(clean(data['id'], 36))
    except ValueError:
        raise Invalid('invalid') from None
    if rid.version != 4 or str(rid) != data['id']:
        raise Invalid('invalid')
    for key, options in [('language', ('es', 'en')), ('service', SERVICES), ('interest', INTEREST)]:
        if not isinstance(data[key], str) or data[key] not in options:
            raise Invalid('invalid')
    out = dict(data)
    for key, limit in LIMITS.items():
        out[key] = clean(data[key], limit, key == 'goal')
    out['email'] = out['email'].lower()
    if not out['name'] or not out['goal'] or not EMAIL.fullmatch(out['email']):
        raise Invalid('invalid')
    local, domain = out['email'].split('@')
    if (len(local) > 64 or local.startswith('.') or local.endswith('.') or '..' in local
            or any(len(label) > 63 or label.startswith('-') or label.endswith('-') for label in domain.split('.'))):
        raise Invalid('invalid')
    if trial and domain not in TEST_DOMAINS and not domain.endswith(('.invalid', '.test')):
        raise Invalid('test_email')
    if out['phone'] and (not re.fullmatch(r'\+?[0-9 ().-]+', out['phone'])
                         or not 7 <= sum(c.isdigit() for c in out['phone']) <= 15):
        raise Invalid('invalid')
    if out['budget'] or out['currency']:
        if not re.fullmatch(r'[0-9]{1,12}(?:\.[0-9]{1,2})?', out['budget']):
            raise Invalid('invalid')
        if not re.fullmatch('[A-Z]{3}', out['currency']):
            raise Invalid('invalid')
    source = out['source']
    if not isinstance(source, dict) or set(source) - {'path', 'referrer', *CAMPAIGN}:
        raise Invalid('invalid')
    if not re.fullmatch(r'/(?:[a-z0-9-]+/)*', clean(source.get('path'), 180)):
        raise Invalid('invalid')
    if not re.fullmatch(r'[A-Za-z0-9.-]*', clean(source.get('referrer'), 253)):
        raise Invalid('invalid')
    for key in CAMPAIGN:
        if key in source and not re.fullmatch(r'[\w .~-]{1,100}', clean(source[key], 100)):
            raise Invalid('invalid')
    return out
