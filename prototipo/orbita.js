(() => {
  const orbit = document.querySelector('.orb-demo');
  if (!orbit) return;
  const nodes = [...orbit.querySelectorAll('.orb-node')];
  const wires = orbit.querySelectorAll('.orb-link');
  const status = orbit.querySelector('#orb-status');
  const steps = [...status.children];
  const controls = orbit.querySelector('.orb-controls');
  const [prev, play, next] = controls.querySelectorAll('button');
  const count = orbit.querySelector('.orb-count');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let step = 0, playing = !reduce.matches, visible = true, interval;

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
    const active = playing && !document.hidden && visible;
    play.setAttribute('aria-label', playing ? play.dataset.pause : play.dataset.play);
    orbit.classList.toggle('orb-playing', playing);
    orbit.classList.toggle('orb-running', active);
    status.setAttribute('aria-live', playing ? 'off' : 'polite');
    if (active) interval = setInterval(() => select(step + 1), 4200);
  }
  function manual(index) {
    playing = false;
    syncPlayback();
    select(index);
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
  play.addEventListener('click', () => {
    playing = !playing;
    syncPlayback();
  });
  prev.addEventListener('click', () => manual(step - 1));
  next.addEventListener('click', () => manual(step + 1));
  reduce.addEventListener('change', () => {
    if (reduce.matches) manual(step);
  });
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
