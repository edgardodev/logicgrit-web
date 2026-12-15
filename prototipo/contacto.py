"""Local-only bilingual contact prototype."""


def render(lang):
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
        ("web", "Web y comercio electrónico", "Web and e-commerce"),
        ("automation", "Automatización", "Automation"),
        ("ai", "Inteligencia artificial", "Artificial intelligence"),
        ("crm", "CRM y gestión empresarial", "CRM and business systems"),
        ("integration", "Integraciones", "Integrations"),
        ("support", "Infraestructura y soporte", "Infrastructure and support"),
        ("agency", "Desarrollo para agencias", "White label development"),
    ])
    privacy = f'<a href="../politica-de-privacidad/">{t("Política de privacidad", "Privacy policy (ES)")}</a>'
    return f"""
<section id="contacto" aria-labelledby="lg-contact-title">
  <div class="wrap lg-contact-grid">
    <div>
      <div class="lg-contact-label">{t('Contacto', 'Contact')}</div>
      <h2 id="lg-contact-title">{t('¿Qué vamos a construir', 'What will we build')} <span>{t('juntos?', 'together?')}</span></h2>
      <p>{t('Cuéntanos qué quieres cambiar en tu negocio. Para hablar con el equipo, elige un canal directo.', 'Tell us what you want to change in your business. To reach the team, choose a direct channel.')}</p>
      <div class="lg-direct">
        <a href="mailto:contacto@logicgrit.com">contacto@logicgrit.com <span aria-hidden="true" class="lg-arrow"></span></a>
        <a href="https://wa.me/573104620827" target="_blank" rel="noopener noreferrer">WhatsApp · +57 310 462 0827 <span aria-hidden="true" class="lg-arrow"></span></a>
      </div>
      <small>{t('Estos enlaces abren tu correo o WhatsApp fuera del prototipo. No incluyen los datos del formulario.', 'These links open your email app or WhatsApp outside the prototype. Form details are not included.')}</small>
    </div>
    <div class="lg-inquiry" role="form" aria-labelledby="lg-sim" aria-describedby="lg-sim-note">
      <strong id="lg-sim">{t('Simulador de solicitud', 'Request simulator')}</strong>
      <small id="lg-sim-note">{t('Usa datos ficticios. Nada se envía ni se guarda en el CRM. * Campo obligatorio.', 'Use fictional details. Nothing is sent or saved to the CRM. * Required field.')}</small>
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
      <label class="lg-full lg-check"><input type="checkbox" name="consent" required><span>{t('Simulo autorizar el tratamiento de datos.', 'I am simulating consent to data processing.')} * {privacy}</span></label>
      <button class="lg-full" type="button" hidden>{t('Validar simulación', 'Validate simulation')} <span aria-hidden="true">→</span></button>
      <noscript class="lg-full">{t('Activa JavaScript para validar el ejemplo.', 'Enable JavaScript to validate the example.')}</noscript>
      <div class="lg-full" role="status" data-valid="{t('Ejemplo válido. No se envió ni registró la solicitud.', 'Valid example. No request was sent or recorded.')}"></div>
    </div>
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
