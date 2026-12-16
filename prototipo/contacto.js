(() => {
  const panel = document.querySelector('.lg-inquiry');
  if (!panel) return;
  const interest = panel.querySelector('[name="interest"]');
  const goal = panel.querySelector('textarea');
  const status = panel.querySelector('[role="status"]');
  const button = panel.querySelector('button');
  const optional = panel.querySelector('details');
  const summary = panel.querySelector('.lg-summary');
  const clearSummary = () => {
    summary.hidden = true;
    summary.value = '';
    status.textContent = '';
  };
  button.hidden = false;

  panel.addEventListener('input', () => {
    clearSummary();
    goal.setCustomValidity('');
  });
  document.querySelectorAll('a[href="#contacto"][data-interest]').forEach(link => {
    link.addEventListener('click', () => {
      if (Array.from(interest.options).some(option => option.value === link.dataset.interest)) {
        interest.value = link.dataset.interest;
        if (link.dataset.service) panel.querySelector('[name="service"]').value = link.dataset.service;
        clearSummary();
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
    summary.value = Array.from(panel.querySelectorAll('[name]:not([type=checkbox])'))
      .filter(field => field.value.trim())
      .map(field => {
        const label = field.labels[0].firstChild.textContent.replace('*','').trim();
        const value = field.selectedOptions ? field.selectedOptions[0].text : field.value.trim();
        return label + ': ' + value;
      }).join('\n');
    summary.hidden = false;
    status.textContent = status.dataset.valid;
    summary.focus();
    summary.select();
  });
})();
