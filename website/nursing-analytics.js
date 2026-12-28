/* Optional GA4 for SarkariPe Nursing only. A verified property ID is intentionally
 * required before any Google script is fetched. Keep enhanced measurement,
 * Google signals, ads personalization and user-provided data collection off. */
(function (w, d) {
  'use strict';
  const MEASUREMENT_ID = ''; // Set only after the free GA4 web stream is verified.
  const origin = 'https://sarkaripe.pages.dev';
  const preferenceKey = 'sarkaripe-nursing-analytics-consent-v1';
  const supported = /^G-[A-Z0-9]+$/.test(MEASUREMENT_ID) && w.location.origin === origin;
  const modes = new Set(['learning', 'quick', 'revision', 'mcq_collection', 'pyq_collection', 'chapter_timed', 'grand_strict', 'grand_flexible']);
  const events = new Set(['practice_start', 'practice_question_checked', 'practice_complete', 'mock_start', 'mock_question_answered', 'mock_submit']);
  let loaded = false, sessionDenied = false;
  function blocked() {
    return w.navigator.globalPrivacyControl === true || w.navigator.doNotTrack === '1' || w.doNotTrack === '1';
  }
  function choice() {
    if (sessionDenied) return 'decline';
    try { return w.localStorage.getItem(preferenceKey); } catch { return null; }
  }
  function page() {
    const route = w.location.pathname;
    if (route === '/master-series' || route === '/master-series.html') return {url: origin + '/master-series.html', title: 'Nursing mock series'};
    if (route === '/' || route === '/index.html') return {url: origin + '/', title: 'Nursing study hub'};
    return null; // Never collect on privacy, backup, competition, or other exam pages.
  }
  function permitted() { return supported && !blocked() && choice() === 'allow' && !!page(); }
  function send() {
    if (!loaded || !permitted()) return;
    try { w.dataLayer.push(arguments); } catch { /* Analytics must not affect learning. */ }
  }
  function enable() {
    try {
      if (!permitted()) return;
      if (loaded) { w['ga-disable-' + MEASUREMENT_ID] = false; return; }
      const p = page();
      w['ga-disable-' + MEASUREMENT_ID] = false;
      w.dataLayer = w.dataLayer || [];
      loaded = true;
      send('consent', 'default', {analytics_storage:'granted', ad_storage:'denied', ad_user_data:'denied', ad_personalization:'denied'});
      send('js', new Date());
      send('config', MEASUREMENT_ID, {
        send_page_view:false, allow_google_signals:false, allow_ad_personalization_signals:false,
        cookie_expires:7776000, cookie_update:false, cookie_domain:'sarkaripe.pages.dev',
        cookie_flags:'SameSite=Lax;Secure', page_location:p.url, page_title:p.title, page_referrer:''
      });
      send('event', 'page_view', {send_to:MEASUREMENT_ID, page_location:p.url, page_title:p.title, page_referrer:''});
      const script = d.createElement('script');
      script.async = true;
      script.referrerPolicy = 'no-referrer';
      script.src = 'https://www.googletagmanager.com/gtag/js?id=' + encodeURIComponent(MEASUREMENT_ID);
      d.head.appendChild(script);
    } catch { /* Failure is fail-open for study, not for consent. */ }
  }
  function clearCookies() {
    try {
      for (const entry of d.cookie.split(';')) {
        const name = entry.trim().split('=')[0];
        if (name !== '_ga' && name !== '_ga_' + MEASUREMENT_ID.slice(2)) continue;
        for (const domain of ['', ';domain=sarkaripe.pages.dev']) d.cookie = name + '=; Max-Age=0; path=/; SameSite=Lax; Secure' + domain;
      }
    } catch { /* Storage can be unavailable. */ }
  }
  function disable() {
    if (supported) {
      w['ga-disable-' + MEASUREMENT_ID] = true;
      clearCookies();
    }
  }
  function track(event, mode) {
    try {
      if (!events.has(event) || !modes.has(mode) || !permitted()) return;
      enable();
      send('event', event, {send_to:MEASUREMENT_ID, practice_mode:mode});
    } catch { /* No study side effects or retry queue. */ }
  }
  function updateControls() {
    const controls = d.querySelector('[data-analytics-choices]');
    if (!controls) return;
    const status = controls.querySelector('[data-analytics-status]');
    const allow = controls.querySelector('[data-analytics-allow]');
    const decline = controls.querySelector('[data-analytics-decline]');
    if (!status || !allow || !decline) return;
    allow.disabled = !supported || blocked();
    status.textContent = !supported ? 'Optional analytics is not configured on this site.' : blocked() ? 'Your browser privacy signal keeps analytics disabled.' : choice() === 'allow' ? 'Optional analytics is allowed on this browser.' : 'Optional analytics is off.';
    allow.onclick = () => { if (!supported || blocked()) return; try { w.localStorage.setItem(preferenceKey,'allow'); sessionDenied = false; } catch { status.textContent='Could not save your choice. Analytics remains off.'; return; } updateControls(); };
    decline.onclick = () => { sessionDenied = true; let saved = true; try { w.localStorage.setItem(preferenceKey,'decline'); } catch { saved = false; } disable(); updateControls(); if (!saved) status.textContent = 'Analytics is off in this tab, but the browser could not save your choice. To withdraw across future visits, clear the site’s analytics cookies or enable site storage and decline again.'; };
  }
  if (supported && (choice() !== 'allow' || blocked())) disable();
  w.NursingAnalytics = Object.freeze({track});
  w.addEventListener('storage', e => { if (e.key !== preferenceKey && e.key !== null) return; if (e.newValue === 'allow') sessionDenied = false; if (choice() === 'allow' && !blocked()) enable(); else disable(); updateControls(); });
  if (d.readyState === 'loading') d.addEventListener('DOMContentLoaded', updateControls, {once:true}); else updateControls();
  enable();
})(window, document);
