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
