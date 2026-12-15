(() => {
  const panel = document.querySelector('.lg-inquiry');
  if (!panel) return;
  const interest = panel.querySelector('[name="interest"]');
  const goal = panel.querySelector('textarea');
  const status = panel.querySelector('[role="status"]');
  const button = panel.querySelector('button');
  const optional = panel.querySelector('details');
  button.hidden = false;

  panel.addEventListener('input', () => {
    status.textContent = '';
    goal.setCustomValidity('');
  });
  document.querySelectorAll('a[href="#contacto"][data-interest]').forEach(link => {
    link.addEventListener('click', () => {
      if (Array.from(interest.options).some(option => option.value === link.dataset.interest)) {
        interest.value = link.dataset.interest;
        if (link.dataset.service) panel.querySelector('[name="service"]').value = link.dataset.service;
        status.textContent = '';
      }
    });
  });

  button.addEventListener('click', () => {
    const es = document.documentElement.lang.startsWith('es');
    goal.setCustomValidity(goal.value.trim() ? '' : es ? 'Describe tu objetivo.' : 'Describe your goal.');
    for (const field of panel.querySelectorAll('input, select, textarea')) {
      if (!field.validity.valid) {
        if (optional.contains(field)) optional.open = true;
        field.reportValidity();
        return;
      }
    }
    status.textContent = status.dataset.valid;
  });
})();
