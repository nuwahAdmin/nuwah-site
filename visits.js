/* Nuwah Interiors - visit recordings, sent to our own Bloodstat (not to Google).
   TO SWITCH OFF: remove the /visits.js line at the top of site.js, run minify.py, publish.

   PRIVACY
     /book/ and everything under it: nothing is loaded and nothing is sent.
     Every field is cut out of the recording, not only masked, on every page. So is the home size on /enquire/.
     On /enquire/ no taps, pointer positions or typing are sent either, because where someone tapped gives the size away.
     What stands after ? in an address is cut off. No cookies. The visitor's IP address is not passed on.
   It loads after the page is ready. If our recorder is off or blocked, the page doesn't notice. */
(function () {
  if (window.nuwahVisits || /^\/book(\/|$|\.)/.test(location.pathname)) return;
  window.nuwahVisits = true;
  var HOST = 'https://visits.nwvisits.workers.dev', TOKEN = 'phc_k3yx26utayu5sdnsxur9yjbjmcj26axsi9egpfsy';
  var form = /^\/enquire(\/|$|\.)/.test(location.pathname);
  var PRIVATE = 'input,select,textarea,output,form fieldset,form .error,#booking,[data-private]';

  function short(s) { return s.replace(/(https?:\/\/[^\s?#"']+)[?#][^\s"']*/g, '$1'); }
  function clean(v, key) {
    if (typeof v === 'string') return v.length < 4000 ? short(v) : v;
    if (Array.isArray(v)) return v.map(function (x) { return clean(x); });
    if (v && typeof v === 'object') { var o = {}; Object.keys(v).forEach(function (k) { if (!/(^|_)(gclid|gad_source|gbraid|wbraid|fbclid|msclkid|ttclid|twclid|dclid|gclsrc|igshid|mc_cid|li_fat_id|rdt_cid|epik|qclid|sccid|irclid|_kx)$/.test(k)) { var n = short(k), c = clean(v[k]); o[n] = Array.isArray(o[n]) && Array.isArray(c) ? o[n].concat(c) : c; } }); return o; }   // heatmaps use addresses as names
    return v;
  }
  // Recording events (rrweb): type 4 is the address and window size, type 3 a change; its source 0 is the page itself, 3 scrolling, 4 resizing.
  function keep(e) { return !form || e.type !== 3 || [0, 3, 4, 8].indexOf(e.data && e.data.source) > -1; }
  function before(ev) {
    try {
      var p = ev.properties || {};
      if (ev.event === '$snapshot') {
        var d = p.$snapshot_data;
        if (!Array.isArray(d)) return null;
        p.$snapshot_data = d = d.filter(keep);
        d.forEach(function (e) { if (e.type === 4 && e.data && e.data.href) e.data.href = short(e.data.href); if (e.type === 5) e.data = clean(e.data); });
        if (!d.length) return null;
        return ev;
      }
      if (form && ['$pageview', '$pageleave'].indexOf(ev.event) < 0) return null;
      ev.properties = clean(p);
      if (ev.$set) ev.$set = clean(ev.$set);
      if (ev.$set_once) ev.$set_once = clean(ev.$set_once);
      return ev;
    } catch (x) { return null; }   // better nothing than something unchecked
  }

  function start() {
    var lib = window.nuwahVisitsLib; if (!lib) return;
    try {
      window._POSTHOG_REMOTE_CONFIG = {}; window._POSTHOG_REMOTE_CONFIG[TOKEN] = { siteApps: [], config: {
        supportedCompression: ['gzip-js'], autocapture_opt_out: form, heatmaps: !form, hasFeatureFlags: false, surveys: false, siteApps: [], isAuthenticated: false, toolbarParams: {},
        defaultIdentifiedOnly: true, elementsChainAsString: true, capturePerformance: false, captureDeadClicks: false, autocaptureExceptions: false, analytics: { endpoint: '/i/v0/e/' },
        sessionRecording: { endpoint: '/s/', recorderVersion: 'v2', consoleLogRecordingEnabled: false, networkPayloadCapture: null, version: 1 } } };
      lib.posthog.init(TOKEN, {
        api_host: HOST, ui_host: HOST, extensionClasses: lib.ext, before_send: before,
        persistence: 'localStorage', person_profiles: 'identified_only', ip: false,
        disable_external_dependency_loading: true, advanced_disable_flags: true, disable_surveys: true, opt_in_site_apps: false,
        autocapture: !form, rageclick: !form, capture_heatmaps: !form, capture_dead_clicks: false, capture_performance: false, capture_exceptions: false, enable_recording_console_log: false,
        session_recording: { maskAllInputs: true, blockSelector: PRIVATE, recordHeaders: false, recordBody: false, recordCrossOriginIframes: false, compress_events: false, captureCanvas: { recordCanvas: false } }
      });
    } catch (e) {}
  }
  function load() { var s = document.createElement('script'); s.src = '/visits-lib.js?v=1469'; s.onload = start; document.head.appendChild(s); }
  function soon() { setTimeout(function () { window.requestIdleCallback ? requestIdleCallback(load, { timeout: 3000 }) : load(); }, 600); }
  if (document.readyState === 'complete') soon(); else window.addEventListener('load', soon);
})();
