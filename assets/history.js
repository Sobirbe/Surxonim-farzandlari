(() => {
  const hub = document.querySelector('.chron-index');
  if (!hub) return;
  const filter = hub.querySelector('select');
  const entries = [...hub.querySelectorAll('li[data-places]')];
  const paths = hub.querySelectorAll('[data-place]');
  function light(keys) {
    paths.forEach(p => p.classList.toggle('lit', keys.includes(p.dataset.place)));
  }
  function update() {
    let shown = 0;
    for (const item of entries) {
      item.hidden = !!filter.value && !item.dataset.places.split(' ').includes(filter.value);
      if (!item.hidden) shown++;
    }
    hub.querySelector('output').textContent = shown + ' / ' + entries.length;
    for (const pick of hub.querySelectorAll('[data-story]')) {
      pick.hidden = pick.dataset.story !== filter.value;
    }
    light([filter.value]);
  }
  for (const item of entries) {
    const preview = () => light(item.dataset.places.split(' '));
    item.addEventListener('mouseenter', preview);
    item.addEventListener('focusin', preview);
    item.addEventListener('mouseleave', () => light([filter.value]));
    item.addEventListener('focusout', () => light([filter.value]));
  }
  filter.addEventListener('change', update);
  window.addEventListener('pageshow', update);
  filter.closest('label').hidden = false;
  update();
})();
