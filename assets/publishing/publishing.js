const one = (selector, root = document) => root.querySelector(selector);
const many = (selector, root = document) => [...root.querySelectorAll(selector)];
const menu = one('#mobile-navigation');
const toggles = many('.mast .menu-toggle');
document.addEventListener('dragstart', event => {
  if (event.target.closest('.publication-link, .questions .question img')) {
    event.preventDefault();
  }
});

const mobileNavigation = matchMedia('(max-width: 1000px)');

function showMenu(open) {
  menu.classList.toggle('is-open', open);
  menu.inert = !open;
  for (const toggle of toggles) toggle.setAttribute('aria-expanded', String(open));
}

for (const toggle of toggles) toggle.onclick = () => showMenu(menu.inert);
mobileNavigation.addEventListener('change', () => showMenu(false));
document.addEventListener('click', event => {
  if (!mobileNavigation.matches && !event.target.closest('.mast')) showMenu(false);
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && !menu.inert) {
    showMenu(false);
    toggles.find(toggle => toggle.getClientRects().length)?.focus();
  }
});
const search = one('input[type=search]:not([data-catalogue-search])');
if (search) search.oninput = () => {
  const words = search.value.trim().toLocaleLowerCase().split(/\s+/);
  const cards = many('[data-search]');
  for (const card of cards) card.hidden = !words.every(word => card.dataset.search.toLocaleLowerCase().includes(word));
  one('[role=status]').hidden = cards.some(card => !card.hidden);
};
const reader = one('.article-page main > .reader, .mast > .reader');
if (reader) {
  const header = one('.article-page .mast');
  const article = one('.article-page main');
  function placeReader() {
    const destination = mobileNavigation.matches ? article : header;
    if (reader.parentElement !== destination) destination.prepend(reader);
  }
  placeReader();
  mobileNavigation.addEventListener('change', placeReader);
}
for (const button of many('[data-size]')) button.onclick = () => {
  document.body.classList.toggle('large', button.dataset.size === 'large');
  for (const control of many('[data-size]')) control.disabled = control === button;
  many('[data-size]').find(b => !b.disabled).focus({preventScroll:true});
};
const sizeControls = many('.reader button');
const landscapes = many('.manuscript figure.landscape .enlarge img');
if (sizeControls.length && landscapes.length) {
  let frame;
  function updateSizeControlBackdrop() {
    frame = undefined;
    const imageBounds = landscapes.map(image => image.getBoundingClientRect());
    for (const button of sizeControls) {
      const circle = button.getBoundingClientRect();
      const overlaps = imageBounds.some(image =>
        circle.left < image.right && circle.right > image.left &&
        circle.top < image.bottom && circle.bottom > image.top
      );
      button.classList.toggle('over-landscape', overlaps);
    }
  }
  function scheduleBackdropUpdate() {
    if (frame === undefined) frame = requestAnimationFrame(updateSizeControlBackdrop);
  }
  window.addEventListener('scroll', scheduleBackdropUpdate, {passive:true});
  window.addEventListener('resize', scheduleBackdropUpdate);
  const figuresResize = new ResizeObserver(scheduleBackdropUpdate);
  for (const image of landscapes) figuresResize.observe(image);
  figuresResize.observe(one('.manuscript'));
  scheduleBackdropUpdate();
}
for (const choice of many('[data-map]')) choice.onclick = () => {
  const fig = choice.closest('figure'), link = one('.enlarge', fig);
  const url = choice.dataset.image;
  one('img',link).src = url;
  link.href = choice.dataset.fullImage || url;
  one('img',link).alt = choice.dataset.alt;
  for (const item of many('[data-map]',fig)) item.setAttribute('aria-pressed', String(item === choice));
};
// Keep an exact return location for every note visited in this document.
const origins = new Map();
let highlighted, highlightTimer;
function highlight(target) {
  highlighted?.classList.remove('citation-arrival');
  clearTimeout(highlightTimer);
  if (!target?.matches('[id^="note-"], [id^="cite-"]')) return;
  highlighted = target;
  target.classList.add('citation-arrival');
  highlightTimer = setTimeout(() => target.classList.remove('citation-arrival'), 1800);
}

function followCitation(id) {
  const target = document.getElementById(id);
  if (!target) return;
  if (location.hash !== '#' + id) history.replaceState(history.state, '', '#' + id);
  openReferences(target);
  target.focus({preventScroll: true});
  target.scrollIntoView({block: 'start'});
  highlight(target);
}

one('.article-page main')?.addEventListener('click', event => {
  if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  const link = event.target.closest('.manuscript a[id][href^="#note-"], .return-to-text');
  if (!link) return;
  event.preventDefault();
  if (link.matches('.return-to-text')) {
    followCitation(origins.get('note-' + link.dataset.return) || link.hash.slice(1));
  } else {
    const id = link.hash.slice(1);
    origins.set(id, link.id);
    const note = document.getElementById(id);
    const returnLink = note && one('.return-to-text', note);
    if (returnLink) returnLink.href = '#' + link.id;
    followCitation(id);
  }
});
function openReferences(target) {
  const disclosure = target?.closest('details.article-references');
  if (disclosure) disclosure.open = true;
}

function revealHash() {
  const target = document.getElementById(location.hash.slice(1));
  if (target?.matches('[id^="note-"]')) {
    openReferences(target);
    target.scrollIntoView({block:'start'});
  }
  highlight(target);
}
window.addEventListener('hashchange', revealHash);
revealHash();

const viewer = one('#viewer');
if (viewer) {
  const canvas = one('.canvas', viewer);
  const image = one('img', canvas);
  const toolbar = one('.toolbar', viewer);
  const info = one('.viewer-info', viewer);
  const infoButton = one('[data-info]', viewer);
  const output = one('output', viewer);
  const fitButton = one('[data-fit]', viewer);
  let scale = 1;
  let actualSizeScale = 1;
  let trigger, readingPosition, drag, pinch;
  let backdropPress = false;

  function resize() {
    if (!viewer.open || !image.naturalWidth) return;
    const {clientWidth: width, clientHeight: height} = viewer;
    const style = getComputedStyle(viewer);
    const availableHeight = height - parseFloat(style.paddingTop) -
      parseFloat(style.paddingBottom) - toolbar.offsetHeight - 4;
    const maxHeight = Math.max(1, Math.min(height * .78, availableHeight));
    const fit = Math.min(width * .92 / image.naturalWidth, maxHeight / image.naturalHeight, 1);
    actualSizeScale = 1 / fit;
    const fitLabel = scale > 1 ? 'Fit to screen' : actualSizeScale > 1 ? 'Show actual size' : 'Enlarge figure';
    fitButton.setAttribute('aria-label', fitLabel);
    fitButton.title = fitLabel;
    const imageWidth = image.naturalWidth * fit * scale;
    const imageHeight = image.naturalHeight * fit * scale;
    const frameHeight = Math.min(maxHeight, imageHeight);
    canvas.style.height = frameHeight + 'px';
    image.style.width = imageWidth + 'px';
    image.style.justifySelf = imageWidth > width ? 'start' : 'center';
    canvas.classList.toggle('is-enlarged', scale > 1);
    output.value = Math.round(scale * 100) + '%';
  }

  function magnify(nextScale) {
    if (!image.naturalWidth) return;
    const oldWidth = image.offsetWidth;
    const oldHeight = image.offsetHeight;
    if (!oldWidth || !oldHeight) return;
    const x = (canvas.scrollLeft + Math.min(canvas.clientWidth, oldWidth) / 2) / oldWidth;
    const y = (canvas.scrollTop + Math.min(canvas.clientHeight, oldHeight) / 2) / oldHeight;
    scale = Math.min(Math.max(8, actualSizeScale), Math.max(1, nextScale));
    resize();
    canvas.scrollTo(
      x * image.offsetWidth - canvas.clientWidth / 2,
      y * image.offsetHeight - canvas.clientHeight / 2
    );
  }

  image.onload = resize;
  window.addEventListener('resize', resize);
  for (const link of many('.enlarge')) link.onclick = event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    trigger = link;
    readingPosition = [window.scrollX, window.scrollY];
    const figure = link.closest('figure');
    one('#viewer-title', viewer).textContent = one('summary b', figure).textContent;
    info.innerHTML = one('.info', figure).innerHTML;
    canvas.style.height = '';
    image.style.width = '';
    info.hidden = true;
    infoButton.setAttribute('aria-expanded', 'false');
    image.alt = one('img', link).alt;
    image.src = link.href;
    scale = 1;
    output.value = '100%';
    document.documentElement.classList.add('examining-figure');
    viewer.showModal();
    resize();
    canvas.scrollTo(0, 0);
  };

  viewer.onclose = () => {
    document.documentElement.classList.remove('examining-figure');
    trigger.focus({preventScroll: true});
    window.scrollTo(...readingPosition);
    drag = pinch = null;
    backdropPress = false;
  };
  viewer.oncancel = event => {
    event.preventDefault();
    viewer.close();
  };
  one('.viewer-close', viewer).onclick = () => viewer.close();
  for (const button of many('[data-zoom]', viewer)) {
    button.onclick = () => magnify(scale * (button.dataset.zoom === '1' ? 1.5 : 1 / 1.5));
  }
  fitButton.onclick = () => {
    if (scale > 1) magnify(1);
    else magnify(actualSizeScale > 1 ? actualSizeScale : 1.5);
  };
  infoButton.onclick = () => {
    info.hidden = !info.hidden;
    infoButton.setAttribute('aria-expanded', String(!info.hidden));
  };

  const isBackdrop = target => target === viewer || target === canvas || target === one('.viewer-stage', viewer);
  viewer.onpointerdown = event => { backdropPress = isBackdrop(event.target); };
  viewer.onclick = event => {
    if (backdropPress && isBackdrop(event.target)) viewer.close();
    backdropPress = false;
  };
  viewer.onkeydown = event => {
    if (info.contains(event.target)) return;
    if (event.key === '+' || event.key === '=') magnify(scale * 1.5);
    if (event.key === '-') magnify(scale / 1.5);
    const pan = {ArrowLeft: [-70, 0], ArrowRight: [70, 0], ArrowUp: [0, -70], ArrowDown: [0, 70]}[event.key];
    if (pan) {
      event.preventDefault();
      canvas.scrollBy(...pan);
    }
  };

  image.ondragstart = () => false;
  image.onpointerdown = event => {
    if (event.pointerType !== 'mouse' || event.button !== 0 || scale === 1) return;
    drag = [event.clientX, event.clientY, canvas.scrollLeft, canvas.scrollTop];
    image.setPointerCapture(event.pointerId);
  };
  image.onpointermove = event => {
    if (drag) canvas.scrollTo(drag[2] + drag[0] - event.clientX, drag[3] + drag[1] - event.clientY);
  };
  image.onpointerup = image.onpointercancel = () => { drag = null; };

  const distance = touches => Math.hypot(touches[0].clientX - touches[1].clientX, touches[0].clientY - touches[1].clientY);
  canvas.addEventListener('touchstart', event => {
    if (event.touches.length === 2) pinch = [distance(event.touches), scale];
  }, {passive: true});
  canvas.addEventListener('touchmove', event => {
    if (!pinch || event.touches.length !== 2) return;
    event.preventDefault();
    magnify(pinch[1] * distance(event.touches) / pinch[0]);
  }, {passive: false});
  const endPinch = () => { pinch = null; };
  canvas.addEventListener('touchend', endPinch);
  canvas.addEventListener('touchcancel', endPinch);
}
const registerOpeners = new WeakMap();
for (const panel of many('dialog.register')) {
  one('.close', panel).onclick = () => panel.close();
  panel.addEventListener('close', () => registerOpeners.get(panel)?.focus({preventScroll: true}));
  let backdropPress = false;
  const outside = event => {
    if (event.target !== panel) return false;
    const rect = panel.getBoundingClientRect();
    return event.clientX < rect.left || event.clientX > rect.right ||
      event.clientY < rect.top || event.clientY > rect.bottom;
  };
  panel.addEventListener('pointerdown', event => { backdropPress = outside(event); });
  panel.addEventListener('click', event => {
    if (backdropPress && outside(event)) panel.close();
    backdropPress = false;
  });
}
document.addEventListener('click', event => {
  const opener = event.target.closest('[data-register]');
  if (!opener) return;
  const panel = document.getElementById(opener.dataset.register);
  if (!panel || panel.open) return;
  registerOpeners.set(panel, opener);
  panel.showModal();
  panel.scrollTop = 0;
});
