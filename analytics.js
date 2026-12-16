// Visitor counts with Cloudflare Web Analytics, campaign tags passed on to
// the stores, and the right store for the nav's Download button. See privacy.html ("This website") and CLAUDE.md ("Analytics").
//
// - Cloudflare Web Analytics sets no cookies and stores nothing in the browser,
//   so there's no cookie banner anywhere. It reports page views, referrers,
//   countries, device types and browsers as totals, with no visitor identifier.
//   Replaced Google Analytics on 22 November 2026, which needed a banner.
// - Campaign tags in the address (utm_source, utm_medium, utm_campaign…) are
//   carried in the site's own links rather than stored, and added to every
//   Google Play link as Play's install referrer, so Play Console reports
//   installs per channel. App Store links get Apple's campaign token (ct)
//   once APPLE_PT is set, so App Store Connect → App Analytics → Acquisition
//   shows them too.
// - On an iPhone or iPad, Google Play buttons (.btn: the nav's Download
//   button) go to the App Store instead. The badges and text links, which
//   name their store, stay as they are. Reads the browser's user agent; stores nothing.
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

  // --- Campaign tags → the site's links and the Google Play install referrer ---
  var params = new URLSearchParams(window.location.search);
  var tags = UTM_PARAMS.filter(function (p) { return params.get(p); });
  var utm = tags.map(function (p) { return p + '=' + encodeURIComponent(params.get(p)); }).join('&');
  // Visits with no tags still say they came through the website. Play's
  // reports break installs down by source and campaign, so a campaign is
  // always sent.
  var referrer = utm || 'utm_source=zayvori.com&utm_medium=website';
  if (!params.get('utm_campaign')) referrer += '&utm_campaign=website';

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
    } else if (tags.length && url.origin === window.location.origin && !/^(mailto|tel):/.test(a.href)) {
      // Keep the tags for the next page of the visit (not for links within this page).
      if (url.pathname === window.location.pathname && url.hash) return;
      tags.forEach(function (p) { url.searchParams.set(p, params.get(p)); });
      a.href = url.toString();
    }
  });

  // --- Cloudflare Web Analytics ---------------------------------------------
  if (!/^[0-9A-Za-z]{20,}$/.test(CF_TOKEN)) return;
  var s = document.createElement('script');
  s.defer = true;
  s.src = 'https://static.cloudflareinsights.com/beacon.min.js';
  s.setAttribute('data-cf-beacon', JSON.stringify({ token: CF_TOKEN }));
  document.head.appendChild(s);
})();
