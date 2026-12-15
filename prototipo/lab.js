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
