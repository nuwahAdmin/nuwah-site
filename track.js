/* Nuwah Interiors - visitor tracking (GA4 events).
   Loaded on every page. It listens to the page as a whole, so it keeps working when the layout changes.

   PRIVACY: only which field was used is ever sent, never what was typed. Do not add names, numbers, emails or messages.
   The one thing kept for an enquiry is how the visitor reached the site (see "How this visitor reached the site").
   GOOGLE ADS: these events are for GA4 reports only. Do not mark them as key events or import them into Google Ads.

   Events
     quote_click      link to /enquire/            book_click       link to /book/
     packages_click   link to /packages/           portfolio_click  link to /portfolio/ or /projects/
     project_click    link to one project          phone_click, email_click, instagram_click
     whatsapp_click   WhatsApp links that do not already send it themselves (inline onclick)
     package_view     a package card was on screen for a second
     package_tab      a unit size was picked       portfolio_filter, photo_open
     section_view     a page section was on screen for a second (once per page view)
     scroll_depth     25, 50 and 75 percent (GA4 itself sends "scroll" at 90)
     faq_open         a question was opened        tamara_info_click  the Tamara widget was tapped
     enquiry_leave    left the enquiry form unsent; last_step says where
     booking_step, booking_submit, booking_error, booking_leave   the same for the Book page
   (enquiry_step_*, enquiry_submit_click, enquiry_validation_error, enquiry_send_failed and generate_lead
    are sent by the enquiry page itself.)

   Optional attributes, to name things in a new layout
     data-track-place="hero"         where a link sits     data-track-section="Reviews"   name of a section
     data-track-package              a package card        data-track-unit="b1"  data-track-tier="premium"
     data-track-form="enquiry"       a form ("enquiry" or "booking"; #enquiry and #booking work without it)
     data-track="event_name"         send this event when the element is clicked */
(function () {
  if (window.nuwahTrack) return;
  window.nuwahTrack = true;

  var path = location.pathname;
  var paymentPage = /^\/book\/(pay|done)\b/.test(path);   // customers' own payment pages: contact taps only
  var UNITS = { studio: 'Studio', b1: '1 Bedroom', b2: '2 Bedroom', b3: '3 Bedroom', b4: '4 Bedroom' };
  var TIERS = { standard: 'Standard', premium: 'Premium', lux: 'Lux' };

  function send(name, params) {
    try {
      if (typeof window.gtag !== 'function') return;
      var p = {};
      Object.keys(params || {}).forEach(function (k) {
        var v = params[k];
        if (v !== undefined && v !== null && v !== '') p[k] = typeof v === 'string' ? v.slice(0, 100) : v;
      });
      window.gtag('event', name, p);
    } catch (e) {}
  }
  function clean(s) { return (s || '').replace(/\s+/g, ' ').trim(); }
  function attr(el, name) { var a = el.closest('[' + name + ']'); return a ? a.getAttribute(name) : ''; }

  function sectionName(s) {
    var h = s.querySelector('h1, h2, h3') || s.querySelector('.eyebrow');
    return s.getAttribute('data-track-section') || clean(h && h.textContent).slice(0, 60) || s.id || s.classList[0] || '';
  }
  function placeOf(el) {
    var named = attr(el, 'data-track-place');
    if (named) return named;
    if (el.closest('.wa-float')) return 'float';
    if (el.closest('footer')) return 'footer';
    if (el.closest('nav, .nav')) return 'menu';
    if (el.closest('.hero')) return 'hero';
    if (el.closest('[data-track-package], .tier, .pkg')) return 'package card';
    if (el.closest('form')) return 'form';
    var s = el.closest('section, [data-track-section]');
    return (s && sectionName(s)) || 'page';
  }

  // ---- How this visitor reached the site (ad, search, other site) ----
  // Kept in this browser for 30 days and sent only with an enquiry the visitor submits (see /enquire/).
  // Never sent to GA4. Click ids (gclid etc.) are not kept. The privacy page describes this: keep them in step.
  var CAMPAIGNS = { '24665255481': 'Search - Furniture packages Dubai', '24582233453': 'Furnish Now, Pay Later', '24680742448': 'Search - Villa areas Dubai' };
  var FURNISH_NOW = '24582233453';
  var KEEP = 30 * 24 * 60 * 60 * 1000;
  function arrival() {
    var q = new URLSearchParams(location.search), id = q.get('gad_campaignid') || '';
    var tidy = function (v) { return clean(v).replace(/[^\w .,&+-]/g, '').slice(0, 60); };
    var from = q.get('gad_source') || '';   // where the ad was shown; 1 is Google Search
    if (id || from || q.get('gclid') || q.get('gbraid') || q.get('wbraid')) {
      // No number we know, and not from Google Search: only "Furnish Now, Pay Later" runs outside Google Search.
      // A new campaign outside Google Search must be added to CAMPAIGNS, and to NO_WA in build-pages.py.
      if (!CAMPAIGNS[id] && from && from !== '1') id = FURNISH_NOW;
      return { ad: true, name: 'Google ad: ' + (CAMPAIGNS[id] || (/^\d+$/.test(id) ? 'campaign ' + id : 'campaign not given')) };
    }
    if (q.get('utm_source')) {
      return { name: 'Link: ' + ['utm_source', 'utm_medium', 'utm_campaign'].map(function (k) { return tidy(q.get(k)); }).filter(Boolean).join(' / ') };
    }
    var host = '';
    try { host = new URL(document.referrer).hostname.replace(/^www\./, ''); } catch (e) {}
    if (!host || host === location.hostname.replace(/^www\./, '') || /(^|\.)(stripe\.com|tamara\.co)$/.test(host)) return null;
    if (/^google\.[a-z.]+$/.test(host)) return { name: 'Google search (not an ad)' };
    return { name: 'Website: ' + host.slice(0, 60) };
  }
  function readSource() {
    var s = {};
    try { s = JSON.parse(localStorage.getItem('nuwah_source')) || {}; } catch (e) {}
    ['last', 'ad'].forEach(function (k) { if (s[k] && !(Date.now() - s[k].at < KEEP)) delete s[k]; });
    // Many apps' built-in browsers have no localStorage; the cookie still says it was this ad (see below).
    if (!s.last && /(^|; )nuwah_ad=fn(;|$)/.test(document.cookie)) s.last = s.ad = { name: 'Google ad: ' + CAMPAIGNS[FURNISH_NOW], page: 'a page', at: Date.now() };
    return s;
  }
  var saved = readSource(), came = paymentPage ? null : arrival();
  if (came) {
    saved.last = { name: came.name, page: path.slice(0, 60), at: Date.now() };
    if (came.ad) saved.ad = saved.last;
  }
  try { localStorage.setItem('nuwah_source', JSON.stringify(saved)); } catch (e) {}
  // ---- WhatsApp buttons: hidden for visitors whose latest visit from outside was the "Furnish Now, Pay Later" ad ----
  // A short script at the top of each page (NO_WA in build-pages.py) does the same before the page is drawn, so the
  // button never flashes. This one has the final say. Customers' own payment pages always keep the button.
  // To show WhatsApp to everyone again, remove both.
  if (!paymentPage) {
    var hideWa = !!saved.last && saved.last.name === 'Google ad: ' + CAMPAIGNS[FURNISH_NOW];
    document.documentElement.classList.toggle('no-wa', hideWa);
    // Remembered in a cookie too, for 30 days from the ad, and removed when the visitor arrives another way.
    if (came) document.cookie = 'nuwah_ad=' + (hideWa ? 'fn; max-age=' + KEEP / 1000 : '; max-age=0') + '; path=/; SameSite=Lax; Secure';
  }
  // One line for the enquiry sheet, times in Dubai.
  window.nuwahSource = function () {
    function line(v) {
      var when = new Date(v.at).toLocaleString('en-GB', { timeZone: 'Asia/Dubai', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' });
      return v.name + ', opened ' + v.page + ' on ' + when;
    }
    if (!saved.last) return 'Direct or unknown';
    var out = line(saved.last);
    if (saved.ad && saved.ad.at !== saved.last.at) out += '; earlier ' + line(saved.ad);
    return out;
  };

  // Which package an element belongs to: attributes first, then the link, then the card's own wording.
  function packageOf(el) {
    var card = el.closest('[data-track-package], .tier, .pkg');
    var link = el.closest('a[href]') || (card && card.querySelector('a[href*="unit="]'));
    var q = link ? new URL(link.href, location.href).searchParams : new URLSearchParams();
    var panel = el.closest('.panel[id^="p-"]');
    var unit = attr(el, 'data-track-unit') || q.get('unit') || (panel ? panel.id.slice(2) : '');
    var tier = attr(el, 'data-track-tier') || q.get('tier') || '';
    if (card && !unit) {
      var m = /\bstudio\b|\b([1-4])[\s-]*bed/i.exec(card.textContent);
      if (m) unit = m[1] ? 'b' + m[1] : 'studio';
    }
    if (card && !tier && card.classList.contains('tier')) {
      var n = card.querySelector('.name');
      tier = clean(n && n.textContent).toLowerCase();
    }
    return { package_unit: UNITS[unit], package_tier: TIERS[tier] };
  }

  // ---- Clicks ----
  function linkEvent(a) {
    var href = a.getAttribute('href') || '', u;
    if (/^tel:/i.test(href)) return 'phone_click';
    if (/^mailto:/i.test(href)) return 'email_click';
    try { u = new URL(href, location.href); } catch (e) { return ''; }
    if (/(^|\.)(wa\.me|whatsapp\.com)$/.test(u.hostname)) return /whatsapp_click/.test(a.getAttribute('onclick') || '') ? '' : 'whatsapp_click';
    if (/(^|\.)instagram\.com$/.test(u.hostname)) return 'instagram_click';
    if (u.origin !== location.origin || paymentPage) return '';
    if (/^\/enquire(\/|\.html|$)/.test(u.pathname)) return 'quote_click';
    if (/^\/book\/?$/.test(u.pathname)) return 'book_click';
    if (/^\/packages(\/|\.html|$)/.test(u.pathname)) return 'packages_click';
    if (/^\/projects\/[^/]+/.test(u.pathname)) return 'project_click';
    if (/^\/(portfolio|projects)(\/|\.html|$)/.test(u.pathname)) return 'portfolio_click';
    return '';
  }

  document.addEventListener('click', function (e) {
    var t = e.target;
    if (!t || !t.closest) return;
    var custom = t.closest('[data-track]');
    if (custom) { send(custom.getAttribute('data-track'), { placement: placeOf(custom) }); return; }

    var a = t.closest('a[href]');
    if (a) {
      var name = linkEvent(a);
      if (!name) return;
      var p = packageOf(a);
      p.placement = placeOf(a);
      if (!paymentPage && name !== 'phone_click' && name !== 'email_click') p.link_text = clean((a.querySelector('h2, h3') || a).textContent).slice(0, 60);
      if (name === 'project_click') p.project = new URL(a.href).pathname.split('/')[2];
      send(name, p);
      return;
    }
    if (paymentPage) return;
    var tab = t.closest('button[data-p]');
    if (tab) return send('package_tab', { package_unit: UNITS[tab.getAttribute('data-p')] });
    var filter = t.closest('button[data-f]');
    if (filter) return send('portfolio_filter', { photo_category: filter.getAttribute('data-f') });
    var photo = t.closest('figure[data-cat]');
    if (photo) return send('photo_open', { photo_category: photo.getAttribute('data-cat') });
    if (t.closest('tamara-widget')) send('tamara_info_click', { placement: placeOf(t) });
  }, true);

  if (paymentPage) return;

  document.addEventListener('toggle', function (e) {
    var d = e.target;
    if (d.tagName !== 'DETAILS' || !d.open) return;
    var s = d.querySelector('summary');
    send('faq_open', { question: clean(s && s.textContent) });
  }, true);

  // ---- What was seen: on screen for a full second, once per page view ----
  function whenSeen(els, fn) {
    if (!('IntersectionObserver' in window) || !els.length) return;
    var timers = new Map();
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (en) {
        var el = en.target;
        // half of it is visible, or it fills half of the screen (tall sections on phones)
        var seen = en.isIntersecting && (en.intersectionRatio >= 0.5 || en.intersectionRect.height >= window.innerHeight * 0.5);
        if (seen && !timers.has(el)) {
          timers.set(el, setTimeout(function () { io.unobserve(el); fn(el); }, 1000));
        } else if (!seen && timers.has(el)) {
          clearTimeout(timers.get(el)); timers.delete(el);
        }
      });
    }, { threshold: [0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.75, 1] });
    els.forEach(function (el) { io.observe(el); });
  }
  function all(sel) { return Array.prototype.slice.call(document.querySelectorAll(sel)); }

  var sections = all('section, [data-track-section]');
  whenSeen(sections, function (s) {
    send('section_view', { section_name: sectionName(s), section_number: sections.indexOf(s) + 1 });
  });
  whenSeen(all('[data-track-package], .tier, .pkg'), function (c) { send('package_view', packageOf(c)); });

  var marks = [25, 50, 75], queued = false;
  function checkScroll() {
    queued = false;
    var room = document.documentElement.scrollHeight - window.innerHeight;
    if (room < 200) return;
    var pct = window.scrollY / room * 100;
    while (marks.length && pct >= marks[0]) send('scroll_depth', { percent: marks.shift() });
  }
  window.addEventListener('scroll', function () {
    if (!queued) { queued = true; requestAnimationFrame(checkScroll); }
  }, { passive: true });

  // ---- Forms: which question people reach, and where they leave. Never what they typed. ----
  function watchForm(form, kind) {
    var opened = Date.now(), touched = [], last = '', leftAt = null, submitted = false, error = document.getElementById('error');
    var card = form.closest('.form-card');
    function choice(name) { var i = form.querySelector('input[name="' + name + '"]:checked'); return i ? i.value : ''; }
    function picks() {
      return kind !== 'booking' ? {} : { package_unit: UNITS[choice('unit')], package_tier: TIERS[choice('tier')], payment_method: choice('via') };
    }
    form.addEventListener('change', function (e) {
      var key = e.target.name || e.target.id;
      if (!key) return;
      last = key;
      if (touched.indexOf(key) > -1) return;
      touched.push(key);
      if (kind === 'booking') { var p = picks(); p.step = key; send('booking_step', p); }
    });
    form.addEventListener('focusin', function (e) {
      if (e.target.type !== 'submit' && (e.target.name || e.target.id)) last = e.target.name || e.target.id;
    });
    form.addEventListener('submit', function () {
      submitted = true;
      last = 'send';
      if (kind === 'booking') send('booking_submit', picks());
    }, true);
    if (kind === 'booking' && error) {
      var shown = '';
      new MutationObserver(function () {
        var text = error.classList.contains('show') ? clean(error.textContent) : '';
        // our own "Please ..." hints are safe to send; a reply from the payment server might not be
        if (text && text !== shown) send('booking_error', { error_text: /^Please /.test(text) ? text : 'payment could not start' });
        shown = text;
      }).observe(error, { attributes: true, childList: true, characterData: true, subtree: true });
    }
    // Sent when the page is hidden (closed, left, or switched away from), once for each place people stop at.
    document.addEventListener('visibilitychange', function () {
      if (document.visibilityState !== 'hidden') return;
      if (submitted && card && card.classList.contains('sent')) return;
      var at = last || 'none';
      if (at === leftAt) return;
      leftAt = at;
      send(kind + '_leave', { last_step: at, steps_done: touched.length, seconds_on_form: Math.round((Date.now() - opened) / 1000) });
    });
  }
  all('#enquiry, #booking, [data-track-form]').forEach(function (f) {
    watchForm(f, f.getAttribute('data-track-form') || f.id);
  });
})();
