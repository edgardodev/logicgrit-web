"""Local-only bilingual contact prototype."""


def render(lang, form=None):
    def t(es, en):
        return es if lang == "es" else en

    def choices(rows):
        return "".join(f'<option value="{key}">{t(es, en)}</option>'
                       for key, es, en in rows)

    intents = choices([
        ("quote", "Solicitar cotización", "Request a quote"),
        ("project", "Presentar proyecto", "Pitch a project"),
        ("demo", "Solicitar demostración", "Request a demo"),
        ("partner", "Proponer una alianza", "Discuss a partnership"),
    ])
    services = choices([
        ("advice", "Necesito orientación", "I need advice"),
        ("software", "Software a medida", "Custom software"),
        ("web", "Web, comercio electrónico y SaaS", "Web, e-commerce and SaaS"),
        ("automation", "Automatización", "Automation"),
        ("ai", "Inteligencia artificial", "Artificial intelligence"),
        ("crm", "CRM y gestión empresarial", "CRM and business systems"),
        ("integration", "Integraciones", "Integrations"),
        ("support", "Infraestructura y soporte", "Infrastructure and support"),
        ("agency", "Desarrollo para agencias", "White label development"),
    ])
    privacy = f'<a href="../politica-de-privacidad/">{t("Política de privacidad", "Privacy policy (ES)")}</a>'
    inquiry = form if form is not None else f"""    <div class="lg-inquiry" role="form" aria-labelledby="lg-sim" aria-describedby="lg-sim-note">
      <strong id="lg-sim">{t('Prepara tu consulta', 'Prepare your inquiry')}</strong>
      <small id="lg-sim-note">{t('Crea un resumen para compartir por el canal que prefieras. * Campo obligatorio.', 'Create a summary to share through your preferred channel. * Required field.')}</small>
      <label>{t('Quiero', 'I want to')}<select name="interest">{intents}</select></label>
      <label>{t('Servicio', 'Service')}<select name="service">{services}</select></label>
      <label>{t('Nombre', 'Name')} *<input name="name" autocomplete="off" maxlength="100" required pattern=".*\\S.*"></label>
      <label>{t('Correo electrónico', 'Email')} *<input type="email" name="email" autocomplete="off" maxlength="254" required></label>
      <label class="lg-full">{t('¿Qué necesitas resolver?', 'What do you need help with?')} *
        <textarea name="goal" required rows="3" autocomplete="off" maxlength="2000" placeholder="{t('Hoy hacemos esto a mano…', 'Today we do this manually…')}"></textarea>
      </label>
      <details class="lg-full">
        <summary>{t('Añadir detalles opcionales', 'Add optional details')}</summary>
        <div>
          <label>{t('Empresa', 'Company')}<input name="company" autocomplete="off" maxlength="120"></label>
          <label>{t('País', 'Country')}<input name="country" autocomplete="off" maxlength="80"></label>
          <label>{t('Teléfono / WhatsApp', 'Phone / WhatsApp')}<input type="tel" name="phone" autocomplete="off" maxlength="30"></label>
          <label>{t('Idioma de contacto', 'Preferred language')}<select name="language">
            <option value="es" {'selected' if lang == 'es' else ''}>Español</option>
            <option value="en" {'selected' if lang == 'en' else ''}>English</option>
          </select></label>
          <label>{t('Presupuesto estimado', 'Estimated budget')}<input type="number" name="budget" min="0" step="any" autocomplete="off"></label>
          <label>{t('Moneda', 'Currency')}<input name="currency" placeholder="COP, USD, EUR…" maxlength="3" pattern="[a-zA-Z]{{3}}" autocomplete="off"></label>
          <label class="lg-full">{t('Plazo estimado', 'Estimated timeline')}<input name="timeline" autocomplete="off" maxlength="100"></label>
        </div>
      </details>
      <label class="lg-full lg-check"><input type="checkbox" name="consent" required><span>{t('He leído la', 'I have read the')} {privacy} *</span></label>
      <button class="lg-full" type="button" hidden>{t('Generar resumen', 'Create summary')} <span aria-hidden="true">→</span></button>
      <noscript class="lg-full">{t('Activa JavaScript para generar el resumen.', 'Enable JavaScript to create your summary.')}</noscript>
      <textarea class="lg-full lg-summary" aria-label="{t('Resumen de tu consulta','Inquiry summary')}" readonly hidden rows="7"></textarea>
      <div class="lg-full" role="status" data-valid="{t('Copia este resumen y compártelo por correo o WhatsApp.', 'Copy this summary and share it by email or WhatsApp.')}"></div>
    </div>"""
    return f"""
<section id="contacto" aria-labelledby="lg-contact-title">
  <div class="wrap lg-contact-grid">
    <div>
      <div class="lg-contact-label">{t('Contacto', 'Contact')}</div>
      <h2 id="lg-contact-title">{t('¿Qué vamos a construir', 'What will we build')} <span>{t('juntos?', 'together?')}</span></h2>
      <p>{t('Cuéntanos qué quieres mejorar en tu negocio. Escríbenos por correo o WhatsApp.', 'Tell us what you want to improve in your business. Reach us by email or WhatsApp.')}</p>
      <div class="lg-direct">
        <a href="mailto:contacto@logicgrit.com" aria-label="{t('Enviar un correo a LogicGrit','Email LogicGrit')}">
          <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="3"/><path d="m3 6 9 7 9-7"/></svg>
          {t('Correo', 'Email')}
        </a>
        <a href="https://wa.me/573104620827" target="_blank" rel="noopener noreferrer" aria-label="{t('Hablar con LogicGrit por WhatsApp','Chat with LogicGrit on WhatsApp')}">
          <svg viewBox="0 0 24 24" aria-hidden="true">
        <path
          d="M20.52 3.48A11.82 11.82 0 0 0 12.07 0C5.47 0 .1 5.37.1 11.97c0 2.11.55 4.17 1.6 5.98L0 24l6.2-1.62a11.96 11.96 0 0 0 5.86 1.49h.01c6.6 0 11.97-5.37 11.97-11.97 0-3.2-1.25-6.2-3.52-8.42ZM12.07 21.85h-.01a9.89 9.89 0 0 1-5.03-1.38l-.36-.21-3.68.96.98-3.59-.23-.37a9.9 9.9 0 1 1 8.33 4.59Zm5.43-7.41c-.3-.15-1.76-.87-2.03-.97-.27-.1-.47-.15-.67.15-.2.3-.77.97-.94 1.17-.17.2-.35.22-.65.07-.3-.15-1.25-.46-2.38-1.47a8.9 8.9 0 0 1-1.65-2.05c-.17-.3-.02-.46.13-.6.13-.13.3-.35.45-.52.15-.17.2-.3.3-.5.1-.2.05-.37-.02-.52-.08-.15-.67-1.61-.92-2.21-.24-.58-.49-.5-.67-.51h-.57c-.2 0-.52.08-.8.37-.27.3-1.04 1.02-1.04 2.49s1.07 2.89 1.22 3.09c.15.2 2.11 3.22 5.11 4.52.71.31 1.27.49 1.71.63.72.23 1.37.2 1.89.12.58-.09 1.76-.72 2.01-1.42.25-.7.25-1.3.17-1.42-.07-.13-.27-.2-.57-.35Z" />
      </svg> WhatsApp
        </a>
      </div>
    </div>
{inquiry}
  </div>
</section>
<footer class="lg-foot">
  <div class="wrap">
    <div><img src="../assets/logicgrit-logo.webp" alt="" width="48" height="48" loading="lazy"><strong>LogicGrit</strong> <span>BUILD SMARTER. SCALE FASTER.</span></div>
    <div>{privacy}<a href="../eliminacion-de-datos/">{t('Eliminación de datos', 'Data deletion (ES)')}</a><a href="#contacto">{t('Contacto', 'Contact')}</a></div>
    <small>© LogicGrit. {t('Todos los derechos reservados. LogicGrit es el nombre comercial de Edgardo Luis Florez Otero, persona natural comerciante registrada en Colombia.', 'All rights reserved. LogicGrit is the trade name of Edgardo Luis Florez Otero, an individual registered as a merchant in Colombia.')}</small>
    <small>{t('Integraciones sujetas a disponibilidad técnica, permisos, APIs y políticas de cada plataforma.', 'Integrations depend on technical availability, permissions, APIs and each platform’s policies.')}</small>
  </div>
</footer>"""
