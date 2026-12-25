(() => {
  const form = document.getElementById('inquiry');
  if (!form) return;
  const f = form.elements;
  const t = (es, en) => document.documentElement.lang === 'es' ? es : en;
  const trial = form.dataset.test === 'true';
  const button = form.querySelector('[type=submit]');
  const status = form.querySelector('[role=status]');
  const optional = form.querySelector('details');
  const unavailable = t('No pudimos confirmar el registro. Reintenta con los mismos datos o escríbenos por correo.',
    'We could not confirm receipt. Please retry with the same details or email us.');
  const testEmail = t('Para esta prueba utiliza demo@example.com.', 'Please use demo@example.com for this test.');
  const invalid = t('Revisa los datos de contacto y los campos obligatorios.', 'Check your contact details and the required fields.');
  const responses = {
    test_email: testEmail, invalid,
    challenge: t('Completa la verificación de seguridad y vuelve a intentarlo.', 'Complete the security check and try again.'),
    limit: t('Demasiados intentos. Inténtalo más tarde.', 'Too many attempts. Please try again later.'),
    conflict: t('Los datos han cambiado. Revisa tu solicitud y vuelve a intentarlo.', 'Details have changed. Review your request and try again.')
  };
  let pending = false, previous, requestId;

  // No adapters, storage, pixels or vendor calls. The future consent manager
  // must independently authorize measurement before any event can be emitted.
  function conversion(channel) {
    if (trial || window.logicGritConsent?.measurement !== true) return;
    window.dispatchEvent(new CustomEvent('logicgrit:conversion', {
      detail: {channel, language: document.documentElement.lang}
    }));
  }
  document.querySelectorAll('.lg-direct a').forEach(link => link.addEventListener('click', () =>
    conversion(link.protocol === 'mailto:' ? 'email_click' : 'whatsapp_click')));
  document.querySelectorAll('a[data-interest]').forEach(link => link.addEventListener('click', () => {
    if (pending) return;
    f.interest.value = link.dataset.interest;
    if (link.dataset.service) f.service.value = link.dataset.service;
    status.textContent = '';
  }));
  function source() {
    const values = {path: location.pathname, referrer: ''};
    if (document.referrer) {
      const ref = new URL(document.referrer);
      if (ref.origin !== location.origin) values.referrer = ref.hostname;
    }
    const params = new URLSearchParams(location.search);
    for (const key of ['utm_source','utm_medium','utm_campaign','utm_term','utm_content']) {
      const v = params.get(key);
      if (v && /^[\p{L}\p{N}_ .~-]{1,100}$/u.test(v)) values[key] = v;
    }
    return values;
  }
  function check() {
    const email = f.email.value.trim();
    const phone = f.phone.value.trim();
    const digits = phone.replace(/\D/g, '').length;
    f.goal.setCustomValidity(f.goal.value.trim() ? '' : t('Describe tu necesidad.', 'Describe your needs.'));
    f.email.setCustomValidity(!/^[A-Za-z0-9_+%.'-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)+$/.test(email)
      ? t('Escribe un correo válido.', 'Enter a valid email address.')
      : trial && !/(@example\.(com|net|org)|\.(invalid|test))$/i.test(email) ? testEmail : '');
    f.phone.setCustomValidity(phone && (!/^\+?[0-9 ().-]+$/.test(phone) || digits < 7 || digits > 15)
      ? t('Usa de 7 a 15 dígitos.', 'Use 7 to 15 digits.') : '');
    f.currency.required = Boolean(f.budget.value);
    f.budget.required = Boolean(f.currency.value);
    f.budget.setCustomValidity(f.budget.value && !/^[0-9]{1,12}(\.[0-9]{1,2})?$/.test(f.budget.value)
      ? t('Escribe un importe con hasta dos decimales.', 'Enter an amount with up to two decimals.') : '');
    const bad = form.querySelector(':invalid');
    if (bad && optional.contains(bad)) optional.open = true;
    return form.reportValidity();
  }
  form.noValidate = true;
  button.disabled = false;
  form.addEventListener('input', () => { if (!pending) status.textContent = ''; });
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (pending || !check()) return;
    const data = Object.fromEntries(new FormData(form));
    data.currency = data.currency.toUpperCase();
    Object.assign(data, {version: 1, test: trial, consent: f.consent.checked, source: source()});
    const challenge = data['cf-turnstile-response'];
    delete data['cf-turnstile-response'];
    const widget = form.querySelector('.cf-turnstile');
    if (widget && !challenge) { status.textContent = responses.challenge; return; }
    const encoded = JSON.stringify(data);
    if (!crypto.randomUUID) { status.textContent = unavailable; return; }
    if (encoded !== previous) {
      requestId = crypto.randomUUID();
      previous = encoded;
    }
    pending = true;
    for (const field of f) field.disabled = true;
    status.textContent = t('Registrando…', 'Saving…');
    const abort = new AbortController();
    const timer = setTimeout(() => abort.abort(), 15000);
    try {
      const response = await fetch(form.action, {
        method: 'POST', credentials: 'same-origin', redirect: 'error', signal: abort.signal,
        headers: {'Content-Type':'application/json', 'Idempotency-Key':requestId},
        body: JSON.stringify({...data, id: requestId, ...(widget ? {turnstile_token: challenge} : {})})
      });
      const result = await response.json();
      if (response.status !== 201 || result.stored !== true || result.test !== trial ||
          !/^[a-f0-9]{8}-[a-f0-9]{4}-4[a-f0-9]{3}-[89ab][a-f0-9]{3}-[a-f0-9]{12}$/.test(result.id)) {
        status.textContent = Object.hasOwn(responses, result.error) ? responses[result.error] : unavailable;
        return;
      }
      status.textContent = (trial
        ? t('Prueba guardada en el entorno local. Sin envío de mensajes. Referencia ', 'Test stored locally. No messages sent. Reference ')
        : t('Recibimos tu solicitud. Referencia ', 'Your inquiry has been received. Reference ')) + result.id;
      form.reset();
      previous = undefined;
      conversion('inquiry_stored');
    } catch {
      status.textContent = unavailable;
    } finally {
      clearTimeout(timer);
      pending = false;
      for (const field of f) field.disabled = false;
      if (widget && window.turnstile) window.turnstile.reset(widget);
    }
  });
})();
