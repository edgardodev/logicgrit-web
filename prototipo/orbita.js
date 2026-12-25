(() => {
  const orbit = document.querySelector('.orb-demo');
  if (!orbit) return;
  const nodes = [...orbit.querySelectorAll('.orb-node')];
  const signals = orbit.querySelectorAll('.orb-signal path');
  const wires = orbit.querySelectorAll('.orb-link');
  const steps = [...orbit.querySelector('#orb-status').children];
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let step = 0, visible = true, hovered = false, focused = false, interval;

  function select(index) {
    step = (index + nodes.length) % nodes.length;
    const staticView = reduce.matches;
    orbit.classList.toggle('orb-static', staticView);
    nodes.forEach((node, i) => {
      const active = !staticView && step === i;
      node.classList.toggle('active', active);
      signals[i].classList.toggle('active', active);
      wires[i].classList.toggle('active', active);
      steps[i].classList.toggle('active', active);
      if (staticView || active) steps[i].removeAttribute('aria-hidden');
      else steps[i].setAttribute('aria-hidden', 'true');
    });
  }
  function syncPlayback() {
    clearInterval(interval);
    const active = !reduce.matches && !document.hidden && visible && !hovered && !focused;
    orbit.classList.toggle('orb-running', active);
    if (active) interval = setInterval(() => select(step + 1), 4200);
  }
  reduce.addEventListener('change', () => { select(step); syncPlayback(); });
  document.addEventListener('visibilitychange', syncPlayback);
  orbit.addEventListener('pointerenter', event => {
    if (event.pointerType === 'mouse') { hovered = true; syncPlayback(); }
  });
  orbit.addEventListener('pointerleave', () => { hovered = false; syncPlayback(); });
  orbit.addEventListener('focusin', () => { focused = true; syncPlayback(); });
  orbit.addEventListener('focusout', event => {
    if (!orbit.contains(event.relatedTarget)) { focused = false; syncPlayback(); }
  });
  if ('IntersectionObserver' in window) {
    new IntersectionObserver(([entry]) => {
      visible = entry.isIntersecting;
      syncPlayback();
    }, { threshold: 0.1 }).observe(orbit);
  }
  orbit.classList.add('orb-ready');
  select(0);
  syncPlayback();
})();
