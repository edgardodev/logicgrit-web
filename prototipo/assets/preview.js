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

// Keep decorative diagrams still outside the viewport.
(() => {
  const scenes = document.querySelectorAll('[data-motion]');
  if (!('IntersectionObserver' in window)) return;
  const observer = new IntersectionObserver(entries => {
    for (const entry of entries) entry.target.classList.toggle('in-view', entry.isIntersecting);
  });
  scenes.forEach(scene => observer.observe(scene));
})();

/* orbita.js */
(() => {
  const orbit = document.querySelector('.orb-demo');
  if (!orbit) return;
  const nodes = [...orbit.querySelectorAll('.orb-node')];
  const signals = orbit.querySelectorAll('.orb-signal path');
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
      signals[i].classList.toggle('active', step === i);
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
  const shell = document.querySelector('.lab-shell');
  if (!shell) return;
  const root = shell.querySelector('.lab-console');
  const player = shell.querySelector('.lab-player');
  const play = player.querySelector('.lab-play');
  const seek = [...player.querySelectorAll('.lab-seek button')];
  const live = shell.querySelector('.lab-announcement');
  const menu = document.createElement('div');
  const picker = document.createElement('select');
  const panels = document.createElement('div');
  const spanish = document.documentElement.lang === 'es';
  const label = spanish ? 'Proceso' : 'Process';
  menu.className = 'lab-menu';
  menu.setAttribute('role', 'group');
  menu.setAttribute('aria-label', label);
  picker.setAttribute('aria-label', label);
  picker.className = 'lab-picker';

  // Preserve native details for non-scripted browsers. Reuse their content here.
  const cases = [...root.querySelectorAll('.lab-case')].map(item => {
    const button = document.createElement('button');
    button.type = 'button';
    button.append(...item.querySelector('summary').childNodes);
    menu.append(button);
    picker.add(new Option(button.textContent, item.id));
    const panel = item.querySelector('.lab-panel');
    panel.id = item.id;
    panel.setAttribute('aria-label', button.textContent);
    panel.setAttribute('role', 'group');
    button.setAttribute('aria-controls', panel.id);
    panels.append(panel);
    const options = panel.querySelector('.lab-options');
    const variants = [...options.querySelectorAll('button')];
    const stations = [...panel.querySelectorAll('.lab-station')];
    const descriptions = stations.map(station => station.querySelector('p'));
    const fields = [...descriptions, panel.querySelector('.lab-benefit span')];
    const messages = [fields.map(field => field.textContent), JSON.parse(options.dataset.alt)];
    const values = [...panel.querySelectorAll('[data-other]')];
    const original = values.map(field => field.textContent);
    variants.forEach((option, i) => option.addEventListener('click', () => {
      if (option.getAttribute('aria-pressed') === 'true') return;
      variants.forEach(el => el.setAttribute('aria-pressed', String(el === option)));
      fields.forEach((el, j) => { el.textContent = messages[i][j]; });
      values.forEach((el, j) => { el.textContent = i ? el.dataset.other : original[j]; });
      reset();
    }));
    options.hidden = false;
    button.addEventListener('click', () => choose(panel.id));
    return {panel, button, stations, descriptions};
  });
  shell.querySelector('.lab-toolbar').append(picker);
  root.replaceChildren(menu, panels);
  root.classList.add('lab-ready');
  player.hidden = false;

  const duration = 3200;
  let current, step = 0, playAction = 'start', timer, startedAt, left = duration;
  function render() {
    play.querySelector('span').textContent = play.dataset[playAction];
    shell.dataset.playing = String(playAction === 'pause');
    current.stations.forEach((el, i) => {
      const waiting = i > step && ['pause', 'resume'].includes(playAction);
      el.classList.toggle('lab-waiting', waiting);
      el.classList.toggle('lab-lit', i <= step);
      el.classList.toggle('lab-active', i === step);
      el.classList.toggle('lab-past', i < step);
      seek[i].setAttribute('aria-pressed', String(i === step));
    });
    current.panel.classList.toggle('lab-done', step === 2);
    live.textContent = current.button.textContent + '. ' + current.descriptions[step].textContent
      + (step === 2 ? ' ' + current.panel.querySelector('.lab-benefit').textContent : '');
  }
  function reset(index = 0) {
    clearTimeout(timer);
    step = index;
    left = duration;
    playAction = step === 2 ? 'end' : step === 1 ? 'resume' : 'start';
    render();
  }
  function choose(id) {
    current = cases.find(entry => entry.panel.id === id) || cases[0];
    picker.value = current.panel.id;
    cases.forEach(entry => {
      entry.panel.hidden = entry !== current;
      entry.button.setAttribute('aria-pressed', String(entry === current));
    });
    reset();
  }
  function advance() {
    clearTimeout(timer);
    startedAt = performance.now();
    playAction = 'pause';
    render();
    timer = setTimeout(() => {
      reset(step + 1);
      if (step < 2) advance();
    }, left);
  }
  function pause() {
    if (playAction !== 'pause') return;
    clearTimeout(timer);
    left = Math.max(0, left - (performance.now() - startedAt));
    playAction = 'resume';
    render();
  }
  play.addEventListener('click', () => {
    if (playAction === 'pause') return pause();
    if (playAction === 'end') reset();
    advance();
  });
  player.querySelector('.lab-repeat').addEventListener('click', () => {
    reset();
    advance();
  });
  seek.forEach((button, i) => button.addEventListener('click', () => reset(i)));
  picker.addEventListener('change', () => choose(picker.value));
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      if (!entry.isIntersecting) pause();
    }).observe(shell);
  }
  function openExample() {
    const id = location.hash.slice(1);
    if (cases.some(entry => entry.panel.id === id)) {
      choose(id);
      shell.scrollIntoView({block:'start'});
    }
  }
  choose(cases[0].panel.id);
  // The same service link may be used again after exploring another case.
  document.querySelectorAll('a[href^="#demo-"]').forEach(link => {
    link.addEventListener('click', event => {
      if (link.hash === location.hash && !event.ctrlKey && !event.metaKey && !event.shiftKey) {
        event.preventDefault();
        openExample();
      }
    });
  });
  window.addEventListener('hashchange', openExample);
  openExample();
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
