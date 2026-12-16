/* main.js */
(() => {
  const key = 'logicgrit-language';
  const offline = location.protocol === 'file:';
  if (offline) {
    for (const link of document.querySelectorAll('a[href$="/"]')) {
      if (link.hasAttribute('data-lang')) link.href += 'index.html';
      else if (link.getAttribute('href').startsWith('../')) link.href += 'offline.html';
    }
  }
  for (const link of document.querySelectorAll('[data-lang]')) {
    link.addEventListener('click', () => {
      if (location.hash && document.getElementById(location.hash.slice(1))) link.hash = location.hash;
      try { localStorage.setItem(key, link.dataset.lang); } catch { /* Storage may be disabled. */ }
    });
  }
  if (document.body.classList.contains('lg-root')) {
    let lang;
    try { lang = localStorage.getItem(key); } catch { /* Use browser language. */ }
    if (!['es', 'en'].includes(lang)) lang = /^es(-|$)/i.test(navigator.language) ? 'es' : 'en';
    location.replace(document.querySelector('[data-lang="' + lang + '"]').href);
    return;
  }
  const toggle = document.querySelector('.lg-toggle');
  const header = document.querySelector('.lg-header');
  const nav = document.querySelector('#lg-nav');
  const mobile = matchMedia('(max-width: 900px)');
  function menu(open) {
    toggle.hidden = !mobile.matches;
    toggle.setAttribute('aria-expanded', String(open));
    nav.hidden = mobile.matches && !open;
  }
  header.classList.add('enhanced');
  menu(false);
  toggle.addEventListener('click', () => menu(nav.hidden));
  mobile.addEventListener('change', () => menu(false));
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && mobile.matches && !nav.hidden) {
      menu(false);
      toggle.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!toggle.contains(event.target)) menu(false);
  });
  document.addEventListener('focusin', event => {
    if (!header.contains(event.target)) menu(false);
  });
  const reduced = matchMedia('(prefers-reduced-motion: reduce)');
  if ('IntersectionObserver' in window && !reduced.matches) {
    const reveal = new IntersectionObserver(entries => {
      for (const entry of entries) {
        if (entry.isIntersecting) {
          entry.target.classList.add('lg-arrival');
          reveal.unobserve(entry.target);
        }
      }
    });
    document.querySelectorAll('section h2, #proceso ol, .lg-inquiry').forEach(node => reveal.observe(node));
  }
})();

/* orbita.js */
(() => {
  const orbit = document.querySelector('.orb-demo');
  if (!orbit) return;
  const nodes = [...orbit.querySelectorAll('.orb-node')];
  const wires = orbit.querySelectorAll('.orb-link');
  const status = orbit.querySelector('#orb-status');
  const steps = [...status.children];
  const controls = orbit.querySelector('.orb-controls');
  const [prev, next] = controls.querySelectorAll('button');
  const count = orbit.querySelector('.orb-count');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let step = 0, visible = true, interval;

  function select(index) {
    step = (index + nodes.length) % nodes.length;
    count.textContent = '0' + (step + 1) + ' / 0' + nodes.length;
    nodes.forEach((node, i) => {
      node.setAttribute('aria-pressed', String(step === i));
      wires[i].classList.toggle('active', step === i);
      steps[i].hidden = step !== i;
    });
  }
  function syncPlayback() {
    clearInterval(interval);
    const active = !reduce.matches && !document.hidden && visible;
    orbit.classList.toggle('orb-running', active);
    status.setAttribute('aria-live', reduce.matches ? 'polite' : 'off');
    if (active) interval = setInterval(() => select(step + 1), 4200);
  }
  function manual(index) {
    select(index);
    // Give the selected message a full interval without restarting the animation.
    syncPlayback();
  }
  nodes.forEach((node, index) => {
    node.disabled = false;
    node.addEventListener('click', () => manual(index));
    node.addEventListener('keydown', event => {
      const delta = { ArrowLeft:-1, ArrowRight:1 }[event.key];
      if (!delta) return;
      event.preventDefault();
      manual(index + delta);
      nodes[step].focus();
    });
  });
  prev.addEventListener('click', () => manual(step - 1));
  next.addEventListener('click', () => manual(step + 1));
  reduce.addEventListener('change', syncPlayback);
  document.addEventListener('visibilitychange', syncPlayback);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      syncPlayback();
    }, { threshold: 0.1 }).observe(orbit);
  }
  controls.hidden = false;
  orbit.classList.add('orb-ready');
  select(0);
  syncPlayback();
})();

/* lab.js */
(() => {
  const root = document.querySelector('.lab-console');
  if (!root) return;
  const menu = document.createElement('div');
  menu.className = 'lab-menu';
  const panels = document.createElement('div');
  const choices = Array.from(root.querySelectorAll('.lab-case'), (item, index) => {
    const choice = document.createElement('button');
    choice.type = 'button';
    choice.append(...item.querySelector('summary').childNodes);
    const panel = item.querySelector('.lab-panel');
    panel.id = 'lab-example-' + index;
    choice.setAttribute('aria-controls', panel.id);
    choice.setAttribute('aria-pressed', String(index === 0));
    panel.hidden = index !== 0;
    const next = panel.querySelector('[data-next]');
    const list = panel.querySelector('ol');
    list.setAttribute('aria-live', 'polite');
    list.setAttribute('aria-atomic', 'true');
    const show = step => {
      Array.from(list.children).forEach((li, i) => {
        li.classList.toggle('lab-lit', i <= step);
        li.querySelector('p').hidden = i !== step;
        if (i === step) li.setAttribute('aria-current', 'step');
        else li.removeAttribute('aria-current');
      });
      next.textContent = step === 2 ? next.dataset.reset : next.dataset.next;
    };
    let step = 0;
    const options = panel.querySelector('.lab-options');
    const fields = [...list.querySelectorAll('p'), panel.querySelector('.lab-after span')];
    const examples = [fields.map(el => el.textContent), JSON.parse(options.dataset.alt)];
    const variants = options.querySelectorAll('button');
    variants.forEach((button, variant) => {
      button.addEventListener('click', () => {
        if (button.getAttribute('aria-pressed') === 'true') return;
        variants.forEach(el => el.setAttribute('aria-pressed', String(el === button)));
        fields.forEach((el, i) => { el.textContent = examples[variant][i]; });
        step = 0;
        show(step);
      });
    });
    options.hidden = false;
    show(step);
    next.hidden = false;
    next.addEventListener('click', () => {
      step = (step + 1) % 3;
      show(step);
    });
    choice.addEventListener('click', () => {
      choices.forEach(entry => {
        entry.choice.setAttribute('aria-pressed', String(entry.choice === choice));
        entry.panel.hidden = entry.choice !== choice;
      });
    });
    menu.append(choice);
    panels.append(panel);
    return {choice, panel};
  });
  root.replaceChildren(menu, panels);
  root.classList.add('lab-ready');
})();

/* contacto.js */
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
