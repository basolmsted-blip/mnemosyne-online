(() => {
  const catalogue = document.querySelector('[data-catalogue]');
  if (!catalogue) return;

  const query = catalogue.querySelector('[data-catalogue-search]');
  const filter = catalogue.querySelector('[data-filter]');
  const list = catalogue.querySelector('#all-articles');
  const rows = [...list.querySelectorAll('[data-catalogue-keywords]')];
  const status = list.querySelector('[role=status]');
  const secondaryTrack = catalogue.querySelector('.latest-secondary-track');
  const track = secondaryTrack || catalogue.querySelector('.latest-track');
  const slides = track ? [...track.children] : [];
  const controls = catalogue.querySelector('.latest-controls');
  const dots = [...catalogue.querySelectorAll('.latest-pagination button')];
  const steps = [...catalogue.querySelectorAll('[data-step]')];
  const carousel = matchMedia(secondaryTrack ? '(width < 1200px)' : '(width < 700px)');
  const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
  const key = 'mnemosyne.latest.article';
  let selected = 0;
  let frame;

  const params = new URLSearchParams(location.search);
  let topics = params.getAll('topic');
  query.value = params.get('search') || '';
  const type = (params.get('type') || '').replace(/-/g, ' ');
  if ([...filter.options].some(option => option.value === type)) filter.value = type;
  function syncView() {
    const searching = query.value.trim() || filter.value || topics.length;
    let matches = 0;
    for (const row of rows) {
      row.hidden = (filter.value && row.dataset.publicationType !== filter.value) || !publicationMatches(row, query.value, topics);
      if (!row.hidden) matches++;
    }
    status.textContent = searching ? `${matches} ${matches === 1 ? 'result' : 'results'}` : '';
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
    slides.forEach((slide, position) => { slide.inert = carousel.matches && position !== index; });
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
    if (track.scrollLeft >= track.scrollWidth - track.clientWidth - 1) {
      select(slides.length - 1, true);
      return;
    }
    const left = track.getBoundingClientRect().left;
    const nearest = slides.reduce((best, slide, index) =>
      Math.abs(slide.getBoundingClientRect().left - left) <
      Math.abs(slides[best].getBoundingClientRect().left - left) ? index : best, 0);
    select(nearest, true);
  }

  function restoreView() {
    if (controls) controls.hidden = !carousel.matches;
    if (carousel.matches) requestAnimationFrame(() => showSlide(selected));
    else select(selected, false);
  }

  const clear = catalogue.querySelector('[data-clear]');
  function filterRows() {
    syncView();
    clear.hidden = !topics.length && !query.value && !filter.value;
    clear.textContent = filter.value ? 'Clear filters' : 'Clear search';
  }
  catalogue.querySelector('form').addEventListener('submit', event => event.preventDefault());
  query.addEventListener('input', () => {topics = []; filterRows()});
  filter.addEventListener('change', filterRows);
  clear.addEventListener('click', () => {
    topics = [];
    filter.value = '';
    query.value = '';
    filterRows();
    query.focus();
  });
  catalogue.querySelector('[data-sort]').addEventListener('change', event => {
    const ordered = event.target.value === 'oldest' ? [...rows].reverse() : rows;
    list.querySelector('.catalogue-rows').append(...ordered);
  });
  filterRows();
  track?.addEventListener('scroll', () => {
    if (!carousel.matches) return;
    cancelAnimationFrame(frame);
    frame = requestAnimationFrame(syncPagination);
  }, {passive: true});
  if (controls) {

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

  window.addEventListener('pageshow', restoreView);
  carousel.addEventListener('change', restoreView);
  restoreView();
})();

