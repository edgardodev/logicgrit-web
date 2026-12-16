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
