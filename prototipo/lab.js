(() => {
  const shell = document.querySelector('.lab-shell');
  if (!shell) return;
  const root = shell.querySelector('.lab-console');
  const player = shell.querySelector('.lab-player');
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
  // Display the active case without consuming its option. Picking it again
  // must fire change on mobile, including the initially displayed case.
  const currentLabel = new Option('', '');
  currentLabel.hidden = true;
  currentLabel.disabled = true;
  picker.add(currentLabel);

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
      variants.forEach(el => el.setAttribute('aria-pressed', String(el === option)));
      fields.forEach((el, j) => { el.textContent = messages[i][j]; });
      values.forEach((el, j) => { el.textContent = i ? el.dataset.other : original[j]; });
      restart();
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
  let current, timer, step = 0, automatic = false, visible = true;

  function schedule() {
    clearTimeout(timer);
    const playing = automatic && visible && !document.hidden;
    shell.dataset.playing = String(playing);
    if (playing) timer = setTimeout(() => showStep(step + 1, true), duration);
  }

  function showStep(index, run = false) {
    step = index;
    const done = step === current.stations.length - 1;
    automatic = run && !done;
    current.stations.forEach((el, i) => {
      el.classList.toggle('lab-waiting', automatic && i > step);
      el.classList.toggle('lab-lit', i <= step);
      el.classList.toggle('lab-active', i === step);
      el.classList.toggle('lab-past', i < step);
      seek[i].setAttribute('aria-pressed', String(i === step));
    });
    current.panel.classList.toggle('lab-done', done);
    live.textContent = current.button.textContent + '. ' + current.descriptions[step].textContent
      + (done ? ' ' + current.panel.querySelector('.lab-benefit').textContent : '');
    schedule();
  }

  function restart() {
    showStep(0, true);
  }

  function choose(id, run = true) {
    current = cases.find(entry => entry.panel.id === id) || cases[0];
    currentLabel.text = current.button.textContent;
    picker.value = current.panel.id;
    cases.forEach(entry => {
      entry.panel.hidden = entry !== current;
      entry.button.setAttribute('aria-pressed', String(entry === current));
    });
    showStep(0, run);
  }

  player.querySelector('.lab-repeat').addEventListener('click', restart);
  seek.forEach((button, i) => button.addEventListener('click', () => showStep(i)));
  picker.addEventListener('pointerdown', () => { picker.selectedIndex = 0; });
  picker.addEventListener('keydown', event => {
    picker.value = current.panel.id;
    if (event.key === 'Enter' || event.key === ' ') picker.selectedIndex = 0;
  });
  picker.addEventListener('blur', () => { picker.value = current.panel.id; });
  picker.addEventListener('change', () => choose(picker.value));
  document.addEventListener('visibilitychange', schedule);
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      schedule();
    }).observe(shell);
  }
  function openExample() {
    const id = location.hash.slice(1);
    if (cases.some(entry => entry.panel.id === id)) {
      choose(id);
      shell.scrollIntoView({block:'start'});
    }
  }
  choose(cases[0].panel.id, false);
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
