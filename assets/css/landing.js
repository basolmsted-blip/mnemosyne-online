const explorePanel = document.getElementById('explore');
const masthead = document.querySelector('.mast');
const landing = document.querySelector('.landing');
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)');
const scrollDuration = 900;
let landingScrollFrame = null;

function stopLandingScroll() {
  if (landingScrollFrame === null) return;
  cancelAnimationFrame(landingScrollFrame);
  landingScrollFrame = null;
}

function animateLandingScroll(destination) {
  if (reducedMotion.matches) {
    window.scrollTo({top: destination, behavior: 'instant'});
    return;
  }

  const start = scrollY;
  const startTime = performance.now();
  function move(timestamp) {
    const progress = Math.min((timestamp - startTime) / scrollDuration, 1);
    const eased = progress * progress * (3 - 2 * progress);
    window.scrollTo({top: start + (destination - start) * eased, behavior: 'instant'});
    landingScrollFrame = progress < 1 ? requestAnimationFrame(move) : null;
  }
  landingScrollFrame = requestAnimationFrame(move);
}

function updateLandingHeader() {
  const headerHeight = parseFloat(getComputedStyle(document.documentElement).scrollPaddingTop);
  const home = explorePanel.getBoundingClientRect().top > headerHeight + 1;
  document.body.classList.toggle('at-home', home);
  landing.inert = !home;
}

function finishLandingScroll() {
  if (landingScrollFrame !== null) return;
  const landingHeight = landing.getBoundingClientRect().height;
  if (scrollY <= 1 || scrollY >= landingHeight - 1) return;

  animateLandingScroll(scrollY >= landingHeight / 2 ? landingHeight : 0);
}

window.addEventListener('scroll', updateLandingHeader, {passive:true});
if ('onscrollend' in document) {
  document.addEventListener('scrollend', finishLandingScroll);
} else {
  let scrollTimer;
  let touching = false;
  function scheduleFinish() {
    clearTimeout(scrollTimer);
    if (!touching) scrollTimer = setTimeout(finishLandingScroll, 180);
  }
  window.addEventListener('scroll', scheduleFinish, {passive:true});
  window.addEventListener('touchstart', () => {
    touching = true;
    clearTimeout(scrollTimer);
  }, {passive:true});
  for (const type of ['touchend', 'touchcancel']) {
    window.addEventListener(type, event => {
      touching = event.touches.length > 0;
      scheduleFinish();
    }, {passive:true});
  }
}

for (const type of ['wheel', 'pointerdown', 'touchstart', 'keydown']) {
  window.addEventListener(type, stopLandingScroll, {passive:true});
}
window.addEventListener('resize', () => {
  stopLandingScroll();
  updateLandingHeader();
});
window.addEventListener('pageshow', updateLandingHeader);
new ResizeObserver(updateLandingHeader).observe(landing);
updateLandingHeader();
masthead.addEventListener('click', event => {
  if (event.target.closest('a[href^="#"]')) showMenu(false);
});
