/* Skjermer uten innlogging, for eksempel et gammelt nettbrett: vis koden, vent til en voksen har skrevet den inn, og last siden på nytt.
   Felles for tavla og barnesiden. Skrevet for Safari 12. */
window.SKJERM = (function () {
  'use strict';
  var ha = null, vises = false, S = window.FOSprak;
  try { ha = window.top.document.querySelector('home-assistant'); } catch (e) { ha = null; }
  function t(s) { return S.t(s); }
  function el(tag, stil, tekst, kids) { var e = document.createElement(tag); e.style.cssText = stil; if (tekst) { e.textContent = tekst; } (kids || []).forEach(function (k) { if (k) { e.appendChild(k); } }); return e; }
  function par(body) {
    return fetch('/api/familie_oppdrag/skjerm/par', { method: 'POST', cache: 'no-store', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-Skjerm': '1' }, body: JSON.stringify(body) }).then(function (r) {
      return r.json().then(function (j) { return S.klar(j, ''); }).then(function (j) { if (!r.ok) { var e = new Error(j.message || ''); e.kode = j.code; throw e; } return j; });
    });
  }
  function koble(hva, barn) {
    if (vises || ha) { return; } vises = true;
    var ut = el('div', 'position:fixed;left:0;top:0;right:0;bottom:0;z-index:9999;overflow:auto;background:#1f3b3d;color:#fff;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;text-align:center;-webkit-text-size-adjust:100%'), klokke = null, prov = null, utgaar = 0;
    ut.setAttribute('role', 'dialog'); document.body.appendChild(ut);
    function knapp(tekst, f) { var b = el('button', 'display:inline-block;margin:10px 8px 0;padding:0 26px;min-height:54px;border:2px solid #7fa5a5;border-radius:27px;background:none;color:#fff;font:600 18px/1.2 inherit;font-family:inherit', t(tekst)); b.onclick = f; return b; }
    function vis(kids) { ut.innerHTML = ''; ut.appendChild(el('div', 'max-width:640px;margin:0 auto;padding:' + (window.innerHeight < 620 ? 20 : 56) + 'px 22px 30px', '', kids)); }
    function logginn() { return knapp('Logg inn i stedet', function () { window.location.href = '/familietavla'; }); }
    function feil(e) {
      clearInterval(klokke); clearTimeout(prov);
      if (e.kode && e.kode !== 'ikke_klar') { vis([el('h1', 'font-size:30px;line-height:1.2;margin:0 0 14px', t('Koble til skjermen')), el('p', 'font-size:20px;line-height:1.45;margin:0 0 14px', t(e.message)), knapp('Prøv igjen', ny), logginn()]); return; }
      vis([el('p', 'font-size:22px;line-height:1.4', t('Får ikke kontakt med Home Assistant. Prøver igjen.'))]); prov = setTimeout(ny, 5000);
    }
    function ny() {
      clearInterval(klokke); clearTimeout(prov);
      par({ hva: hva, barn: barn || null }).then(function (j) {
        utgaar = Date.now() + 570000;
        var kode = el('div', 'margin:22px auto;padding:20px 10px;border-radius:24px;background:#fff;color:#16302f;font-weight:800;font-size:' + Math.min(76, Math.floor((Math.min(window.innerWidth, 640) - 70) / 6)) + 'px;line-height:1.1;letter-spacing:.12em;text-indent:.12em;white-space:nowrap;font-family:Menlo,Consolas,"Courier New",monospace', j.kode);
        kode.setAttribute('aria-label', j.kode.split('').join(' '));
        vis([el('h1', 'font-size:32px;font-weight:700;line-height:1.2;margin:0 0 10px', t('Koble til skjermen')), el('p', 'font-size:20px;line-height:1.45;margin:0', t('En voksen skriver inn denne koden i Home Assistant på telefonen eller PC-en:')), kode,
          el('p', 'font-size:19px;line-height:1.5;margin:0 0 6px;text-align:left', '1. ' + t('Åpne Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet.')),
          el('p', 'font-size:19px;line-height:1.5;margin:0 0 18px;text-align:left', '2. ' + t('Velg «Koble til en skjerm», og skriv inn koden.')),
          el('p', 'font-size:17px;line-height:1.45;margin:0 0 8px;color:#c5d8d7', t('Dette gjøres bare én gang. Siden åpnes av seg selv etterpå.')), logginn()]);
        klokke = setInterval(function () {
          if (Date.now() > utgaar) { ny(); return; }
          par({ hemmelig: j.hemmelig }).then(function (k) { if (k.klar) { clearInterval(klokke); window.location.reload(); } }, function (e) { if (e.kode === 'utgatt') { ny(); } });
        }, 3000);
      }, feil);
    }
    ny();
  }
  return {
    // Inne i Home Assistant følger innloggingen med. Ellers brukes adressene for skjermer, som krever nøkkelen til skjermen
    api: '/api/familie_oppdrag/' + (ha ? '' : 'skjerm/'),
    hent: function (url, opt) {
      if (!ha) { opt = opt || {}; opt.headers = opt.headers || {}; opt.headers['X-Skjerm'] = '1'; opt.credentials = 'same-origin'; return fetch(url, opt); }
      if (!ha.hass || !ha.hass.fetchWithAuth) { return Promise.reject(new TypeError('Failed to fetch')); }
      return ha.hass.fetchWithAuth(url, opt);
    },
    inne: !!ha,
    koble: koble
  };
})();
