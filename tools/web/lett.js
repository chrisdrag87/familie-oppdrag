/* Uten service worker: det tavla spør Home Assistant om, hentes rett fra Python-koden i den ytre siden. */
(function () {
  'use strict';
  var ytre = window; while (!ytre.FO_SVAR && ytre !== ytre.parent) { ytre = ytre.parent; }
  var hent = window.fetch, EGNE = /^\/(api|ws)\//, ekteSett = Element.prototype.setAttribute, ferdige = {};
  window.FO_SETT = function () { return ytre.FO_SETT(); };
  function spor(metode, sti, nokkel, raa) {
    return new Promise(function (ok) { setTimeout(function () { ok(ytre.FO_SVAR(metode, sti, nokkel, raa)); }, 0); });
  }
  window.fetch = function (adr, valg) {
    if (typeof adr !== 'string' || !EGNE.test(adr)) { return hent.apply(window, arguments); }
    valg = valg || {}; var h = new Headers(valg.headers || {});
    return spor(valg.method || 'GET', adr, h.get('X-Tavle') || '', valg.body ? new TextEncoder().encode(valg.body) : null).then(function (s) {
      return new Response(s.body, { status: s.status, headers: { 'Content-Type': s.type } });
    });
  };
  // Bilder spør ikke gjennom fetch
  function adresse(adr) {
    ferdige[adr] = ferdige[adr] || spor('GET', adr, '', null).then(function (s) { return URL.createObjectURL(new Blob([s.body], { type: s.type })); });
    return ferdige[adr];
  }
  function bilde(e, navn, adr) { adresse(adr).then(function (u) { ekteSett.call(e, navn, u); }); }
  Element.prototype.setAttribute = function (navn, v) {
    if ((navn === 'src' || navn === 'href') && EGNE.test(v) && this.tagName !== 'A') { bilde(this, navn, String(v)); return; }
    ekteSett.call(this, navn, v);
  };
  var src = Object.getOwnPropertyDescriptor(HTMLImageElement.prototype, 'src');
  Object.defineProperty(HTMLImageElement.prototype, 'src', { configurable: true, enumerable: true, get: src.get, set: function (v) { if (EGNE.test(v)) { bilde(this, 'src', String(v)); } else { src.set.call(this, v); } } });
  window.FO_BILDE = function (adr, ferdig) { adresse(adr).then(ferdig); };
  function sjekk(e) {
    if (e.nodeType !== 1) { return; }
    [e].concat([].slice.call(e.querySelectorAll('img,image'))).forEach(function (x) {
      ['src', 'href'].forEach(function (n) { var v = x.getAttribute(n); if (v && EGNE.test(v) && x.tagName !== 'A') { bilde(x, n, v); } });
    });
  }
  new MutationObserver(function (l) { l.forEach(function (m) { [].forEach.call(m.addedNodes, sjekk); }); }).observe(document, { childList: true, subtree: true });
})();
