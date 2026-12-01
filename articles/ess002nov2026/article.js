const viewer = document.querySelector('#viewer');
const enlarged = viewer.querySelector('img');
const zoom = document.querySelector('#zoom');
for (const link of document.querySelectorAll('.enlarge')) {
  link.addEventListener('click', event => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
    event.preventDefault();
    enlarged.src = link.href;
    enlarged.alt = link.querySelector('img').alt;
    enlarged.classList.remove('zoomed');
    zoom.textContent = 'Zoom in';
    document.querySelector('#original').href = link.href;
    viewer.showModal();
  });
}
zoom.onclick = () => {
  zoom.textContent = enlarged.classList.toggle('zoomed') ? 'Zoom out' : 'Zoom in';
};
const maps = document.querySelectorAll('[data-map]');
for (const button of maps) {
  button.onclick = () => {
    const link = button.closest('figure').querySelector('.enlarge');
    const image = link.querySelector('img');
    for (const choice of maps) choice.setAttribute('aria-pressed', String(choice === button));
    image.src = link.href = 'fig-I-' + button.dataset.map + '.jpg';
    image.alt = button.textContent + '. Northern Channel Islands and the six locations identified in the caption.';
  };
}
for (const button of document.querySelectorAll('[data-open]')) {
  button.onclick = () => document.getElementById(button.dataset.open).showModal();
}
let size = 18;
for (const button of document.querySelectorAll('[data-size]')) {
  button.onclick = () => {
    size = Math.min(32, Math.max(14, size + 2 * Number(button.dataset.size)));
    document.documentElement.style.setProperty('--reading', size / 16 + 'rem');
  };
}