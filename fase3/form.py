import os
import re

from contract import INTEREST, SERVICES


def site_key(trial):
    value = '' if trial else os.getenv('LG_TURNSTILE_SITE_KEY', '')
    if value and not re.fullmatch(r'[A-Za-z0-9_-]{10,100}', value):
        raise ValueError('Invalid public Turnstile site key')
    return value


def render(lang, trial, preset):
    def t(es, en):
        return es if lang == 'es' else en

    def options(items, selected):
        return ''.join(f'<option value="{key}" {"selected" if selected == key else ""}>{t(*label)}</option>'
                       for key, label in items.items())

    note = (t('Prueba privada. Usa solo datos de ejemplo y un correo como demo@example.com. La solicitud queda en la base de pruebas y no se envían mensajes.',
              'Private test. Use sample details and an address such as demo@example.com. Your request stays in the test database and no messages are sent.')
            if trial else t('Usaremos estos datos para atender tu consulta.', 'We use these details to respond to your inquiry.'))
    button = (t('Registrar prueba', 'Save test request') if trial else t('Enviar solicitud', 'Submit inquiry'))
    key = site_key(trial)
    widget = (f'<div class="lg-full cf-turnstile" data-sitekey="{key}" data-action="contact" '
              f'data-theme="dark" data-size="flexible" data-language="{lang}"></div>') if key else ''
    return f'''<form class="lg-inquiry" id="inquiry" data-test="{str(trial).lower()}" action="/api/requests" method="post" aria-labelledby="form-title" aria-describedby="form-note">
      <strong id="form-title">{t('Cuéntanos tu proyecto', 'Tell us about your project')}</strong>
      <small id="form-note">{note} {t('* Campo obligatorio.', '* Required field.')}</small>
      <label>{t('Quiero', 'I want to')}<select name="interest">{options(INTEREST, 'partner' if preset == 'agency' else 'quote')}</select></label>
      <label>{t('Servicio', 'Service')}<select name="service">{options(SERVICES, preset)}</select></label>
      <label>{t('Nombre', 'Name')} *<input name="name" autocomplete="name" maxlength="100" required pattern=".*\\S.*"></label>
      <label>{t('Correo electrónico', 'Email')} *<input type="email" name="email" autocomplete="email" maxlength="254" required></label>
      <label class="lg-full">{t('¿Qué necesitas resolver?', 'What do you need help with?')} *
        <textarea name="goal" required rows="3" maxlength="2000" placeholder="{t('Hoy hacemos esto a mano…', 'Today we do this manually…')}"></textarea>
      </label>
      <details class="lg-full">
        <summary>{t('Añadir detalles opcionales', 'Add optional details')}</summary>
        <div>
          <label>{t('Empresa', 'Company')}<input name="company" autocomplete="organization" maxlength="120"></label>
          <label>{t('País', 'Country')}<input name="country" autocomplete="country-name" maxlength="80"></label>
          <label>{t('Teléfono o WhatsApp', 'Phone or WhatsApp')}<input type="tel" name="phone" autocomplete="tel" maxlength="30"></label>
          <label>{t('Idioma de contacto', 'Preferred language')}<select name="language">
            {options({'es': ('Español', 'Español'), 'en': ('English', 'English')}, lang)}</select></label>
          <label>{t('Presupuesto estimado', 'Estimated budget')}<input type="number" name="budget" min="0" max="999999999999.99" step="0.01"></label>
          <label>{t('Moneda', 'Currency')}<input name="currency" placeholder="COP, USD, EUR…" maxlength="3" pattern="[a-zA-Z]{{3}}"></label>
          <label class="lg-full">{t('Plazo estimado', 'Estimated timeline')}<input name="timeline" maxlength="100"></label>
        </div>
      </details>
      <label class="trap" aria-hidden="true">Website<input type="text" name="website" tabindex="-1" autocomplete="off"></label>
      <label class="lg-full lg-check"><input type="checkbox" name="consent" required><span>{t(
          'Autorizo el tratamiento de mis datos para atender esta solicitud según la', 'I consent to the processing of my data to handle this request under the')}
        <a href="/politica-de-privacidad/" target="_blank" rel="noopener">{t('política de privacidad', 'privacy policy (Spanish)')}</a>. *</span></label>
      {widget}
      <button class="lg-full" type="submit" disabled>{button} <span aria-hidden="true">→</span></button>
      <noscript class="lg-full">{t('Activa JavaScript para enviar el formulario o usa el correo.', 'Enable JavaScript to submit this form or use email.')}</noscript>
      <div class="lg-full" role="status" aria-live="polite" aria-atomic="true"></div>
    </form>'''
