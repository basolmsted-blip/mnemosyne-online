(() => {
  const menu = document.querySelector('#mobile-navigation');
  if (!menu) return;
  const toggles = [...document.querySelectorAll('.mast .menu-toggle')];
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
  menu.addEventListener('click', event => {
    if (event.target.closest('a')) showMenu(false);
  });
})();

(() => {
  const back = document.querySelector('.mast .back');
  if (!back) return;
  back.addEventListener('click', event => {
    if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    if (window.navigation?.canGoBack || (document.referrer && history.length > 1)) {
      event.preventDefault();
      history.back();
    }
  });
})();
