// Visitor counts with Cloudflare Web Analytics, Google Analytics for visitors who
// accept it, campaign tags passed on to the stores, and the right store for the
// nav's Download button. See privacy.html ("This website") and cookies.html.
//
// - Cloudflare Web Analytics sets no cookies and stores nothing in the browser,
//   so it runs for everyone. It reports page views, referrers, countries, device
//   types and browsers as totals, with no visitor identifier.
// - Google Analytics 4 in basic consent mode: its script isn't even requested
//   until the visitor accepts in the banner, so there are no Google requests and
//   no cookies before that, or after a rejection. It's here to show how people
//   find the site (search engines, sites, campaigns), not who they are.
// - ?from=<host> is the site or search engine that sent a visitor, passed on by
//   the arrival redirect and, until they've chosen about cookies, by the site's
//   own links, since the browser would only name this site. It's taken out of
//   the address at once and nothing is stored.
// - Campaign tags in the address (utm_source, utm_medium, utm_campaign…) are
//   carried in the site's own links rather than stored, and added to every
//   Google Play link as Play's install referrer, so Play Console reports
//   installs per channel. App Store links get Apple's campaign token (ct)
//   once APPLE_PT is set, so App Store Connect → App Analytics → Acquisition
//   shows them too.
// - On an iPhone or iPad, Google Play buttons (.btn: the nav's Download
//   button) go to the App Store instead. The badges and text links, which
//   name their store, stay as they are. Reads the browser's user agent; stores nothing.
// - Store clicks are GA4's own outbound "click" event (enhanced measurement),
//   told apart by link_domain: apps.apple.com or play.google.com. Don't add a
//   click event here as well, or every tap is counted twice.
(function () {
  var CF_TOKEN = 'adf4def97174484e8c10831c3a199557'; // Cloudflare dashboard → Web Analytics → zayvori.com (public, not a secret)
  // Apple's provider token (App Store Connect → App Analytics → Acquisition →
  // Campaigns → "Generate a campaign link", the pt= value). Public, not a
  // secret. Empty: App Store links get no campaign.
  var APPLE_PT = '129934106';
  var APP_STORE = 'https://apps.apple.com/app/zayvori-next-step-to-do-list/id6843317455';
  var ua = navigator.userAgent || '';
  var appleTouch = /iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1);
  var UTM_PARAMS = ['utm_source', 'utm_medium', 'utm_campaign', 'utm_term', 'utm_content'];

  // --- The cookie choice, kept in this browser --------------------------------
  var KEY = 'zayvori-consent'; // localStorage: { choice: 'granted' | 'denied', at: time }
  var DAYS = 180; // how long a choice lasts before asking again
  function savedChoice() {
    try {
      var saved = JSON.parse(window.localStorage.getItem(KEY));
      var age = Date.now() - saved.at;
      if ((saved.choice === 'granted' || saved.choice === 'denied') && age >= 0 && age < DAYS * 864e5) return saved.choice;
    } catch (e) { /* nothing saved, or storage refused */ }
    return null;
  }

  // --- Campaign tags → the site's links and the Google Play install referrer ---
  var params = new URLSearchParams(window.location.search);
  var tags = UTM_PARAMS.filter(function (p) { return params.get(p); });
  var utm = tags.map(function (p) { return p + '=' + encodeURIComponent(params.get(p)); }).join('&');
  // Visits with no tags still say they came through the website. Play's
  // reports break installs down by source and campaign, so a campaign is
  // always sent.
  var referrer = utm || 'utm_source=zayvori.com&utm_medium=website';
  if (!params.get('utm_campaign')) referrer += '&utm_campaign=website';

  // Where the visitor came from, when this page's own referrer no longer says.
  var from = params.get('from') || '';
  if (!/^[a-z0-9.-]+\.[a-z]{2,}$/i.test(from)) from = '';
  if (params.has('from')) {
    params.delete('from');
    window.history.replaceState(null, '', window.location.pathname + (params.toString() ? '?' + params : '') + window.location.hash);
  }
  var sender = from;
  if (!sender && !tags.length) {
    try {
      var ref = new URL(document.referrer);
      if (/^https?:$/.test(ref.protocol) && ref.host !== window.location.host) sender = ref.host;
    } catch (e) { /* no referrer */ }
  }
  var carry = sender && !savedChoice();

  document.querySelectorAll('a[href]').forEach(function (a) {
    var url;
    try { url = new URL(a.href, window.location.href); } catch (e) { return; }
    if (appleTouch && a.classList.contains('btn') && url.hostname === 'play.google.com') {
      url = new URL(APP_STORE);
    }
    if (url.hostname === 'play.google.com' && url.pathname === '/store/apps/details') {
      url.searchParams.set('referrer', referrer);
      a.href = url.toString();
    } else if (url.hostname === 'apps.apple.com') {
      if (APPLE_PT) {
        // Apple allows a campaign name of up to 40 characters.
        var ct = (params.get('utm_campaign') && params.get('utm_source')
          ? params.get('utm_source') + '-' + params.get('utm_campaign')
          : params.get('utm_source') || 'website').slice(0, 40);
        url.searchParams.set('pt', APPLE_PT);
        url.searchParams.set('ct', ct);
        url.searchParams.set('mt', '8');
      }
      a.href = url.toString();
    } else if ((tags.length || carry) && url.origin === window.location.origin && !/^(mailto|tel):/.test(a.href)) {
      // Keep the tags for the next page of the visit (not for links within this page).
      if (url.pathname === window.location.pathname && url.hash) return;
      tags.forEach(function (p) { url.searchParams.set(p, params.get(p)); });
      if (carry) url.searchParams.set('from', sender);
      a.href = url.toString();
    }
  });

  // --- Cloudflare Web Analytics ---------------------------------------------
  if (/^[0-9A-Za-z]{20,}$/.test(CF_TOKEN)) {
    var s = document.createElement('script');
    s.defer = true;
    s.src = 'https://static.cloudflareinsights.com/beacon.min.js';
    s.setAttribute('data-cf-beacon', JSON.stringify({ token: CF_TOKEN }));
    document.head.appendChild(s);
  }

  // --- Google Analytics 4, only with consent --------------------------------
  // The banner's words are in the page, in its language (.consent, from tools/make_pages.py).
  var GA_ID = 'G-7WECL7NJNR'; // GA4 → Admin → Data streams → zayvori.com (public, not a secret)
  var DISABLE = 'ga-disable-' + GA_ID; // Google's own off switch, checked before anything is sent or stored
  var banner = document.querySelector('.consent');
  if (!banner) return;

  var choice = null; // kept here too, for browsers that refuse storage
  var loaded = false;
  var opener = null;

  function start() {
    window[DISABLE] = false;
    if (loaded) return; // accepted again on the same page: still one page view
    loaded = true;
    window.dataLayer = window.dataLayer || [];
    var gtag = function () { window.dataLayer.push(arguments); };
    gtag('consent', 'default', { analytics_storage: 'denied', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied' });
    gtag('consent', 'update', { analytics_storage: 'granted' }); // advertising stays denied, always
    gtag('set', 'allow_google_signals', false);
    gtag('set', 'allow_ad_personalization_signals', false);
    gtag('set', 'ads_data_redaction', true);
    gtag('set', 'cookie_expires', 0); // session cookies: nobody is recognized on their next visit
    gtag('set', 'cookie_flags', 'SameSite=Lax;Secure');
    if (from) gtag('set', 'page_referrer', 'https://' + from + '/');
    gtag('js', new Date());
    gtag('config', GA_ID);
    var g = document.createElement('script');
    g.async = true;
    g.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
    document.head.appendChild(g);
  }

  // Nothing is recorded from here on. A tap made just before, while accepted, may
  // still go out: Google's script holds events for up to 5 seconds.
  function stop() {
    window[DISABLE] = true;
    clearCookies();
    if (!loaded) return;
    // Google's script may be writing them at this very moment: make sure.
    window.setTimeout(clearCookies, 1000);
    window.addEventListener('pagehide', clearCookies);
  }

  function clearCookies() {
    if (!window[DISABLE]) return; // accepted again since
    document.cookie.split(';').forEach(function (c) {
      var name = c.split('=')[0].trim();
      if (!/^_ga(_|$)/.test(name)) return;
      ['', ';domain=' + location.hostname, ';domain=.' + location.hostname.replace(/^www\./, '')].forEach(function (d) {
        document.cookie = name + '=;path=/;max-age=0' + d;
      });
    });
  }

  function apply() { if (choice === 'granted') start(); else stop(); }

  function show() {
    banner.querySelectorAll('[data-consent-now]').forEach(function (el) {
      el.hidden = el.getAttribute('data-consent-now') !== choice;
    });
    banner.hidden = false;
  }

  banner.querySelectorAll('[data-consent]').forEach(function (b) {
    b.addEventListener('click', function () {
      choice = b.getAttribute('data-consent');
      try { window.localStorage.setItem(KEY, JSON.stringify({ choice: choice, at: Date.now() })); } catch (e) { /* lasts for this page */ }
      apply();
      banner.hidden = true;
      if (opener) opener.focus({ preventScroll: true });
      opener = null;
    });
  });

  // "Cookie settings", in every footer and on cookies.html.
  document.querySelectorAll('[data-cookie-settings]').forEach(function (b) {
    b.hidden = false;
    b.addEventListener('click', function () {
      opener = b;
      show();
      banner.focus({ preventScroll: true });
    });
  });

  // A choice made in another tab counts here too.
  window.addEventListener('storage', function (e) {
    if (e.key !== KEY && e.key !== null) return;
    choice = savedChoice();
    apply();
    banner.hidden = choice !== null;
  });

  choice = savedChoice();
  apply();
  if (!choice) show();
})();
