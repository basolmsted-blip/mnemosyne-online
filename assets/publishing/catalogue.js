(() => {
  const catalogue = document.querySelector('[data-catalogue]');
  if (!catalogue) return;

  const query = catalogue.querySelector('[data-catalogue-search]');
  const list = catalogue.querySelector('#all-articles');
  const rows = [...list.querySelectorAll('[data-catalogue-keywords]')];
  const status = list.querySelector('[role=status]');
  const track = catalogue.querySelector('.latest-track');
  const slides = [...track.children];
  const controls = catalogue.querySelector('.latest-controls');
  const dots = [...catalogue.querySelectorAll('.latest-pagination button')];
  const steps = [...catalogue.querySelectorAll('[data-step]')];
  const mobile = matchMedia('(max-width: 767px)');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const key = 'mnemosyne.latest.article';
  let selected = 0;
  let frame;

  function searchText(value) {
    return value.normalize('NFD').replace(/\p{M}/gu, '').toLocaleLowerCase();
  }

  function syncView() {
    const terms = searchText(query.value).trim().split(/\s+/).filter(Boolean);
    const all = mobile.matches && location.hash === '#all-articles';
    catalogue.dataset.view = terms.length ? 'search' : all ? 'all' : 'latest';
    let matches = 0;
    for (const row of rows) {
      const keywords = searchText(row.dataset.catalogueKeywords);
      row.hidden = !terms.every(term => keywords.includes(term));
      if (!row.hidden) matches++;
    }
    status.textContent = terms.length && matches === 0 ? 'No matching articles.' : '';
  }

  function select(index, remember) {
    selected = index;
    for (const button of steps) {
      const destination = index + Number(button.dataset.step);
      button.disabled = destination < 0 || destination >= slides.length;
    }
    dots.forEach((dot, position) => {
      if (position === index) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
    if (remember && slides[index]) {
      try { sessionStorage.setItem(key, slides[index].querySelector('a').getAttribute('href')); } catch {}
    }
  }

  function showSlide(index, smooth = false) {
    if (!slides[index] || !track.clientWidth) return;
    const offset = slides[index].getBoundingClientRect().left - track.getBoundingClientRect().left;
    track.scrollTo({left: track.scrollLeft + offset, behavior: smooth && !reducedMotion.matches ? 'smooth' : 'instant'});
    select(index, true);
  }

  function syncPagination() {
    if (!track.clientWidth || slides.length < 2) return;
    const left = track.getBoundingClientRect().left;
    const nearest = slides.reduce((best, slide, index) =>
      Math.abs(slide.getBoundingClientRect().left - left) <
      Math.abs(slides[best].getBoundingClientRect().left - left) ? index : best, 0);
    select(nearest, true);
  }

  function restoreView() {
    syncView();
    if (catalogue.dataset.view === 'latest') requestAnimationFrame(() => showSlide(selected));
  }

  catalogue.querySelector('form').addEventListener('submit', event => event.preventDefault());
  query.addEventListener('input', () => {
    if (!query.value.trim() && catalogue.dataset.view === 'search' && location.hash === '#all-articles') {
      history.replaceState(history.state, '', location.pathname + location.search + '#latest');
    }
    restoreView();
  });
  track.addEventListener('scroll', () => {
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(syncPagination);
  }, {passive: true});
  if (controls) {
    controls.hidden = false;
    for (const button of steps) button.addEventListener('click', () => {
      const destination = selected + Number(button.dataset.step);
      if (destination >= 0 && destination < slides.length) showSlide(destination);
    });
    dots.forEach((dot, index) => dot.addEventListener('click', () => showSlide(index, true)));
    try {
      const saved = sessionStorage.getItem(key);
      const previous = slides.findIndex(slide => slide.querySelector('a').getAttribute('href') === saved);
      if (previous >= 0) selected = previous;
    } catch {}
  }
  window.addEventListener('hashchange', restoreView);
  window.addEventListener('pageshow', restoreView);
  mobile.addEventListener('change', restoreView);
  restoreView();
})();
