(() => {
  const one = s => document.querySelector(s);
  const all = s => Array.from(document.querySelectorAll(s));
  const query = one('.searchbox input');
  const rows = all('.result-list .discovery-card');
  const results = one('#results');
  const topicPicker = one('#topic-picker');
  const topics = new Set();
  let timer;
  const clearSearch = one('[data-search-clear]');
  function render() {
    const terms = query.value.trim().split(/\s+/).filter(Boolean);
    clearSearch.hidden = !query.value;
    const matches = rows.filter(row => publicationMatches(row, query.value, [...topics]));
    rows.forEach(row => row.hidden = !matches.slice(0,3).includes(row));
    results.hidden = !topics.size && !terms.length;
    if (topicPicker) {
      if (terms.length && results.previousElementSibling === topicPicker) topicPicker.before(results);
      if (!terms.length && results.nextElementSibling === topicPicker) topicPicker.after(results);
    }
    one('.results-head [role=status]').textContent = matches.length ? matches.length+' result'+(matches.length===1?'':'s') : "We haven't published anything matching this search yet.";
    const link = one('[data-all]');
    link.hidden = matches.length <= 3;
    link.querySelector('[data-all-label]').textContent = 'View all ' + matches.length + ' results';
    link.href = '../articles/index.html?'+new URLSearchParams(topics.size ? [...topics].map(topic => ['topic', topic]) : {search: query.value.trim()})+'#all-articles';
    all('[data-topic]').forEach(b => b.setAttribute('aria-pressed', topics.has(b.dataset.topic)));
  }
  query.addEventListener('input', () => {topics.clear(); clearSearch.hidden = !query.value; clearTimeout(timer);timer=setTimeout(render,275)});
  all('[data-topic]').forEach(button => button.onclick = () => {
    clearTimeout(timer);
    query.value = '';
    const topic = button.dataset.topic;
    if (!topics.delete(topic)) topics.add(topic);
    render();
  });
  function clearDiscovery() {
    clearTimeout(timer);
    query.value = '';
    topics.clear();
    render();
    query.focus();
  }
  one('[data-clear]').onclick = clearDiscovery;
  clearSearch.onclick = clearDiscovery;
  const surprise = one('#surprise');
  const surpriseResult = one('#surprise-result');
  let lastPick;
  if (surprise) surprise.addEventListener('click', () => {
    const choices = rows.length > 1 ? rows.filter(row => row !== lastPick) : rows;
    lastPick = choices[Math.floor(Math.random() * choices.length)];
    const card = lastPick.cloneNode(true);
    card.hidden = false;
    surpriseResult.replaceChildren(card);
    surpriseResult.hidden = false;
    surprise.setAttribute('aria-expanded', 'true');
    one('#surprise-status').textContent = 'Suggested reading: ' + card.querySelector('.publication-title').textContent;
  });
  const mast = one('.mast');
  const mastBar = () => all('.mast > :is(.article-bar,.institutional-mobile)').find(bar => bar.offsetHeight);
  const updateHeaderHeight = () => document.documentElement.style.setProperty('--discovery-header', (mastBar().offsetHeight + (parseFloat(getComputedStyle(mast).paddingTop) || 0)) + 'px');
  updateHeaderHeight();
  new ResizeObserver(updateHeaderHeight).observe(mast);
  const slides=all('.feature'), showcase=one('.showcase');
  const captions = all('.photo-caption');
  function closeCaptions() {
    captions.filter(caption => caption.open).forEach(caption => caption.close());
  }
  all('.info-button').forEach(button => {
    const caption = document.getElementById(button.getAttribute('aria-controls'));
    button.addEventListener('click', () => caption.showModal());
    caption.querySelector('.caption-close').addEventListener('click', () => caption.close());
    caption.addEventListener('click', event => {
      const box = caption.getBoundingClientRect();
      if (event.target === caption && (event.clientX < box.left || event.clientX > box.right ||
          event.clientY < box.top || event.clientY > box.bottom)) caption.close();
    });
  });
  if(slides.length<2)return;
  const bars=all('.progress'),credits=all('.attribution span');
  let current=0, elapsed=0, lastTime, visible=true, paused=matchMedia('(prefers-reduced-motion:reduce)').matches;
  function select(index){
    const outgoing=slides[current];current=(index+slides.length)%slides.length;
    closeCaptions();elapsed=0;
    slides.forEach((slide,i)=>{slide.hidden=i!==current;slide.inert=i!==current;slide.classList.remove('outgoing','enter');slide.style.zIndex='';credits[i].hidden=i!==current;bars[i].setAttribute('aria-current',String(i===current))});
    if(outgoing!==slides[current]){outgoing.hidden=false;outgoing.classList.add('outgoing');slides[current].classList.add('enter');slides[current].style.zIndex='1';setTimeout(()=>{if(outgoing.classList.contains('outgoing'))outgoing.hidden=true},900)}
  }
  bars.forEach((b,i)=>b.onclick=()=>select(i));
  showcase.querySelectorAll('[data-step]').forEach(b=>b.onclick=()=>select(current+Number(b.dataset.step)));
  const pause=one('[data-pause]');function label(){pause.textContent=paused?'Play':'Pause';pause.setAttribute('aria-pressed',paused)}label();
  pause.onclick=()=>{paused=!paused;label()};
  new IntersectionObserver(([e])=>visible=e.intersectionRatio>=.35,{threshold:.35}).observe(showcase);
  let start;showcase.addEventListener('touchstart',e=>start=e.touches[0].clientX,{passive:true});showcase.addEventListener('touchend',e=>{const dx=e.changedTouches[0].clientX-start;if(Math.abs(dx)>60)select(current+(dx<0?1:-1))},{passive:true});
  function tick(time){if(lastTime && !document.hidden && visible && !paused && !showcase.contains(document.activeElement) && !one('.photo-caption[open]') && !(matchMedia('(hover:hover)').matches&&showcase.matches(':hover')))elapsed+=Math.min(time-lastTime,200);
    lastTime=time;if(elapsed>=20000)select(current+1);
    bars.forEach((b,i)=>b.firstElementChild.style.transform='scaleX('+(i===current?elapsed/20000:0)+')');requestAnimationFrame(tick)}
  select(0);requestAnimationFrame(tick);
})();

(() => {
  const section = document.querySelector('.explore-latest');
  const controls = section?.querySelector('.explore-latest-controls');
  if (!controls) return;

  const track = section.querySelector('.explore-latest-track');
  const cards = Array.from(track.children);
  const dots = Array.from(controls.querySelectorAll('[data-latest-slide]'));
  const previous = controls.querySelector('[data-step="-1"]');
  const next = controls.querySelector('[data-step="1"]');
  let selected = 0;

  function position(index) {
    if (index === cards.length - 1) return track.scrollWidth - track.clientWidth;
    return cards[index].offsetLeft;
  }

  function sync() {
    selected = cards.reduce((closest, _, index) =>
      Math.abs(track.scrollLeft - position(index)) < Math.abs(track.scrollLeft - position(closest))
        ? index : closest, 0);
    previous.disabled = selected === 0;
    next.disabled = selected === cards.length - 1;
    dots.forEach((dot, index) => {
      if (index === selected) dot.setAttribute('aria-current', 'true');
      else dot.removeAttribute('aria-current');
    });
  }

  function goTo(index) {
    const behavior = matchMedia('(prefers-reduced-motion: reduce)').matches ? 'instant' : 'smooth';
    track.scrollTo({ left: position(index), behavior });
  }

  track.addEventListener('scroll', sync, { passive: true });
  new ResizeObserver(sync).observe(track);
  previous.addEventListener('click', () => goTo(Math.max(0, selected - 1)));
  next.addEventListener('click', () => goTo(Math.min(cards.length - 1, selected + 1)));
  dots.forEach((dot, index) => dot.addEventListener('click', () => goTo(index)));
  controls.hidden = false;
  sync();
})();
