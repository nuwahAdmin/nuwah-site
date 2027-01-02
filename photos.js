/* Nuwah Interiors - photos of finished homes on /packages/ ("See photos" on each package) and /enquire/ (the button at the top).
   The photos, captions and sizes come from SIZE_PHOTOS in build-pages.py, which writes them into both pages as window.nuwahPhotos. */
(function () {
  var D = window.nuwahPhotos; if (!D) return;
  function el(tag, cls, text) { var e = document.createElement(tag); if (cls) e.className = cls; if (text) e.textContent = text; return e; }
  function picture(id, sizes) {
    var p = D.photos[id], f = el('figure', p.w > p.h ? 'wide' : ''), i = el('img');
    i.loading = 'lazy'; i.width = p.w; i.height = p.h; i.alt = p.cap + ', furnished by Nuwah Interiors';
    i.sizes = sizes; if (p.small) i.srcset = '/assets/web/' + id + '-800.webp ' + p.small + 'w, /assets/web/' + id + '.webp ' + p.w + 'w';
    i.src = '/assets/web/' + id + (p.small ? '-800' : '') + '.webp';
    f.appendChild(i); f.appendChild(el('figcaption', '', p.cap));
    return f;
  }

  // ---- Packages: a full-screen page of photos for the chosen size ----
  var box = document.getElementById('photoView');
  if (box && box.showModal) {
    var body = box.querySelector('.pv-body'), from = null;
    var group = function (title, ids) {
      if (!ids.length) return;
      body.appendChild(el('h3', '', title));
      var g = el('div', 'pv-grid');
      ids.forEach(function (id) { g.appendChild(picture(id, '(max-width: 560px) 100vw, 380px')); });
      body.appendChild(g);
    };
    var open = function (b) {
      var set = D.sets[b.getAttribute('data-photos')], first = b.getAttribute('data-first');
      var order = function (ids) { return ids.indexOf(first) > 0 ? [first].concat(ids.filter(function (x) { return x !== first; })) : ids; };
      body.textContent = '';
      if (set.own.indexOf(first) < 0 && set.own.length) { group(set.title, set.own); group("Other homes we've furnished", order(set.more)); }
      else { group(set.title, order(set.own)); group(set.own.length ? "Other homes we've furnished" : "Homes we've furnished", order(set.more)); }
      from = b; box.showModal(); box.scrollTop = 0;
      history.pushState({ nuwahPhotos: 1 }, '');   // so the phone's Back button closes the photos, not the page
    };
    document.addEventListener('click', function (e) { var b = e.target.closest('[data-photos]'); if (b) open(b); });
    box.querySelectorAll('.pv-close').forEach(function (b) { b.addEventListener('click', function () { box.close(); }); });
    box.addEventListener('close', function () {
      if (history.state && history.state.nuwahPhotos) history.back();
      if (from) from.focus({ preventScroll: true });
    });
    window.addEventListener('popstate', function () { if (box.open) box.close(); });
  } else if (box) {   // very old browsers: the portfolio instead
    document.addEventListener('click', function (e) { if (e.target.closest('[data-photos]')) location.href = '/portfolio/'; });
  }

  // ---- Enquiry page: a button that opens into a bubble of photos; they follow the home size chosen in the form ----
  var bubble = document.getElementById('enqBubble'), btn = document.getElementById('enqPhotos');
  if (!bubble || !btn) return;
  var row = bubble.querySelector('.eb-row'), shown = '';
  var KEYS = { 'Studio': 'studio', '1 Bedroom': 'b1', '2 Bedroom': 'b2', '3 Bedroom': 'b3', '4 or more Bedrooms': 'b4' };
  var fill = function () {
    var r = document.querySelector('#enquiry input[name="unitType"]:checked'), key = (r && KEYS[r.value]) || 'any';
    if (key === shown) return;
    shown = key; row.textContent = ''; row.scrollLeft = 0;
    D.sets[key].own.concat(D.sets[key].more).forEach(function (id) { row.appendChild(picture(id, '260px')); });
  };
  btn.addEventListener('click', function () {
    var on = bubble.hidden;
    if (on) fill();
    bubble.hidden = !on; btn.setAttribute('aria-expanded', on);
    btn.querySelector('span').textContent = on ? 'Hide photos' : "See homes we've furnished";
  });
  document.getElementById('enquiry').addEventListener('change', function (e) { if (e.target.name === 'unitType' && !bubble.hidden) fill(); });
  row.addEventListener('wheel', function (e) {   // a mouse wheel moves the row sideways, then the page again at either end
    if (e.ctrlKey || Math.abs(e.deltaX) >= Math.abs(e.deltaY)) return;
    var max = row.scrollWidth - row.clientWidth, d = e.deltaMode === 1 ? e.deltaY * 30 : e.deltaY;
    if ((d < 0 && row.scrollLeft <= 0) || (d > 0 && row.scrollLeft >= max - 1)) return;
    e.preventDefault(); row.scrollLeft += d;
  }, { passive: false });
})();
