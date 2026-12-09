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
