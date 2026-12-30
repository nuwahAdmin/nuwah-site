{
  const stage = document.querySelector('.stage'), bar = document.getElementById('bar'), note = document.getElementById('note');
  // The photos: each one swaps the room, and the furniture that stands in front of the name.
  const scenes = [...document.querySelectorAll('.scene')], parts = [...document.querySelectorAll('.parts i')], hold = document.querySelector('.hold');
  const quotes = [...document.querySelectorAll('.quotes figure')];
  let at = 0;
  const show = n => {
    at = (n + scenes.length) % scenes.length;
    scenes.forEach((s, i) => s.classList.toggle('on', i === at));
    document.getElementById('roomName').textContent = scenes[at].dataset.n;
    quotes.forEach((q, i) => q.classList.toggle('on', i === at % quotes.length));
    parts.forEach((x, i) => { x.className = i < at ? 'past' : ''; });
    void stage.offsetWidth;   // so the 5 seconds always start again from zero
    parts[at].className = 'now';
  };
  // The filling bar is the timer: when it is full, the next photo comes. Pausing the bar pauses the photos.
  document.querySelector('.parts').addEventListener('animationend', () => show(at + 1));
  document.querySelectorAll('.arrow').forEach(b => b.addEventListener('click', () => show(at + +b.dataset.step)));
  hold.addEventListener('click', () => hold.setAttribute('aria-label', stage.classList.toggle('stopped') ? 'Play the photos' : 'Pause the photos'));
  // Swiping sideways on the photo does the same as the arrows.
  const area = document.querySelector('.scenes');
  let from = null;
  area.addEventListener('touchstart', e => { from = e.touches.length === 1 ? e.touches[0] : null; }, { passive: true });
  area.addEventListener('touchend', e => {
    if (!from) return;
    const dx = e.changedTouches[0].clientX - from.clientX, dy = e.changedTouches[0].clientY - from.clientY;
    if (Math.abs(dx) > 45 && Math.abs(dx) > 1.5 * Math.abs(dy)) show(at + (dx < 0 ? 1 : -1));
    from = null;
  }, { passive: true });
  // Once the page is ready: fetch the other rooms' photos, then start the 5 second changes.
  const begin = () => {
    // hidden first screen (phones on the live site): fetch nothing until it is shown
    if (getComputedStyle(stage).display === 'none') { matchMedia('(min-width: 821px)').addEventListener('change', begin, { once: true }); return; }
    document.querySelectorAll('.scene [data-srcset]').forEach(x => { x.srcset = x.dataset.srcset; });
    document.querySelectorAll('.scene [data-src]').forEach(x => { x.src = x.dataset.src; });
    stage.classList.add('auto');
  };
  document.readyState === 'complete' ? begin() : addEventListener('load', begin);
  new IntersectionObserver(e => stage.classList.toggle('away', !e[0].isIntersecting)).observe(stage);
  const seen = new IntersectionObserver(e => { bar.classList.toggle('solid', !e[0].isIntersecting); document.body.classList.toggle('past', !e[0].isIntersecting); }, { rootMargin: '-70px 0px 0px' });
  seen.observe(stage);
  stage.classList.add('go'); setTimeout(() => stage.classList.remove('go'), 1200);
  // Views: #enquire shows the enquiry form in place of the homepage. Any other address shows the homepage.
  const enq = document.querySelector('.enq');
  const route = first => {
    const form = location.hash === '#enquire', was = document.body.classList.contains('formview');
    document.body.classList.toggle('formview', form);
    form ? enq.setAttribute('aria-current', 'page') : enq.removeAttribute('aria-current');
    if (form) scrollTo({ top: 0, behavior: 'instant' });
    else if (was) { const to = document.getElementById(location.hash.slice(1)); to ? to.scrollIntoView({ behavior: 'instant' }) : scrollTo({ top: 0, behavior: 'instant' }); }
  };
  addEventListener('hashchange', () => route());
  route();
  document.documentElement.style.setProperty('--navh', '64px');
  // A size chosen on the homepage is already ticked in the form.
  const units = { studio: 'Studio', b1: '1 Bedroom', b2: '2 Bedroom', b3: '3 Bedroom', b4: '4 or more Bedrooms' };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-unit]');
    if (!a) return;
    const pick = document.querySelector('input[name="unitType"][value="' + units[a.dataset.unit] + '"]');
    if (pick) { pick.checked = true; pick.dispatchEvent(new Event('change', { bubbles: true })); }
  });
  // The menu marks the part of the page being read.
  const pills = { packages: document.querySelector('.pill[href="#packages"]'), work: document.querySelector('.pill[href="#work"]'), joinery: document.querySelector('.pill[href="#joinery"]') };
  const zones = [['packages', '#packages'], ['packages', '.levels'], ['work', '#work'], ['joinery', '#joinery']].map(z => [z[0], document.querySelector(z[1])]);
  const inView = new Set();
  const spy = new IntersectionObserver(es => {
    es.forEach(e => e.isIntersecting ? inView.add(e.target) : inView.delete(e.target));
    const now = zones.find(z => inView.has(z[1]));
    Object.keys(pills).forEach(k => { pills[k].classList.toggle('on', !!now && now[0] === k); });
  }, { rootMargin: '-35% 0px -60% 0px' });
  zones.forEach(z => spy.observe(z[1]));

  // Test copy: links to other pages say where they would go instead of leaving, so nothing here sends an enquiry.
  let t;
  document.addEventListener('click', e => {
    const a = e.target.closest('a[data-to]');
    if (!a) return;
    e.preventDefault();
    note.textContent = 'Test version: this would open ' + a.dataset.to + '.';
    note.classList.add('on'); clearTimeout(t); t = setTimeout(() => note.classList.remove('on'), 2600);
  });
}

/* Live site: the phone bar shows the price for the chosen size; the slideshow's other photos load on computers only. */
{
  const size = document.getElementById('dockSize'), price = document.getElementById('dockPrice');
  document.querySelectorAll('.size-tabs button').forEach(b => b.addEventListener('click', () => {
    if (size) { size.textContent = b.textContent.trim(); price.textContent = b.dataset.prices.split('|')[0]; }
  }));
}

/* Photo and review rows: each notch of the mouse wheel moves the row one photo sideways; at either end the page scrolls on as usual. */
document.querySelectorAll('.walk-rail, .rev-rail').forEach(rail => {
  let goal = null, timer;
  rail.addEventListener('wheel', e => {
    if (e.ctrlKey || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
    const max = rail.scrollWidth - rail.clientWidth, d = e.deltaMode === 1 ? e.deltaY * 32 : e.deltaY, from = goal === null ? rail.scrollLeft : goal;
    if (max <= 0 || (d < 0 && from <= 0) || (d > 0 && from >= max - 1)) return;
    e.preventDefault();
    if (Math.abs(d) < 50) { rail.scrollLeft += d; return; }   // touchpads send many small steps: follow the fingers
    const one = rail.firstElementChild, step = one.getBoundingClientRect().width + parseFloat(getComputedStyle(rail).columnGap || 16);
    goal = Math.max(0, Math.min(max, from + Math.sign(d) * step));
    rail.scrollTo({ left: goal, behavior: 'smooth' });
    clearTimeout(timer); timer = setTimeout(() => { goal = null; }, 600);
  }, { passive: false });
});

/* Price cards: "Most chosen" and the filled button follow the unit size (Nuwah's own sales, Dec 2026);
   times from signing, his words 29 Dec 23:51: studio 15 days, 1 bed 20 to 25, 2 bed 25 to 30, 3 and 4 bed custom. */
{
  const TOP = { studio: 'lux', b1: 'standard', b2: 'premium', b3: 'premium', b4: 'premium' };
  const mark = p => {
    const on = n => { const d = new Date(Date.now() + 4 * 36e5 + n * 864e5); return d.getUTCDate() + ' ' + ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'][d.getUTCMonth()]; };
    const R = { studio: [15], b1: [20, 25], b2: [25, 30] }[p];
    const line = !R ? 'Your handover date is set at the site visit' : R[1] ? 'Sign today, ready around <b>' + (on(R[0]).slice(-3) === on(R[1]).slice(-3) ? on(R[0]).slice(0, -4) : on(R[0])) + ' to ' + on(R[1]) + '</b>' : 'Sign today, ready from <b>' + on(R[0]) + '</b> at the earliest';
    document.querySelectorAll('.stair').forEach(s => {
      const top = s.dataset.tier === TOP[p], btn = s.querySelector('.btn');
      s.querySelector('.stair-top').hidden = !top;
      btn.classList.toggle('btn-ghost', !top);
      s.querySelector('.stair-date').innerHTML = line;
    });
  };
  document.querySelectorAll('.size-tabs button').forEach(b => b.addEventListener('click', () => mark(b.dataset.p)));
  mark((document.querySelector('.size-tabs button.on') || { dataset: { p: 'b1' } }).dataset.p);
}
