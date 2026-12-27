(function () {
  'use strict';
  var API = '/api/familie_oppdrag/tavle/', FRA = 7, TIL = 22, HVILE = 180000;
  var inHA = false;
  try { inHA = window.top !== window.self; } catch (e) { inHA = true; }
  var D = window.DRAKT || {}, T = null, DRAKTNAVN = document.documentElement.className.slice(2), LAAST = !/[?&]auto=1/.test(location.search) && /[?&]drakt=/.test(location.search), rot = document.getElementById('rot'), st = null, off = 0, fane = 'idag', dagvalg = null, uke = 0, skjul = {}, ark = null, varetekst = '', melding = '', feil = false, sist = Date.now(), mtid = 0;
  var DAGER = ['søndag', 'mandag', 'tirsdag', 'onsdag', 'torsdag', 'fredag', 'lørdag'];
  var KORT = ['Ma', 'Ti', 'On', 'To', 'Fr', 'Lø', 'Sø'];
  var MND = ['januar', 'februar', 'mars', 'april', 'mai', 'juni', 'juli', 'august', 'september', 'oktober', 'november', 'desember'];

  var S = window.FOSprak, t_ = S.t;
  function h(tag, a, kids) {
    var el = document.createElement(tag);
    Object.keys(a || {}).forEach(function (k) {
      if (k === 'text') { el.textContent = t_(a[k]); }
      else if (k === 'raa') { el.textContent = a[k]; }  // skal ikke oversettes
      else if (k === 'placeholder' || k === 'aria-label' || k === 'title' || k === 'alt') { el.setAttribute(k, t_(a[k])); }
      else if (k.indexOf('on') === 0) { el.addEventListener(k.slice(2), a[k]); }
      else if (a[k] === true) { el.setAttribute(k, ''); }
      else if (a[k] !== false && a[k] !== null && a[k] !== undefined) { el.setAttribute(k, a[k]); }
    });
    (kids || []).forEach(function (c) { if (c !== null && c !== undefined) { el.appendChild(typeof c === 'string' ? document.createTextNode(t_(c)) : c); } });
    return el;
  }

  // Dager og måneder brukes også til regning og tolking, så de byttes når språket er lastet
  S.ved = function (d) { [[DAGER, d._dager], [MND, d._mnd], [KORT, d._kort]].forEach(function (x) { if (x[1]) { x[1].forEach(function (o, i) { x[0][i] = o; }); } }); };

  // ---------- tid ----------
  function naa() { return new Date(Date.now() + off); }
  function to(n) { return ('0' + n).slice(-2); }
  function iso(d) { return d.getFullYear() + '-' + to(d.getMonth() + 1) + '-' + to(d.getDate()); }
  function pluss(d, n) { return new Date(d.getFullYear(), d.getMonth(), d.getDate() + n); }
  function fraIso(s) { var p = s.slice(0, 10).split('-'); return new Date(+p[0], p[1] - 1, +p[2]); }
  function kl(s) { var d = new Date(s); return to(d.getHours()) + ':' + to(d.getMinutes()); }
  function stor(s) { return s.charAt(0).toUpperCase() + s.slice(1); }
  function mandag(d) { return pluss(d, -((d.getDay() + 6) % 7)); }
  function ukenr(d) { var t = pluss(d, 3 - ((d.getDay() + 6) % 7)), j = new Date(t.getFullYear(), 0, 4); return 1 + Math.round(((t - j) / 864e5 - 3 + ((j.getDay() + 6) % 7)) / 7); }
  function mobil() { return window.innerWidth <= 760; }

  // ---------- samtale med Home Assistant ----------
  function call(path, body, nokkel) {
    var opt = { headers: {}, cache: 'no-store' }, ha = null;
    if (nokkel) { opt.headers['X-Tavle'] = nokkel; }
    if (body) { opt.method = 'POST'; opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
    try { ha = inHA && window.top.document.querySelector('home-assistant').hass; } catch (e) { ha = null; }
    return (ha && ha.fetchWithAuth ? ha.fetchWithAuth(API + path, opt) : fetch(API + path, opt)).then(function (r) {
      return r.json().then(function (j) { return S.klar(j, ''); }).then(function (j) { if (!r.ok) { var e = new Error(j.message || 'Noe gikk galt.'); e.kode = j.code; throw e; } return j; });
    });
  }
  function ta(j) {
    if (j.theme !== DRAKTNAVN && !LAAST) { location.replace(location.pathname + '?auto=1&drakt=' + j.theme + (window.UTGAVE || '').replace('?', '&') + '#' + fane); }  // familien har valgt et annet utseende
    st = j; st.events.forEach(function (e) { if (!e.people.length) { e.people = j.people.map(function (p) { return p.id; }); } });  // uten navn gjelder avtalen alle
    off = Date.parse(j.now) - Date.now(); }
  // Skjermen viser endringen med en gang, og Home Assistant får beskjed i bakgrunnen.
  // Svar som er eldre enn det siste trykket, brukes ikke. Ellers ville varer hoppet tilbake et øyeblikk.
  var underveis = 0, trykk = 0, forrige = '', senere = 0;
  function nettfeil(e) { return e.message === 'Failed to fetch' || e.name === 'TypeError'; }
  function likt(j) { var n = j.now, t; j.now = ''; t = JSON.stringify(j); j.now = n; if (t === forrige) { return true; } forrige = t; return false; }
  function ukesok() { return uke ? '?uke=' + iso(pluss(mandag(naa()), uke * 7)) : ''; }
  function hent() {
    var nr = trykk, forste = !st;
    call('state' + ukesok()).then(function (j) {
      if (nr !== trykk || underveis || senere) { return; }
      var samme = likt(j); ta(j); if (feil) { si(''); }
      if ((!samme || forste) && !skriver() && !ark) { tegn(); }
    }, function (e) { si(nettfeil(e) ? 'Får ikke kontakt med Home Assistant. Prøver igjen.' : e.message, true); });
  }
  // skjema: det som ble fylt ut. Går lagringen galt, kommer det tilbake.
  function gjor(path, body, ok, skjema) {
    trykk += 1; underveis += 1;
    call(path + ukesok(), body).then(function (j) {
      underveis -= 1;
      if (!underveis) { if (!senere) { likt(j); } ta(j); if (!senere) { tegn(); } }
      if (ok) { si(typeof ok === 'function' ? ok(j) : ok); }
    }, function (e) { underveis -= 1; forrige = ''; if (skjema) { ark = skjema; } si(nettfeil(e) ? 'Får ikke kontakt. Prøv igjen.' : e.message, true); tegn(); hent(); });
  }
  function tegnSnart(ms) { clearTimeout(senere); senere = setTimeout(function () { senere = 0; tegn(); }, ms); }
  // En liten melding nederst. Den flytter ingenting på skjermen.
  function si(t, f) {
    var g = document.querySelector('.melding'); if (g) { g.parentNode.removeChild(g); }
    clearTimeout(mtid); melding = t; feil = !!f;
    if (!t) { return; }
    if (!st) { rot.textContent = t_(t); return; }
    document.body.appendChild(h('button', { 'class': 'melding' + (feil ? ' feil' : ''), role: 'status', onclick: function () { si(''); }, text: t }));
    mtid = setTimeout(function () { si(''); }, f ? 8000 : 2600);
  }
  function skriver() { var a = document.activeElement; return !!(a && a.tagName === 'INPUT' && a.value); }

  // ---------- data ----------
  function person(id) { return st.people.filter(function (p) { return p.id === id; })[0]; }
  function farge(id) { var p = person(id); return p ? p.color : '#6b7f84'; }
  function navn(ids) {
    var n = ids.map(function (i) { var p = person(i); return p ? p.name : ''; }).filter(Boolean);
    return n.length > 2 && n.length === st.people.length ? 'alle' : n.length > 1 ? n.slice(0, -1).join(', ') + ' og ' + n[n.length - 1] : n[0] || '';
  }
  function striper(ids) {  // én farge per person, under hverandre
    var f = ids.length ? ids.map(farge) : ['#6b7f84'], d = 100 / f.length;
    return 'linear-gradient(to bottom,' + f.map(function (c, i) { return c + ' ' + d * i + '%,' + c + ' ' + d * (i + 1) + '%'; }).join(',') + ')';
  }
  function samme(e, dag) { return e.all_day ? e.start.slice(0, 10) <= dag && dag < e.end.slice(0, 10) : iso(new Date(e.start)) <= dag && dag <= iso(new Date(Date.parse(e.end) - 1)); }
  function avtaler(dag) { return st.events.filter(function (e) { return samme(e, dag); }); }
  function middagEtter(dag) { return st.dinners[dag]; }

  var IK = {
    sol: '<circle cx="12" cy="12" r="5" fill="#f0a80e"/><path d="M12 1.5v3M12 19.5v3M1.5 12h3M19.5 12h3M4.6 4.6l2.1 2.1M17.3 17.3l2.1 2.1M4.6 19.4l2.1-2.1M17.3 6.7l2.1-2.1" stroke="#f0a80e" stroke-width="2" stroke-linecap="round"/>',
    maane: '<path d="M19.5 14.6A8 8 0 0 1 9.4 4.5a8 8 0 1 0 10.1 10.1z" fill="#8aa0c8"/>',
    sky: '<path d="M7 19a4.5 4.5 0 0 1-.6-9A6 6 0 0 1 18 9.6 4.7 4.7 0 0 1 17.5 19z" fill="#8fa5ab"/>',
    delt: '<circle cx="8.5" cy="8" r="4.5" fill="#f0a80e"/><path d="M9 20a4 4 0 0 1-.5-8 5.2 5.2 0 0 1 10-.3A4.2 4.2 0 0 1 18 20z" fill="#8fa5ab"/>',
    regn: '<path d="M7 15a4.5 4.5 0 0 1-.6-9A6 6 0 0 1 18 5.6 4.7 4.7 0 0 1 17.5 15z" fill="#7b949b"/><path d="M8 18l-1 3.5M12.5 18l-1 3.5M17 18l-1 3.5" stroke="#1f78d1" stroke-width="2.2" stroke-linecap="round"/>',
    sno: '<path d="M7 15a4.5 4.5 0 0 1-.6-9A6 6 0 0 1 18 5.6 4.7 4.7 0 0 1 17.5 15z" fill="#8fa5ab"/><g fill="#5aa9e6"><circle cx="7.5" cy="19.5" r="1.6"/><circle cx="12" cy="21" r="1.6"/><circle cx="16.500" cy="19.500" r="1.600"/></g>',
    torden: '<path d="M7 14a4.500 4.500 0 0 1-.6-9A6 6 0 0 1 18 4.600 4.700 4.700 0 0 1 17.500 14z" fill="#7b949b"/><path d="M12.500 12l-4 6h3l-1.500 5 5.500-7h-3l1.500-4z" fill="#f0a80e"/>',
    taake: '<path d="M4 8h16M6 12h14M4 16h14" stroke="#8fa5ab" stroke-width="2.400" stroke-linecap="round"/>'
  };
  var FIK = {
    idag: '<path d="M3.5 11.5L12 4l8.500 7.500M6 10v9.500h12V10M10 19.500v-5h4v5"/>', kalender: '<path d="M4 6.500h16V20H4zM4 10.500h16M8 3.500v5M16 3.500v5"/>', middag: '<path d="M7 3v18M4 3v5a3 3 0 0 0 6 0V3M17 21v-7M17 14c-2.500 0-3-3-3-5.500S15 3 17 3z"/>',
    handle: '<path d="M3.500 9.500h17L18.500 20h-13zM8 9.500l3-6M16 9.500l-3-6"/>', foreldre: '<circle cx="8.500" cy="7.500" r="3.500"/><path d="M2.500 20c0-9 12-9 12 0"/><circle cx="17" cy="9" r="2.800"/><path d="M16.500 14.200c3.500-.4 5.500 2 5.500 5.300"/>', oppdrag: '<path d="M12 3.500l2.600 5.400 5.900.800-4.300 4.100 1 5.900L12 16.900 6.800 19.700l1-5.900L3.500 9.700l5.900-.800z"/>'
  };
  function fikon(n) { var s = h('span'); s.innerHTML = '<svg class="fik" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + FIK[n] + '</svg>'; return s.firstChild; }
  // Dyrene familien kan velge mellom. Hvert hode er 100 x 100.
  function oyne(y, a, b) { return '<circle cx="' + a + '" cy="' + y + '" r="4.6" fill="#23191a"/><circle cx="' + b + '" cy="' + y + '" r="4.6" fill="#23191a"/>'; }
  function speil(p) { return p + '<g transform="translate(100 0) scale(-1 1)">' + p + '</g>'; }
  var DYR = {
    rev: speil('<path d="M10 10l34 20-26 26z" fill="#e2703a"/><path d="M17 19l18 11-14 14z" fill="#4a2a22"/>') + '<path d="M50 24c26 0 40 18 38 34-3 18-22 32-38 35-16-3-35-17-38-35-2-16 12-34 38-34z" fill="#ef8145"/>' + speil('<path d="M12 57c12-6 28 0 38 36-16-3-35-17-38-36z" fill="#fff4e4"/>') + oyne(56, 34, 66) + '<ellipse cx="50" cy="88" rx="7" ry="5.500" fill="#23191a"/>',
    bjorn: speil('<circle cx="22" cy="26" r="15" fill="#7a4d33"/><circle cx="22" cy="26" r="7.500" fill="#d9a883"/>') + '<circle cx="50" cy="55" r="39" fill="#8d5b3e"/><ellipse cx="50" cy="70" rx="20" ry="16" fill="#e9c8a8"/>' + oyne(50, 33, 67) + '<ellipse cx="50" cy="63" rx="7" ry="5" fill="#23191a"/><path d="M50 68v6m-8 1c3 4 13 4 16 0" stroke="#23191a" stroke-width="2.600" fill="none" stroke-linecap="round"/>',
    ugle: speil('<path d="M12 12l32 14-26 20z" fill="#3e7180"/>') + '<path d="M50 20c28 0 38 20 38 40S72 94 50 94 12 80 12 60s10-40 38-40z" fill="#4f8896"/><path d="M50 60c18 0 26 12 24 22-6 8-14 12-24 12s-18-4-24-12c-2-10 6-22 24-22z" fill="#d7e8e6"/>' + speil('<circle cx="33" cy="49" r="17" fill="#fff"/><circle cx="35" cy="50" r="8" fill="#23191a"/><circle cx="38" cy="47" r="2.600" fill="#fff"/>') + '<path d="M50 56l8 8-8 11-8-11z" fill="#f3a51f"/>',
    kanin: speil('<ellipse cx="35" cy="24" rx="11" ry="24" fill="#e9e3ee"/><ellipse cx="35" cy="26" rx="5" ry="17" fill="#f2b6c0"/>') + '<ellipse cx="50" cy="65" rx="35" ry="30" fill="#f6f1f8"/>' + speil('<circle cx="26" cy="73" r="6.500" fill="#f7c7cf"/>') + oyne(61, 36, 64) + '<path d="M44 70h12l-6 6z" fill="#dd6f83"/><path d="M50 76v4m-7 1c3 3 11 3 14 0" stroke="#23191a" stroke-width="2.400" fill="none" stroke-linecap="round"/>',
    katt: speil('<path d="M14 10l30 18-28 22z" fill="#5a5f73"/><path d="M20 19l15 10-13 11z" fill="#f2b6c0"/>') + '<ellipse cx="50" cy="58" rx="39" ry="34" fill="#6d738a"/><ellipse cx="50" cy="72" rx="18" ry="13" fill="#eceef4"/>' + oyne(53, 34, 66) + '<path d="M44 65h12l-6 6z" fill="#dd6f83"/><path d="M50 71v4m-7 1c3 3 11 3 14 0" stroke="#23191a" stroke-width="2.400" fill="none" stroke-linecap="round"/>',
    frosk: speil('<circle cx="28" cy="27" r="17" fill="#5aa84f"/><circle cx="28" cy="26" r="10.500" fill="#fff"/><circle cx="29" cy="27" r="5.500" fill="#23191a"/>') + '<ellipse cx="50" cy="62" rx="42" ry="31" fill="#69bb5c"/>' + speil('<circle cx="22" cy="68" r="6.500" fill="#f39a8f"/>') + '<path d="M28 69c10 13 34 13 44 0" stroke="#23191a" stroke-width="3" fill="none" stroke-linecap="round"/>',
    pingvin: '<path d="M50 10c26 0 38 20 38 44S74 94 50 94 12 78 12 54s12-44 38-44z" fill="#2f3a4d"/><path d="M50 38c6-12 28-10 26 14-1 22-12 34-26 34S25 74 24 52c-2-24 20-26 26-14z" fill="#fff"/>' + oyne(50, 37, 63) + '<path d="M41 60h18l-9 10z" fill="#f3a51f"/>',
    hund: '<ellipse cx="50" cy="55" rx="35" ry="36" fill="#e8c9a0"/>' + speil('<path d="M22 22c-14 2-18 22-14 42 2 8 12 8 15 0 3-12 6-24 12-34z" fill="#8a5a3a"/>') + '<path d="M50 20c14 0 20 12 14 30H36c-6-18 0-30 14-30z" fill="#f6e6cf"/><ellipse cx="50" cy="72" rx="18" ry="15" fill="#f6e6cf"/>' + oyne(50, 34, 66) + '<ellipse cx="50" cy="65" rx="8" ry="6" fill="#23191a"/><path d="M50 71v5" stroke="#23191a" stroke-width="2.600"/><path d="M43 77c3 3 11 3 14 0v6c0 9-14 9-14 0z" fill="#e4707f"/>',
    panda: speil('<circle cx="21" cy="24" r="15" fill="#2a2d36"/>') + '<circle cx="50" cy="55" r="39" fill="#fff"/>' + speil('<ellipse cx="33" cy="51" rx="11" ry="14" transform="rotate(24 33 51)" fill="#2a2d36"/><circle cx="35" cy="50" r="4.600" fill="#fff"/><circle cx="35.500" cy="50.500" r="2.600" fill="#23191a"/>') + '<ellipse cx="50" cy="68" rx="7" ry="5" fill="#23191a"/><path d="M50 73v3m-8 1c3 4 13 4 16 0" stroke="#23191a" stroke-width="2.600" fill="none" stroke-linecap="round"/>',
    love: '<g fill="#c96f24"><circle cx="50" cy="52" r="42"/><circle cx="50" cy="12" r="11"/><circle cx="22" cy="22" r="12"/><circle cx="78" cy="22" r="12"/><circle cx="10" cy="48" r="11"/><circle cx="90" cy="48" r="11"/><circle cx="18" cy="76" r="12"/><circle cx="82" cy="76" r="12"/><circle cx="50" cy="91" r="9"/></g><circle cx="50" cy="55" r="31" fill="#f6bf55"/><ellipse cx="50" cy="68" rx="15" ry="11" fill="#fff0d0"/>' + oyne(51, 38, 62) + '<path d="M43 60h14l-7 7z" fill="#5a2c1a"/><path d="M50 67v4m-7 1c3 3 11 3 14 0" stroke="#5a2c1a" stroke-width="2.600" fill="none" stroke-linecap="round"/>',
    enhjorning: '<path d="M50 -6l8 34H42z" fill="#ffd257"/><path d="M45 14l10 4M44 22l12 4" stroke="#e39a1c" stroke-width="2.400"/>' + speil('<path d="M20 14l16 14-16 14z" fill="#f2ecf8"/><path d="M23 20l8 8-8 8z" fill="#f2b6c0"/>') + '<path d="M50 24c24 0 32 16 30 36-2 22-16 36-30 36S22 82 20 60c-2-20 6-36 30-36z" fill="#faf6fd"/><path d="M50 22c-20 0-34 14-32 40 6-8 8-18 18-22 8-3 14-10 14-18z" fill="#c78be0"/><path d="M50 22c12 0 20 4 25 12-10 0-20-2-25-12z" fill="#7fc6e8"/>' + oyne(58, 36, 64) + speil('<circle cx="29" cy="72" r="5.500" fill="#f7c7cf"/><circle cx="44" cy="82" r="2.400" fill="#9a86a8"/>'),
    gris: speil('<path d="M14 14l28 12-22 22z" fill="#e58a9b"/>') + '<circle cx="50" cy="56" r="38" fill="#f4a9b6"/><ellipse cx="50" cy="67" rx="17" ry="12.500" fill="#e58a9b"/><ellipse cx="44" cy="67" rx="3" ry="4.500" fill="#8c3f50"/><ellipse cx="56" cy="67" rx="3" ry="4.500" fill="#8c3f50"/>' + oyne(47, 33, 67)
  }, DYRNAVN = Object.keys(DYR);
  // Bildene hentes med samme innlogging som resten, og beholdes i minnet
  var bilder = {};
  function haInne() { try { return inHA && window.top.document.querySelector('home-assistant').hass || null; } catch (e) { return null; } }
  function bildeUrl(p) {
    if (p.nyttBilde) { return p.nyttBilde; }
    var n = p.id + '?v=' + p.photo, ha = haInne();
    if (!ha || !ha.fetchWithAuth) { return API + 'bilde/' + n; }
    if (!bilder[n]) {
      bilder[n] = 'data:image/gif;base64,R0lGODlhAQABAAAAACH5BAEKAAEALAAAAAABAAEAAAICTAEAOw==';
      ha.fetchWithAuth(API + 'bilde/' + n).then(function (r) { if (!r.ok) { throw new Error(); } return r.blob(); }).then(function (b) { bilder[n] = URL.createObjectURL(b); if (!skriver() && !ark) { tegn(); } }, function () { delete bilder[n]; });
    }
    return bilder[n];
  }
  // Et bilde er alt skåret rundt, så det brukes på samme måte som et dyrehode
  function dyr(p) { return p.nyttBilde || p.photo ? '<image x="0" y="0" width="100" height="100" xlink:href="' + bildeUrl(p) + '"/>' : DYR[p.avatar] || DYR[DYRNAVN[st.people.indexOf(p) % DYRNAVN.length]]; }
  function hode(p, kl_) { var s = h('span', { 'class': 'hodet ' + (kl_ || ''), style: 'background:' + p.color, 'aria-hidden': 'true' }); s.innerHTML = '<svg viewBox="' + (p.nyttBilde || p.photo ? '0 0 100 100' : '-10 -10 120 120') + '">' + dyr(p) + '</svg>'; return s; }
  // Hva det er til middag, som en liten tegning
  var MAT = [
    [/fisk|laks|torsk|sei\b|reke|sushi|makrell|fish|salmon|\bcod\b|tuna|shrimp|prawn/i, '<path d="M22 52c14-24 44-24 58-2l16-14v32L80 54c-14 22-44 22-58-2z" fill="#6fa8c9"/><path d="M40 37c6 10 6 20 0 30" stroke="#3f7899" stroke-width="3" fill="none"/><circle cx="33" cy="48" r="3.500" fill="#1d3544"/>'],
    [/taco|burrito|lefse|wrap/i, '<path d="M16 66a36 36 0 0 1 72 0z" fill="#c8482f"/><path d="M20 60c4-8 8-3 12-9s9-3 13-7 8 2 12 0 6 5 10 5 6 6 10 11" stroke="#5fa84a" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M12 72a38 38 0 0 1 76 0z" fill="#f3bd4b"/>'],
    [/pizza/i, '<path d="M50 88L16 28c20-14 48-14 68 0z" fill="#f6cf62"/><path d="M14 30c22-16 50-16 72 0" stroke="#c98440" stroke-width="10" fill="none" stroke-linecap="round"/><circle cx="42" cy="44" r="7" fill="#c8402f"/><circle cx="62" cy="42" r="6" fill="#c8402f"/><circle cx="51" cy="63" r="6.500" fill="#c8402f"/>'],
    [/suppe|gryte|grøt|chili|lapskaus|soup|stew|curry|casserole|porridge/i, '<path d="M14 48h72c0 24-14 38-36 38S14 72 14 48z" fill="#3f7899"/><ellipse cx="50" cy="48" rx="36" ry="11" fill="#e8663f"/><circle cx="42" cy="47" r="3.500" fill="#ffd9a0"/><circle cx="58" cy="50" r="3.500" fill="#7cb85c"/><path d="M38 30c-5-6 5-8 0-14M56 30c-5-6 5-8 0-14" stroke="#b9c6cc" stroke-width="4" fill="none" stroke-linecap="round"/>'],
    [/pannekake|lapper|vaffel|pancake|waffle/i, '<ellipse cx="50" cy="76" rx="38" ry="10" fill="#c98440"/><ellipse cx="50" cy="67" rx="38" ry="10" fill="#eeb765"/><ellipse cx="50" cy="59" rx="38" ry="10" fill="#c98440"/><ellipse cx="50" cy="50" rx="38" ry="10" fill="#f2c57c"/><path d="M42 40h18v10c0 6-18 6-18 0z" fill="#ffe588"/>'],
    [/pasta|lasagn|spagetti|spaghetti|makaroni|nudler|macaroni|noodle|bolognese/i, '<path d="M14 54h72c-2 20-14 32-36 32S16 74 14 54z" fill="#c8482f"/><path d="M20 54c4-22 18-10 20-20s16-10 20 0 18 0 20 20" fill="#f6cf62"/><path d="M28 52c4-12 14-6 18-14m8 14c-2-12 10-8 12-14" stroke="#d9a53a" stroke-width="3.500" fill="none"/><circle cx="50" cy="34" r="8" fill="#a5432c"/>'],
    [/kjøtt|karbonade|biff|kylling|pølse|burger|ribbe|kotelett|pinne|chicken|meat|beef|steak|sausage|pork|ribs|roast|turkey/i, '<ellipse cx="50" cy="62" rx="42" ry="22" fill="#fff"/><ellipse cx="50" cy="60" rx="34" ry="16" fill="#e6ecec"/><circle cx="38" cy="53" r="12" fill="#8d5136"/><circle cx="58" cy="55" r="12" fill="#a05f41"/><circle cx="74" cy="60" r="4" fill="#6bb04f"/><circle cx="68" cy="67" r="4" fill="#6bb04f"/><circle cx="26" cy="64" r="5" fill="#f3bd4b"/>']
  ];
  // En liten tegning til hvert oppdrag, ut fra navnet
  var GJOR = [
    [/seng|soverom|\bbed/i, '<path d="M10 26v56M10 62h80v20" stroke="#8a5a3a" stroke-width="8" fill="none" stroke-linecap="round"/><rect x="14" y="48" width="74" height="18" rx="7" fill="#5b8fd0"/><rect x="18" y="36" width="26" height="15" rx="7" fill="#fff" stroke="#c9d6e4" stroke-width="2"/>'],
    [/matpakke|matboks|lunch/i, '<rect x="14" y="34" width="72" height="44" rx="10" fill="#3f9a8c"/><rect x="14" y="34" width="72" height="16" rx="8" fill="#6cc0b2"/><rect x="38" y="44" width="24" height="11" rx="4" fill="#ffd257"/><path d="M36 34c0-14 28-14 28 0" stroke="#2f7a6f" stroke-width="6" fill="none"/>'],
    [/oppvask|kopper|dish/i, '<rect x="16" y="14" width="68" height="74" rx="8" fill="#c7d5d9"/><rect x="16" y="14" width="68" height="16" rx="8" fill="#8fa5ab"/><circle cx="28" cy="22" r="3" fill="#fff"/><rect x="26" y="38" width="48" height="42" rx="6" fill="#5b8fd0"/><circle cx="42" cy="58" r="9" fill="#fff"/><circle cx="58" cy="62" r="9" fill="#dbe8f7"/>'],
    [/dekke|bord|table/i, '<circle cx="50" cy="54" r="29" fill="#fff" stroke="#b9c9cd" stroke-width="4"/><circle cx="50" cy="54" r="17" fill="#e2eaeb"/><path d="M12 28v20M8 28v13a4 4 0 0 0 8 0V28M12 48v34M88 82V28c-8 6-8 22 0 28" stroke="#7b8d92" stroke-width="4.500" fill="none" stroke-linecap="round"/>'],
    [/middag|lage mat|koke|bake|dinner|cook/i, '<path d="M18 46h64v26a12 12 0 0 1-12 12H30a12 12 0 0 1-12-12z" fill="#c8482f"/><path d="M12 50h10M78 50h10" stroke="#8c2f20" stroke-width="8" stroke-linecap="round"/><path d="M20 42a30 16 0 0 1 60 0z" fill="#e2725b"/><circle cx="50" cy="23" r="5" fill="#8c2f20"/>'],
    [/s.pp?e?l|papp|resirk|avfall|rubbish|trash|garbage|recycl|\bbins?\b/i, '<path d="M24 32h52l-6 54H30z" fill="#4d9a58"/><rect x="18" y="22" width="64" height="11" rx="5" fill="#35733f"/><rect x="40" y="14" width="20" height="9" rx="4" fill="#35733f"/><path d="M40 44l2 30M60 44l-2 30M50 44v30" stroke="#cfe8d0" stroke-width="4" stroke-linecap="round"/>'],
    [/katt|hund|kanin|dyr|marsvin|fisk|hamster|\bcat|\bdog|rabbit|\bpet|fish/i, '<path d="M14 62h72l-8 24H22z" fill="#d6523a"/><ellipse cx="50" cy="62" rx="36" ry="9" fill="#8a5a3a"/><g fill="#d6523a"><circle cx="36" cy="28" r="6.500"/><circle cx="50" cy="21" r="6.500"/><circle cx="64" cy="28" r="6.500"/><ellipse cx="50" cy="41" rx="12" ry="9"/></g>'],
    [/handle|butikk|shopping|grocer/i, '<path d="M22 38h56l6 48H16z" fill="#f3b03c"/><path d="M36 44V28a14 14 0 0 1 28 0v16" stroke="#a8690c" stroke-width="5.500" fill="none"/>'],
    [/klær|kles|vask|laundry|clothes|wash/i, '<path d="M32 18l-22 14 9 17 9-5v40h44V44l9 5 9-17-22-14c-4 9-32 9-36 0z" fill="#7a6bd0"/>'],
    [/lekse|lese|\bbok|homework|read|book/i, '<path d="M50 28c-10-8-24-8-38-5v54c14-3 28-3 38 5 10-8 24-8 38-5V23c-14-3-28-3-38 5z" fill="#4a86c8"/><path d="M50 34c-9-6-20-6-31-4v40c11-2 22-1 31 5 9-6 20-7 31-5V30c-11-2-22-2-31 4z" fill="#fff"/><path d="M50 34v41" stroke="#c9d6e4" stroke-width="3"/>'],
    [/plante|blomst|hage|gress|plant|flower|garden|lawn/i, '<path d="M32 60h36l-5 28H37z" fill="#c96f3c"/><path d="M50 60V36" stroke="#3f8148" stroke-width="5"/><path d="M50 42C30 44 22 30 22 18c18 0 28 8 28 24zM50 34c0-16 12-22 28-22 0 16-10 24-28 22z" fill="#5fae5a"/>'],
    [/støv|gulv|rydde|sope|vacuum|hoover|floor|tidy|clean|sweep|dust/i, '<path d="M70 10L44 56" stroke="#a8764a" stroke-width="7" stroke-linecap="round"/><path d="M34 50l24 14-14 26c-14 0-26-6-32-16z" fill="#f3b03c"/><path d="M30 62l-9 14M40 67l-8 16" stroke="#b87a12" stroke-width="3.500"/>']
  ];
  function gjorBilde(n) { var m = GJOR.filter(function (x) { return x[0].test(n || ''); })[0]; return hSvg(m ? m[1] : '<path d="M50 12l11 24 26 3-19 18 5 26-23-13-23 13 5-26-19-18 26-3z" fill="#f7b733"/>'); }
  function mat(n) { var m = MAT.filter(function (x) { return x[0].test(n || ''); })[0]; return hSvg(n ? (m ? m[1] : '<path d="M14 70a36 36 0 0 1 72 0z" fill="#8aa7ab"/><circle cx="50" cy="31" r="5" fill="#8aa7ab"/><rect x="8" y="72" width="84" height="8" rx="4" fill="#5f7f84"/><path d="M28 60a24 24 0 0 1 14-14" stroke="#d3e0e0" stroke-width="4" fill="none" stroke-linecap="round"/>') : '<circle cx="50" cy="52" r="34" fill="none" stroke="currentColor" stroke-width="4" stroke-dasharray="7 8" opacity=".45"/><path d="M50 38v28M36 52h28" stroke="currentColor" stroke-width="5" stroke-linecap="round" opacity=".7"/>'); }
  function hSvg(inn) { var s = h('span', { 'class': 'mat' }); s.innerHTML = '<svg viewBox="0 0 100 100" aria-hidden="true">' + inn + '</svg>'; return s; }
  var VAER = { sunny: 'sol', 'clear-night': 'maane', partlycloudy: 'delt', cloudy: 'sky', rainy: 'regn', pouring: 'regn', 'snowy-rainy': 'sno', snowy: 'sno', hail: 'sno', lightning: 'torden', 'lightning-rainy': 'torden', fog: 'taake' };
  function ikon(c, kl_) { var s = h('span'); s.innerHTML = '<svg class="' + (kl_ || '') + '" viewBox="0 0 24 24" fill="none" aria-hidden="true">' + (IK[VAER[c]] || IK.sky) + '</svg>'; return s.firstChild; }

  // ---------- I dag ----------
  function andel(t) { return Math.max(0, Math.min(1, (t - FRA) / (TIL - FRA))); }
  function klokketall(s, dag) { var d = new Date(s), i = iso(d); return i < dag ? 0 : i > dag ? 24 : d.getHours() + d.getMinutes() / 60; }

  function dagen(dag, erIdag) {
    var n = naa(), t = n.getHours() + n.getMinutes() / 60, din = st.dinner_time ? +st.dinner_time.split(':')[0] + st.dinner_time.split(':')[1] / 60 : 17, i, bredde = window.innerWidth - 204, box = h('div', { 'class': 'dagen' });
    var spor = h('div', { 'class': 'spor' });
    spor.appendChild(h('div', { 'class': 'bord', style: 'left:' + 100 * andel(din) + '%;width:' + 100 / (TIL - FRA) + '%' }));
    for (i = FRA; i <= TIL; i += 1) { spor.appendChild(h('div', { 'class': 'time', style: 'left:' + 100 * andel(i) + '%' })); }
    box.appendChild(spor);
    var vaer = h('div', { 'class': 'bane', style: 'background:none' });
    st.weather.hours.filter(function (w) { return iso(new Date(w.time)) === dag; }).forEach(function (w) {
      var k = new Date(w.time).getHours();
      if (k <= FRA || k >= TIL || (k - FRA) % 2 === 0) { return; }
      vaer.appendChild(h('div', { 'class': 'v', style: 'left:' + 100 * andel(k) + '%' }, [ikon(w.condition), Math.round(w.temperature) + '°']));
    });
    var tall = h('div', { 'class': 'bane' });
    for (i = FRA + 1; i < TIL; i += 2) { tall.appendChild(h('span', { 'class': 'kl', style: 'left:' + 100 * andel(i) + '%', raa: S.time(i) })); }
    if (st.weather.hours.length) { box.appendChild(h('div', { 'class': 'linje vaer utenstrek' }, [h('div', { 'class': 'hode' }, [h('div', null, [h('b', { text: 'Været' })])]), vaer])); }
    st.people.forEach(function (p) {
      var bane = h('div', { 'class': 'bane' }), mine = avtaler(dag).filter(function (e) { return e.people.indexOf(p.id) >= 0; });
      var hele = mine.filter(function (e) { return e.all_day; }).map(function (e) { return e.title; });
      var tid = mine.filter(function (e) { return !e.all_day; }).sort(function (a, b) { return a.start < b.start ? -1 : 1; });
      tid.forEach(function (e, nr) {
        var a = klokketall(e.start, dag), b = klokketall(e.end, dag), neste = tid[nr + 1] ? klokketall(tid[nr + 1].start, dag) : TIL;
        if (b <= FRA || a >= TIL) { return; }
        var x = andel(a), w = Math.max(.012, andel(b) - x), plass = Math.max(w, andel(Math.max(neste, a + .5)) - x);
        bane.appendChild(h('div', { 'class': 'avt' + (erIdag && b < t ? ' over' : ''), role: 'button', tabindex: 0, onclick: function (z) { z.stopPropagation(); visAvtale(e); }, style: 'left:' + 100 * x + '%;width:' + 100 * plass + '%' }, [
          h('i', { style: 'background:' + p.color + ';width:' + Math.round(w * bredde - 2) + 'px' }),
          h('span', null, [e.title, h('br'), h('small', { text: kl(e.start) + '–' + kl(e.end) })])]));
      });
      var under = hele.length ? hele.join(', ') : p.home === null || p.home === undefined || !erIdag ? '' : p.home ? 'Hjemme' : p.where || 'Ute';
      box.appendChild(h('div', { 'class': 'linje' }, [h('div', { 'class': 'hode' }, [
        h('div', { 'class': 'merke' + (erIdag && p.home === false ? ' ute' : ''), style: 'background:' + p.color + ';border-color:' + p.color }),
        h('div', null, [h('b', { text: p.name }), h('small', { text: under })])]), bane]));
    });
    box.appendChild(h('div', { 'class': 'linje tall' }, [h('div', { 'class': 'hode' }), tall]));
    if (erIdag && t > FRA && t < TIL) { spor.appendChild(h('div', { 'class': 'naa', style: 'left:' + 100 * andel(t) + '%' }, [h('b', { text: 'nå' })])); }
    return box;
  }

  function dagenSmal(dag, erIdag) {
    return h('div', { 'class': 'dagen' }, st.people.map(function (p) {
      var mine = avtaler(dag).filter(function (e) { return e.people.indexOf(p.id) >= 0; });
      return h('div', { 'class': 'pers' }, [h('div', { 'class': 'merke' + (erIdag && p.home === false ? ' ute' : ''), style: 'background:' + p.color + ';border-color:' + p.color }),
        h('div', null, [h('b', { text: p.name })].concat(mine.length ? mine.map(function (e) { return h('p', { role: 'button', tabindex: 0, onclick: function () { visAvtale(e); } }, [h('span', { text: e.all_day ? 'Hele dagen' : kl(e.start) + '–' + kl(e.end) }), e.title]); }) : [h('p', { 'class': 'svak', text: 'Ingen avtaler' })]))]);
    }));
  }

  // ---------- buss, bane og tog ----------
  var KJORETOY = {
    buss: '<path d="M4 5a2 2 0 0 1 2-2h12a2 2 0 0 1 2 2v12a2 2 0 0 1-1 1.700V20a1 1 0 0 1-1 1h-1a1 1 0 0 1-1-1v-1H8v1a1 1 0 0 1-1 1H6a1 1 0 0 1-1-1v-1.300A2 2 0 0 1 4 17zm2 1v6h12V6zm1.500 8.200a1.300 1.300 0 1 0 0 2.600 1.300 1.300 0 0 0 0-2.600zm9 0a1.300 1.300 0 1 0 0 2.600 1.300 1.300 0 0 0 0-2.600z"/>',
    trikk: '<path d="M9 1h6v2h-2l-.5 2H16a3 3 0 0 1 3 3v8a3 3 0 0 1-2 2.800L19 22h-2.300l-1.500-2H8.800l-1.500 2H5l2-3.200A3 3 0 0 1 5 16V8a3 3 0 0 1 3-3h2.500l.5-2H9zM7 9v4h10V9zm5 5.700a1.300 1.300 0 1 0 0 2.600 1.300 1.300 0 0 0 0-2.600z"/>',
    tog: '<path d="M8 2h8a4 4 0 0 1 4 4v9a4 4 0 0 1-3 3.900L19 22h-2.500l-1.700-2.500H9.200L7.500 22H5l2-3.100A4 4 0 0 1 4 15V6a4 4 0 0 1 4-4zM6 7v5h5V7zm7 0v5h5V7zm-5 7a1.400 1.400 0 1 0 0 2.800A1.400 1.400 0 0 0 8 14zm8 0a1.400 1.400 0 1 0 0 2.800 1.400 1.400 0 0 0 0-2.800z"/>',
    bat: '<path d="M11 2h2v3h4a1 1 0 0 1 1 1v4.300l3 1L18.500 18H17c-1 0-1.700.8-2.500.8S13 18 12 18s-1.700.8-2.500.8S8 18 7 18H5.500L3 11.300l3-1V6a1 1 0 0 1 1-1h4zM8 7v2.700l4-1.300 4 1.300V7zM3 20c1.500 0 2 1 4 1s2.500-1 5-1 3 1 5 1 2.500-1 4-1v1.800c-1.500 0-2 .9-4 .9s-2.500-.9-5-.9-3 .9-5 .9-2.500-.9-4-.9z"/>',
    fly: '<path d="M21 15.500v-2L13.500 9V3.500a1.500 1.500 0 0 0-3 0V9L3 13.500v2l7.500-2.300v5.300L8.500 20v1.500L12 20.500l3.500 1V20l-2-1.500v-5.300z"/>'
  };
  KJORETOY.bane = KJORETOY.tog;
  function kjoretoy(m) { var s = h('span', { 'class': 'kjt', 'aria-hidden': 'true' }); s.innerHTML = '<svg viewBox="0 0 24 24" fill="currentColor">' + (KJORETOY[m] || KJORETOY.buss) + '</svg>'; return s; }
  function minTil(t) { return Math.floor((Date.parse(t) - naa().getTime()) / 60000); }
  function omTekst(t) { var m = minTil(t); return m < 1 ? 'nå' : m < 60 ? m + ' min' : kl(t); }
  // De neste avgangene familien rekker, fra alle holdeplassene. Skjermen teller ned selv mellom hver henting
  function avganger(s) { return s.departures.filter(function (d) { return Date.parse(d.at) - naa().getTime() > s.walk * 60000 - 30000; }); }
  function kort(t) { return t.replace(/\s+via\s.*$/i, ''); }
  function avgang(d, s, medGaa) {
    var g = minTil(d.at) - s.walk;
    return h('span', { 'class': 'avg' + (d.off ? ' innstilt' : '') }, [h('span', { 'class': 'linje1' }, [kjoretoy(d.mode), h('b', { text: d.line })]), h('span', { 'class': 'mot', text: kort(d.to) }),
      h('span', { 'class': 'om' }, [h('b', { text: d.off ? 'innstilt' : omTekst(d.at) }), medGaa && s.walk && !d.off && g < 60 ? h('small', { text: g < 1 ? 'gå nå' : 'gå om ' + g + ' min' }) : null])]);
  }
  function bussrad(antall, klasse) {
    if (!st.stops || !st.stops.length || T.valgtDag().imorgen) { return null; }
    var l = [], venter = st.stops.some(function (s) { return !s.ready; });
    st.stops.forEach(function (s) { avganger(s).forEach(function (d) { l.push([d, s]); }); });
    l.sort(function (a, b) { return Date.parse(a[0].at) - Date.parse(b[0].at); });
    return h('button', { 'class': 'bussrad ' + (klasse || ''), 'aria-label': 'Avganger', onclick: function () { T.visArk(avgangArk); } }, l.length ? l.slice(0, antall).map(function (x) { return avgang(x[0], x[1], true); }) : [h('span', { 'class': 'avg' }, [h('span', { 'class': 'mot', text: venter ? 'Henter avganger …' : 'Ingen avganger det neste døgnet' })])]);
  }
  // Én linje per rute: neste avgang, og den etter i liten skrift. Færre valgte ruter gir et mindre kort
  function busskort(hoyde, maks) {
    if (!st.stops || !st.stops.length || T.valgtDag().imorgen) { return null; }
    var ruter = [], venter = st.stops.some(function (s) { return !s.ready; }), alle = [];
    st.stops.forEach(function (s) { avganger(s).forEach(function (d) { alle.push([d, s]); }); });
    alle.sort(function (a, b) { return Date.parse(a[0].at) - Date.parse(b[0].at); });
    alle.forEach(function (x) {
      var n = x[1].id + '|' + x[0].line + '|' + kort(x[0].to), r = ruter.filter(function (y) { return y.n === n; })[0];
      if (!r) { ruter.push({ n: n, d: x[0], s: x[1], etter: null }); return; }
      if (r.d.off && !x[0].off) { r.borte = r.d; r.d = x[0]; } else if (!r.etter && !x[0].off) { r.etter = x[0]; }
    });
    var plass = maks || Math.max(1, Math.min(5, Math.floor((hoyde - 176) / 54))), tett = !maks && ruter.length > plass && hoyde < 400;
    ruter = ruter.slice(0, tett ? (hoyde < 285 ? 2 : 3) : plass);
    var ut = h('button', { 'class': 'lapp busskort' + (tett ? ' tett' : ''), 'aria-label': 'Avganger', onclick: function () { T.visArk(avgangArk); } }, (tett ? [] : [h('h2', { text: 'Neste avganger' })]).concat(ruter.length ? ruter.map(function (r) {
      var g = minTil(r.d.at) - r.s.walk, e = r.etter && minTil(r.etter.at);
      return h('span', { 'class': 'avg' + (r.d.off ? ' innstilt' : '') }, [h('span', { 'class': 'linje1' }, [kjoretoy(r.d.mode), h('b', { text: r.d.line })]),
        h('span', { 'class': 'mot' }, [h('span', { text: kort(r.d.to) }), r.borte ? h('small', { 'class': 'borte', text: kl(r.borte.at) + ' er innstilt' }) : r.etter ? h('small', { text: e < 60 ? 'så om ' + e + ' min' : 'så kl. ' + kl(r.etter.at) }) : null]),
        h('span', { 'class': 'om' }, [h('b', { text: r.d.off ? 'innstilt' : omTekst(r.d.at) }), r.s.walk && !r.d.off && g < 60 ? h('small', { text: g < 1 ? 'gå nå' : 'gå om ' + g + ' min' }) : null])]);
    }) : [h('span', { 'class': 'avg' }, [h('span', { 'class': 'mot', text: venter ? 'Henter avganger …' : 'Ingen avganger det neste døgnet' })])]));
    ut.hoyde = tett ? ruter.length * 47 + 14 : Math.max(1, ruter.length) * 54 + 56; return ut;
  }
  function avgangArk() {
    var kilder = [];
    return bakgrunn(st.stops.map(function (s) {
      var l = avganger(s); if (kilder.indexOf(s.credit) < 0) { kilder.push(s.credit); }
      return h('section', { 'class': 'stopp' }, [h('h2', { 'class': 'stor', text: s.name }), s.walk ? h('p', { 'class': 'svak', text: s.walk + ' min å gå. Bare avganger dere rekker, vises.' }) : null].concat(l.length ? l.map(function (d) {
        var sen = Math.round((Date.parse(d.at) - Date.parse(d.plan)) / 60000), r = avgang(d, s);
        r.appendChild(h('small', { 'class': 'plan', text: kl(d.at) + (d.off ? '' : sen > 1 ? ', ' + sen + ' min forsinket' : d.live ? ', i rute' : ', etter rutetabellen') + (d.track ? (d.mode === 'tog' ? ', spor ' : ', plattform ') + d.track : '') })); return r;
      }) : [h('p', { text: s.ready ? 'Ingen avganger det neste døgnet.' : 'Henter avganger …' })]));
    }).concat([h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lukk, text: 'Lukk' })]), h('p', { 'class': 'svak kilde', text: kilder.join('. ') })]));
  }

  // ---------- avfall ----------
  var MERKE = {
    papir: '<path d="M41 47h12l7 7v19H41z" fill="#fff"/><path d="M45 58h11M45 64h11" stroke="FARGE" stroke-width="2.500"/>', mat: '<path d="M50 53c-9-5-14 1-13 9 1 7 6 12 9 12 2 0 3-1 4-1s2 1 4 1c3 0 8-5 9-12 1-8-4-14-13-9z" fill="#fff"/><path d="M50 52c0-4 2-7 6-8" stroke="#fff" stroke-width="3" fill="none" stroke-linecap="round"/>',
    plast: '<path d="M46 44h8v5c4 2 6 5 6 9v13a4 4 0 0 1-4 4H44a4 4 0 0 1-4-4V58c0-4 2-7 6-9z" fill="#fff"/>', glass: '<path d="M47 43h6v9c4 2 6 5 6 9v12a3 3 0 0 1-3 3H44a3 3 0 0 1-3-3V61c0-4 2-7 6-9z" fill="none" stroke="#fff" stroke-width="3.500"/>',
    hage: '<path d="M50 76V58M50 62c-10 0-13-6-13-14 9 0 13 5 13 14zM50 58c0-9 4-13 13-13 0 8-4 13-13 13z" stroke="#fff" stroke-width="3" fill="#fff"/>', tre: '<path d="M50 42l12 16h-6l8 11H36l8-11h-6zM47 69h6v7h-6z" fill="#fff"/>',
    farlig: '<path d="M50 43l16 30H34z" fill="#fff"/><path d="M50 53v9M50 66v3" stroke="FARGE" stroke-width="4"/>', tekstil: '<path d="M43 46l-9 6 4 8 4-2v17h16V58l4 2 4-8-9-6c-2 5-12 5-14 0z" fill="#fff"/>', rest: '<path d="M43 52c-6 6-8 12-6 18 2 6 24 6 26 0 2-6 0-12-6-18l3-6H40z" fill="#fff"/>'
  };
  function dunkSvg(a) { return '<path d="M24 34h52l-6 54H30z" fill="' + a.color + '"/><path d="M24 34h52l-1 8H25z" fill="#000" opacity=".16"/><rect x="18" y="22" width="64" height="13" rx="6" fill="' + a.color + '"/><rect x="18" y="22" width="64" height="13" rx="6" fill="#fff" opacity=".22"/><rect x="40" y="15" width="20" height="8" rx="4" fill="' + a.color + '"/>' + (MERKE[a.kind] || '').replace(/FARGE/g, a.color) + '<circle cx="34" cy="90" r="6" fill="#2b2f3a"/><circle cx="66" cy="90" r="6" fill="#2b2f3a"/>'; }
  function dunk(a) { var s = h('span', { 'class': 'dunk', 'aria-hidden': 'true' }); s.innerHTML = '<svg viewBox="14 12 72 86">' + dunkSvg(a) + '</svg>'; return s; }
  function liten(s) { return s.charAt(0).toLowerCase() + s.slice(1); }
  function ogListe(l) { return l.length < 2 ? l.join('') : l.slice(0, -1).join(', ') + ' og ' + l[l.length - 1]; }
  function dunkNavn(l) { return stor(ogListe(l.map(function (a) { return liten(a.name); }))); }
  /* Det som hentes i dag og i morgen, samlet for hver dag */
  function hentes() { var i = iso(naa()); return [i, iso(pluss(naa(), 1))].map(function (d) { var l = (st.pickup || []).filter(function (a) { return a.date === d; }); return l.length ? { idag: d === i, dunker: l, fet: dunkNavn(l), tekst: d === i ? 'hentes i dag' : 'hentes i morgen' } : null; }).filter(Boolean); }
  function avfallRad(dag, klasse) { var l = st.waste.filter(function (a) { return a.date === dag; }); return l.length ? h('div', { 'class': klasse + ' medDunk', title: dunkNavn(l) + ' hentes' }, l.map(dunk).concat([h('span', { text: dunkNavn(l) })])) : null; }
  function beskjed(b, klasse) { return h(b.m ? 'button' : 'p', { onclick: b.m ? function () { visBeskjed(b.m); } : function () {},  'class': (klasse || '') + (b.dunker ? ' medDunk' : '') + (b.m ? ' trykkbar' : '') }, (b.dunker || []).map(dunk).concat([h('span', null, [h('b', { text: b.fet }), ' ' + b.tekst])])); }

  function idagSide() {
    var n = naa(), sent = n.getHours() >= 20, imorgen = dagvalg === null ? sent : dagvalg, d = pluss(n, imorgen ? 1 : 0), dag = iso(d);
    var w = st.weather.now, mid = middagEtter(dag), husk = st.pack[dag] || [], ned = st.countdowns[0];
    var avfall = hentes();
    // Etter middag er det sekken til i morgen som teller
    var huskI = !imorgen && n.getHours() >= 15 ? iso(pluss(n, 1)) : dag;
    husk = st.pack[huskI] || [];
    return h('div', { 'class': 'side' + (st.stops.length ? ' medbuss' : '') }, [
      h('div', { 'class': 'topp' }, [
        h('div', { 'class': 'bunnjust' }, [h('div', { 'class': 'klokke', id: 'klokke', raa: S.klokka(n) }),
          h('div', { 'class': 'dato' }, [stor(DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + MND[n.getMonth()], h('small', { text: w ? Math.round(w.temperature) + '° ute' + (ned ? '. ' + ned.name + ' om ' + ned.days + (ned.days === 1 ? ' dag' : ' dager') : '') : '' })])]),
        h('div', { 'class': 'bytt' }, [['I dag', false], ['I morgen', true]].map(function (v) { return h('button', { 'class': v[1] === imorgen ? 'paa' : '', onclick: function () { dagvalg = v[1]; tegn(); }, text: v[0] }); }))
      ]),
      mobil() ? dagenSmal(dag, !imorgen) : dagen(dag, !imorgen),
      bussrad(mobil() ? 2 : 3),
      h('div', { 'class': 'under' }, [
        h('div', null, [h('div', { 'class': 'ov', text: 'Middag ' + (imorgen ? 'i morgen' : 'i dag') + ' kl. ' + (st.dinner_time || '17:00') }),
          mid ? h('div', { 'class': 'stor', text: mid.name }) : h('button', { 'class': 'lenke', onclick: function () { velgMiddag(dag); }, text: 'Velg middag' }), mid && mid.cook ? h('div', { 'class': 'svak', text: mid.cook + ' lager' }) : null]),
        h('div', null, [huskeTopp({ imorgen: imorgen, dag: dag })].concat(huskeRader({ imorgen: imorgen, dag: dag }))),
        h('div', null, [h('div', { 'class': 'ov', text: 'Beskjeder' }), ].concat(avfall.map(function (a) { return beskjed(a, 'husk'); })).concat(st.messages.map(function (m) { return beskjed({ fet: m.who ? m.who + ':' : '', tekst: m.text, m: m }, 'husk'); })).concat(avfall.length || st.messages.length ? [] : [h('div', { 'class': 'svak', text: 'Ingen beskjeder' })]))
      ])
    ]);
  }

  // ---------- Kalender ----------
  function kalenderSide() {
    var start = pluss(mandag(naa()), uke * 7), i, dager = [], idag = iso(naa());
    function bla(n) { return function () { uke = n === 0 ? 0 : uke + n; tegn(); hent(); }; }
    for (i = 0; i < 7; i += 1) {
      var d = pluss(start, i), dag = iso(d);
      if (mobil() && dag < idag && !uke) { continue; }  // på telefon begynner uka med i dag
      var liste = avtaler(dag).filter(function (e) { return !e.people.length || e.people.some(function (p) { return !skjul[p]; }); })
        .sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; });
      dager.push(h('div', { 'class': 'dag' + (dag === idag ? ' idag' : dag < idag ? ' forbi' : '') }, [
        h('div', null, [h('div', { 'class': 'dagnavn', text: mobil() ? DAGER[d.getDay()].slice(0, 3) : DAGER[d.getDay()] }), h('div', { 'class': 'dagtall', text: String(d.getDate()) })]),
        h('div', null, [avfallRad(dag, 'avfall')].concat(liste.map(function (e) {
          var f = farge(e.people[0]);
          return e.all_day ? h('button', { 'class': 'helt', style: 'background:' + f, onclick: function (x) { x.stopPropagation(); visAvtale(e); }, text: e.title }) :
            h('button', { 'class': 'post', style: 'background-image:' + striper(e.people), onclick: function (x) { x.stopPropagation(); visAvtale(e); } }, [e.title, h('small', { text: kl(e.start) + (e.people.length ? ' ' + navn(e.people) : '') })]);
        })).concat([h('button', { 'class': 'pluss', 'aria-label': 'Ny avtale ' + DAGER[d.getDay()], onclick: (function (x) { return function () { nyAvtale(x); }; })(dag), text: '+' })]))]));
    }
    var slutt = pluss(start, 6);
    return h('div', { 'class': 'side' }, [
      h('div', { 'class': 'topp' }, [h('div', null, [h('h1', { 'class': 'tittel', text: 'Uke ' + ukenr(start) }), h('div', { 'class': 'svak', text: start.getDate() + '. ' + (start.getMonth() !== slutt.getMonth() ? MND[start.getMonth()] + ' ' : '') + 'til ' + slutt.getDate() + '. ' + MND[slutt.getMonth()] })]),
        h('div', { 'class': 'hvem' }, st.people.map(function (p) { return h('button', { 'class': skjul[p.id] ? 'av' : '', 'aria-pressed': skjul[p.id] ? 'false' : 'true', onclick: function () { skjul[p.id] = !skjul[p.id]; tegn(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); })),
        h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', 'aria-label': 'Forrige uke', onclick: bla(-1), text: '‹' }), h('button', { 'class': 'knapp', disabled: !uke, onclick: bla(0), text: 'Denne uka' }), h('button', { 'class': 'knapp', 'aria-label': 'Neste uke', onclick: bla(1), text: '›' }), h('button', { 'class': 'knapp sterk', onclick: function () { nyAvtale(uke ? iso(start) : null); }, text: 'Ny avtale' })])]),
      h('div', { 'class': 'uke' }, dager)
    ]);
  }

  // ---------- Middag ----------
  function velgMiddag(dag) { var m = st.dinners[dag] || {}; ark = { type: 'middag', dag: dag, navn: m.name || '', kokk: m.cook || '', varer: null }; tegn(); }
  function varerTilLista() {
    gjor('shop/dinners', { from: iso(naa()), days: 8 }, function (j) { return j.added ? j.added + (j.added === 1 ? ' vare' : ' varer') + ' lagt på handlelista.' : 'Alt til middagene står alt på handlelista.'; });
  }
  function middagSide() {
    var start = pluss(naa(), 0), i, rader = [];
    for (i = 0; i < 8; i += 1) {
      (function (d) {
        var dag = iso(d), m = st.dinners[dag];
        rader.push(h('button', { 'class': 'rett' + (i === 0 ? ' idag' : ''), onclick: function () { velgMiddag(dag); } }, [
          h('span', { 'class': 'd', text: i === 0 ? 'I dag' : i === 1 ? 'I morgen' : stor(DAGER[d.getDay()]) }), D.ikoner ? mat(m && m.name) : null, h('span', { 'class': 'n' + (m ? '' : ' tom'), text: m ? m.name : 'Velg middag' }), h('span', { 'class': 'c', text: m && m.cook ? m.cook + ' lager' : '' })]));
      })(pluss(start, i));
    }
    return h('div', { 'class': 'side' }, [
      h('div', { 'class': 'topp' }, [h('h1', { 'class': 'tittel', text: 'Middag' }), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', onclick: visRetter, text: 'Rettene våre' }), h('button', { 'class': 'knapp sterk', onclick: varerTilLista, text: 'Legg varene på handlelista' })])]),
      h('div', { 'class': 'meny' }, rader)
    ]);
  }
  function rett(navn) { var n = navn.trim().toLowerCase(); return st.dishes.filter(function (r) { return r.name.toLowerCase() === n; })[0]; }
  function middagArk() {
    var a = ark, d = a.dag ? fraIso(a.dag) : null, felt = h('div'), feilen = h('p', { 'class': 'feiltekst', role: 'alert' });
    var inp = h('input', { type: 'text', maxlength: 80, placeholder: 'Skriv en egen rett, eller velg under', 'aria-label': 'Rett' });
    inp.value = a.navn;
    function mal() {
      var kjent = a.rett || rett(a.navn), sok = a.navn.trim().toLowerCase(), treff = st.dishes.filter(function (r) { return !sok || kjent || r.name.toLowerCase().indexOf(sok) >= 0; });
      felt.innerHTML = '';
      if (d && sok && !kjent) { felt.appendChild(h('p', { 'class': 'nyrett' }, [h('b', { text: 'Ny rett. ' }), 'Den huskes til neste gang.'])); }
      if (d && treff.length) { felt.appendChild(h('div', { 'class': 'valg' }, treff.map(function (r) { return h('button', { 'class': kjent === r ? 'paa' : '', onclick: function () { a.navn = inp.value = r.name; a.varer = null; mal(); }, text: r.name }); }))); }
      felt.appendChild(rettVarer(a, kjent));
      if (!d) { return; }
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvem lager?' }));
      felt.appendChild(h('div', { 'class': 'valg' }, st.people.map(function (p) { return h('button', { 'class': a.kokk === p.name ? 'paa' : '', onclick: function () { a.kokk = a.kokk === p.name ? '' : p.name; mal(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); })));
    }
    a.mal = mal;
    // Skrives det et nytt navn, skal ikke varene fra den forrige retten bli med
    inp.addEventListener('input', function () { a.navn = inp.value; feilen.textContent = ''; mal(); });
    function lagre() {
      if (!a.navn.trim()) { feilen.textContent = t_('Skriv hva retten heter.'); inp.focus(); return; }
      var varer = a.varer;
      if ((a.nyvare || '').trim()) { var k = a.rett || rett(a.navn); varer = (varer || (k ? k.items : [])).concat(a.nyvare.split(',').map(function (x) { return x.trim(); }).filter(Boolean)); }
      if (d) { ark = null; gjor('dinner', { date: a.dag, name: a.navn, cook: a.kokk, items: varer }, null, a); }
      else { ark = { type: 'retter' }; gjor('dish', { id: a.rett ? a.rett.id : null, name: a.navn, items: varer === null ? (a.rett ? a.rett.items : []) : varer }, null, a); }
    }
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { lagre(); } });
    mal();
    return bakgrunn([h('h2', { 'class': 'stor', text: d ? 'Middag ' + DAGER[d.getDay()] + ' ' + d.getDate() + '. ' + MND[d.getMonth()] : a.rett ? 'Endre rett' : 'Ny rett' }), h('div', { 'class': 'felt' }, [inp]), feilen, felt,
      h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: d ? lukk : visRetter, text: 'Avbryt' }),
        d && st.dinners[a.dag] ? h('button', { 'class': 'knapp', onclick: function () { ark = null; gjor('dinner', { date: a.dag, name: '' }); }, text: 'Fjern middagen' }) : null,
        a.rett ? h('button', { 'class': 'knapp', onclick: function () { ark = { type: 'retter' }; gjor('dish/delete', { id: a.rett.id }); }, text: 'Slett retten' }) : null])]);
  }
  function visRetter() { ark = { type: 'retter' }; tegn(); }
  function endreRett(r) { ark = { type: 'middag', dag: null, rett: r || null, navn: r ? r.name : '', kokk: '', varer: null }; tegn(); if (!r) { fokus(); } }
  function retterArk() {
    return bakgrunn([h('h2', { 'class': 'stor', text: 'Rettene våre' }), h('div', { 'class': 'retter' }, st.dishes.map(function (r) {
      return h('button', { onclick: function () { endreRett(r); } }, [h('b', { text: r.name }), h('span', { text: r.items.join(', ') || 'Ingen varer' })]);
    })), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { endreRett(null); }, text: 'Ny rett' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])]);
  }
  function arket() { return ark.lag ? ark.lag() : ark.type === 'avtale' ? avtaleArk() : ark.type === 'vis' ? visArk() : ark.type === 'vare' ? vareArk() : ark.type === 'avdelinger' ? avdelingArk() : ark.type === 'husk' ? huskArk() : ark.type === 'beskjed' ? beskjedArk() : ark.type === 'huskeliste' ? huskelisteArk() : ark.type === 'retter' ? retterArk() : middagArk(); }

  // ---------- Handleliste ----------
  var VARER = null, forslagEl = null;
  function hentVarer() { if (VARER) { return; } VARER = []; call('varer').then(function (j) { VARER = j; if (!skriver()) { tegn(); } }, function () { VARER = null; }); }
  function ent(n, en, flere) { return n + ' ' + (n === 1 ? en : flere); }
  // «2 l melk» er melk, 2 l. Samme regel som i Home Assistant
  var ENHET = 'kg|hg|g|l|dl|cl|ml|stk|pk|pakker?|poser?|bokser?|flasker?|glass|bunt|kartonger?|brett|packs?|bags?|cans?|tins?|bottles?|box|boxes|jars?|lbs?|oz|pcs|bunch|loaf|loaves|cartons?';
  function delt(t) {
    t = t.replace(/\s+/g, ' ').trim();
    var m = new RegExp('^(\\d+(?:[.,]\\d+)?)\\s*(?:x\\s+)?(?:(' + ENHET + ')\\.?(?=\\s))?\\s+(.+)$', 'i').exec(t), b;
    if (m) { return { navn: stor(m[3]), mengde: m[1] + (m[2] ? ' ' + m[2] : '') }; }
    b = new RegExp('^(.*[^\\d\\s(].*?)\\s+(?:x\\s*)?\\(?(\\d+(?:[.,]\\d+)?)\\s*(' + ENHET + ')?\\)?$', 'i').exec(t);
    return b ? { navn: stor(b[1]), mengde: b[2] + (b[3] ? ' ' + b[3] : '') } : { navn: stor(t), mengde: '' };
  }
  function bildeTil(navn) {
    var n = navn.toLowerCase(), treff = '', bilde = '', liste = st.shopping.concat(st.often).filter(function (v) { return v.name.toLowerCase() === n; })[0];
    if (liste) { return liste.icon; }
    (VARER || []).forEach(function (v) { var k = v.name.toLowerCase(); if (k.length > treff.length && (n === k || (k.length > 3 && (n.slice(-k.length) === k || (' ' + n).indexOf(' ' + k) >= 0)))) { treff = k; bilde = v.icon; } });
    return bilde || '🛒';
  }
  function paaLista(navn) { var n = navn.toLowerCase(); return st.shopping.filter(function (v) { return !v.done && v.name.toLowerCase() === n; })[0]; }

  function vareRad(v) {
    var rad = h('div', { 'class': 'vare2' + (v.done ? ' tatt' : '') + (v.ny ? ' ny1' : '') }), k = h('button', { 'class': 'vknapp', role: 'checkbox', 'aria-checked': String(v.done), onclick: function () {
      v.done = !v.done; rad.className = 'vare2' + (v.done ? ' tatt' : ''); k.setAttribute('aria-checked', String(v.done));
      tegnSnart(450);  // raden blir stående et øyeblikk, så man ser hva man traff og kan ta flere på rad
      gjor('shop/done', { id: v.id, done: v.done });
    } }, [h('span', { 'class': 'vbilde', 'aria-hidden': 'true', text: v.icon }), h('span', { 'class': 'vnavn' }, [h('b', { text: v.name }), v['for'].length && !v.done ? h('small', { text: 'til ' + v['for'].join(' og ') }) : null]), v.amount ? h('span', { 'class': 'vmengde', text: v.amount }) : null]);
    rad.appendChild(k);
    if (!v.done) { rad.appendChild(h('button', { 'class': 'vmer', 'aria-label': 'Endre ' + v.name, onclick: function () { ark = { type: 'vare', id: v.id, navn: v.name, mengde: v.amount, avd: v.section }; tegn(); }, text: '⋯' })); }
    return rad;
  }
  // Vis nye varer med en gang. Home Assistant regner ut mengder og avdeling, og retter det i neste øyeblikk
  function visNye(tekster, til) {
    tekster.forEach(function (t) {
      var d = delt(t), v = paaLista(d.navn), k;
      if (!d.navn || v) { return; }
      k = (VARER || []).filter(function (x) { return x.icon === bildeTil(d.navn) && x.section; })[0];
      st.shopping.push({ id: '', ny: true, name: d.navn, amount: d.mengde, done: false, section: k ? k.section : 'annet', icon: bildeTil(d.navn), 'for': til ? [til] : [] });
    });
  }
  function fjernVare(id) { st.shopping = st.shopping.filter(function (x) { return x.id !== id; }); }
  function chip(v) { return h('button', { 'class': 'vchip', onclick: function () { visNye([v.name]); st.often = st.often.filter(function (x) { return x.name !== v.name; }); tegn(); gjor('shop/add', { name: v.name }); } }, [h('span', { 'aria-hidden': 'true', text: v.icon }), v.name]); }

  function fokusVare() { var i = rot.querySelector('.skriv input'); if (i && !mobil()) { i.focus(); } }
  function handleSide() {
    hentVarer();
    var inp = h('input', { type: 'text', maxlength: 200, placeholder: 'For eksempel: 2 l melk, brød, egg', 'aria-label': 'Ny vare', enterkeyhint: 'done', autocomplete: 'off' }), forslag = h('div', { 'class': 'forslag' });
    inp.value = varetekst;
    function legg(t) { t = (t || varetekst).trim(); if (!t) { return; } varetekst = ''; inp.value = ''; visNye(t.split(',')); tegn(); fokusVare(); gjor('shop/add', { name: t }); }
    function mal() {
      forslag.innerHTML = '';
      var biter = varetekst.split(','), siste = biter[biter.length - 1], d = delt(siste), n = siste.trim() ? d.navn.toLowerCase() : '', sett = {}, l;
      if (!n) { if (st.often.length) { forslag.appendChild(h('span', { 'class': 'ofte', text: 'Kjøpes ofte' })); st.often.slice(0, mobil() ? 12 : window.innerWidth > 1300 ? 10 : 7).forEach(function (v) { forslag.appendChild(chip(v)); }); } return; }
      l = st.often.concat(VARER || []).filter(function (v) { var k = v.name.toLowerCase(); if (sett[k] || k.indexOf(n) < 0) { return false; } sett[k] = true; return true; })
        .sort(function (a, b) { return a.name.toLowerCase().indexOf(n) - b.name.toLowerCase().indexOf(n) || a.name.length - b.name.length; });
      l = l.filter(function (v) { var k = v.name.toLowerCase(); return !sett[k + 'er'] && !sett[k + 'r'] && !sett[k.replace(/e$/, 'é')]; }).slice(0, 7);
      l.forEach(function (v) { forslag.appendChild(h('button', { 'class': 'vchip', onclick: function () { biter[biter.length - 1] = (d.mengde ? d.mengde + ' ' : '') + v.name.toLowerCase(); legg(biter.join(',')); } }, [h('span', { 'aria-hidden': 'true', text: v.icon }), v.name])); });
    }
    inp.addEventListener('input', function () { varetekst = inp.value; mal(); });
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { legg(); } });
    mal(); forslagEl = mal;
    var igjen = st.shopping.filter(function (v) { return !v.done; }), kurv = st.shopping.filter(function (v) { return v.done; }), avd = st.aisles.map(function (a) { return { a: a, v: igjen.filter(function (v) { return v.section === a.id; }) }; }).filter(function (x) { return x.v.length; });
    return h('div', { 'class': 'side handle' }, [
      h('div', { 'class': 'topp' }, [h('div', null, [h('h1', { 'class': 'tittel', text: 'Handleliste' }), h('div', { 'class': 'svak', text: igjen.length ? ent(igjen.length, 'vare', 'varer') + ' igjen' + (kurv.length ? ', ' + kurv.length + ' i kurven' : '') : kurv.length ? 'Alt er i kurven' : 'Lista er tom' })]),
        h('div', { 'class': 'rad' }, [igjen.length ? h('button', { 'class': 'knapp', onclick: function () { ark = { type: 'avdelinger', rekke: st.aisles.map(function (a) { return a.id; }) }; tegn(); }, text: mobil() ? 'Rekkefølge' : 'Rekkefølge i butikken' }) : null, kurv.length ? h('button', { 'class': 'knapp sterk', onclick: function () { st.shopping = st.shopping.filter(function (x) { return !x.done; }); tegn(); gjor('shop/clear', {}); }, text: 'Ferdig handlet' }) : null])]),
      h('div', { 'class': 'skriv' }, [inp, h('button', { 'class': 'knapp sterk', onclick: function () { legg(); }, text: 'Legg til' })]), forslag,
      avd.length || kurv.length ? h('div', { 'class': 'avdelinger' }, avd.map(function (x) {
        return h('section', { 'class': 'avd' }, [h('h2', null, [h('span', { 'aria-hidden': 'true', text: x.a.icon }), x.a.name])].concat(x.v.map(vareRad)));
      }).concat(kurv.length ? [h('section', { 'class': 'avd kurv' }, [h('h2', { text: 'I kurven' })].concat(kurv.map(vareRad)))] : [])) :
        h('div', { 'class': 'tomliste' }, [h('span', { 'aria-hidden': 'true', text: '🧺' }), h('b', { text: 'Alt er handlet' }), h('p', { text: 'Skriv en vare, trykk på noe dere kjøper ofte, eller hent varene fra ukas middager.' }), h('button', { 'class': 'knapp sterk', onclick: varerTilLista, text: 'Hent fra ukas middager' })])
    ]);
  }

  function vareArk() {
    var a = ark, n = h('input', { type: 'text', maxlength: 80, 'aria-label': 'Vare' }), m = h('input', { type: 'text', maxlength: 20, placeholder: 'Mengde', 'aria-label': 'Mengde', 'class': 'mengdef' });
    n.value = a.navn; m.value = a.mengde;
    n.addEventListener('input', function () { a.navn = n.value; }); m.addEventListener('input', function () { a.mengde = m.value; });
    function steg(d) { return function () { var x = /^(\d+(?:[.,]\d+)?)(.*)$/.exec(a.mengde.trim() || '1'), v, hopp; if (!x) { return; } v = +x[1].replace(',', '.'); hopp = /\bg\b|\bml\b/.test(x[2]) ? 100 : 1; v = Math.max(hopp === 100 ? 100 : 1, v + d * hopp); a.mengde = m.value = String(v).replace('.', ',') + x[2]; }; }
    return bakgrunn([h('h2', { 'class': 'stor', text: 'Endre vare' }), h('div', { 'class': 'felt' }, [n]), h('div', { 'class': 'mengde' }, [h('button', { 'class': 'rund', 'aria-label': 'Mindre', onclick: steg(-1), text: '−' }), m, h('button', { 'class': 'rund', 'aria-label': 'Mer', onclick: steg(1), text: '+' })]),
      h('p', { 'class': 'ledetekst', text: 'Hvor i butikken? Det huskes til neste gang.' }), h('div', { 'class': 'valg' }, st.aisles.map(function (x) { return h('button', { 'class': a.avd === x.id ? 'paa' : '', onclick: function () { a.avd = x.id; tegn(); } }, [h('span', { 'class': 'vik', 'aria-hidden': 'true', text: x.icon }), x.name]); })),
      h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { var v = st.shopping.filter(function (x) { return x.id === a.id; })[0]; ark = null; if (v && a.navn.trim()) { v.name = a.navn.trim(); v.amount = a.mengde.trim(); v.section = a.avd; } tegn(); gjor('shop/edit', { id: a.id, name: a.navn, amount: a.mengde, section: a.avd }, null, a); }, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' }), h('button', { 'class': 'knapp', onclick: function () { ark = null; fjernVare(a.id); tegn(); gjor('shop/remove', { id: a.id }); }, text: 'Fjern fra lista' })])]);
  }
  function avdelingArk() {
    var a = ark;
    function flytt(i, d) { return function () { var x = a.rekke.splice(i, 1)[0]; a.rekke.splice(i + d, 0, x); tegn(); }; }
    return bakgrunn([h('h2', { 'class': 'stor', text: 'Rekkefølge i butikken' }), h('p', { 'class': 'svak', text: 'Sett avdelingene slik dere går gjennom butikken.' }), h('div', { 'class': 'rekke' }, a.rekke.map(function (id, i) {
      var x = st.aisles.filter(function (y) { return y.id === id; })[0];
      return h('div', null, [h('span', { 'class': 'vik', 'aria-hidden': 'true', text: x.icon }), h('b', { text: x.name }), h('button', { 'class': 'rund', disabled: !i, 'aria-label': x.name + ' opp', onclick: flytt(i, -1), text: '↑' }), h('button', { 'class': 'rund', disabled: i === a.rekke.length - 1, 'aria-label': x.name + ' ned', onclick: flytt(i, 1), text: '↓' })]);
    })), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { ark = null; gjor('shop/order', { sections: a.rekke }, 'Rekkefølgen er lagret.', a); }, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' })])]);
  }

  // Varene i en rett: hver vare har sin egen knapp til handlelista, så det dere har fra før, kan bli stående
  function rettVarer(a, kjent) {
    hentVarer();
    var liste = a.varer !== null ? a.varer : kjent ? kjent.items.slice() : [], boks = h('div', { 'class': 'rvarer' }), ny = h('input', { type: 'text', maxlength: 200, placeholder: liste.length ? 'Legg til en vare' : 'For eksempel: 400 g kjøttdeig, lefser, mais', 'aria-label': 'Ny vare i retten' });
    var navn = (a.navn || '').trim(), mangler = liste.filter(function (t) { return !paaLista(delt(t).navn); });
    ny.value = a.nyvare || ''; ny.addEventListener('input', function () { a.nyvare = ny.value; });
    function legg() { var t = (a.nyvare || '').split(',').map(function (x) { return x.trim(); }).filter(Boolean); if (!t.length) { return; } a.varer = liste.concat(t); a.nyvare = ''; a.fokus = true; a.mal(); }
    ny.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.stopPropagation(); legg(); } });
    liste.forEach(function (t, i) {
      var d = delt(t), v = paaLista(d.navn);
      boks.appendChild(h('div', { 'class': 'rvare' + (v ? ' paa' : '') }, [h('span', { 'class': 'vbilde', 'aria-hidden': 'true', text: bildeTil(d.navn) }), h('span', { 'class': 'vnavn' }, [h('b', { text: d.navn }), d.mengde ? h('small', { text: d.mengde }) : null]),
        h('button', { 'class': 'rleg', 'aria-pressed': String(!!v), onclick: function () { if (v) { if (!v.id) { return; } fjernVare(v.id); a.mal(); gjor('shop/remove', { id: v.id }); } else { visNye([t], navn); a.mal(); gjor('shop/add', { items: [t], 'for': navn }); } }, text: v ? 'På lista ✓' : 'Legg på lista' }),
        h('button', { 'class': 'vmer', 'aria-label': 'Ta ' + d.navn + ' ut av retten', onclick: function () { a.varer = liste.filter(function (x, n) { return n !== i; }); a.mal(); }, text: '×' })]));
    });
    if (a.fokus) { a.fokus = false; setTimeout(function () { ny.focus(); }, 0); }
    return h('div', null, [h('div', { 'class': 'rtopp1' }, [h('p', { 'class': 'ledetekst', text: 'Dette trenger dere' }), mangler.length > 1 ? h('button', { 'class': 'lenke', onclick: function () { visNye(mangler, navn); a.mal(); gjor('shop/add', { items: mangler, 'for': navn }); }, text: 'Legg alle på lista (' + mangler.length + ')' }) : null]), boks,
      h('div', { 'class': 'felt' }, [ny, h('button', { 'class': 'knapp', onclick: legg, text: 'Legg til' })])]);
  }

  // ---------- husk ----------
  function huskeRader(v) {  // trykk for å krysse av
    var x = T.husk(v);
    return x.liste.map(function (r) {
      var p = r.person && person(r.person);
      return h('button', { 'class': 'huskes' + (r.done ? ' gjort' : ''), role: 'checkbox', 'aria-checked': String(r.done), onclick: function () { r.done = !r.done; tegn(); gjor('remember/done', { date: x.dag, id: r.id, done: r.done }); } },
        [p ? hode(p) : h('span', { 'class': 'hodet alle', 'aria-hidden': 'true', text: '!' }), h('span', { 'class': 'huskt', text: r.text }), h('i', { 'class': 'hake', 'aria-hidden': 'true' })]);
    });
  }
  function huskeTopp(v) {
    var x = T.husk(v);
    return h('div', { 'class': 'husktopp' }, [h('h2', { text: x.tittel }), h('button', { 'class': 'rund', 'aria-label': 'Husk noe nytt', onclick: function () { nyHusk(x.dag); }, text: '+' })]);
  }
  function nyHusk(dag) { ark = { type: 'husk', tekst: '', person: null, hver: false, dager: [], dag: dag || iso(naa()) }; tegn(); fokus(); }
  function dagvelger(a, mal) {
    var f = h('input', { type: 'date', 'class': 'liten', 'aria-label': 'Annen dag', value: a.dag }), i, d = [];
    f.addEventListener('change', function () { if (f.value) { a.dag = f.value; mal(); } });
    for (i = 0; i < 7; i += 1) { d.push(pluss(naa(), i)); }
    return h('div', { 'class': 'valg' }, d.map(function (x, nr) { return h('button', { 'class': a.dag === iso(x) ? 'paa' : '', onclick: function () { a.dag = iso(x); mal(); }, text: nr === 0 ? 'I dag' : nr === 1 ? 'I morgen' : stor(DAGER[x.getDay()]) }); }).concat([f]));
  }
  function huskArk() {
    var a = ark, felt = h('div'), feilen = h('p', { 'class': 'feiltekst', role: 'alert' }), inp = h('input', { type: 'text', maxlength: 80, placeholder: 'For eksempel: Gymtøy Alex hver fredag', 'aria-label': 'Hva skal huskes?' });
    inp.value = a.tekst;
    function mal() {
      felt.innerHTML = '';
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvem skal huske det?' }));
      felt.appendChild(h('div', { 'class': 'valg' }, [h('button', { 'class': a.person ? '' : 'paa', onclick: function () { a.person = null; mal(); }, text: 'Alle' })].concat(st.people.map(function (p) { return h('button', { 'class': a.person === p.id ? 'paa' : '', onclick: function () { a.person = p.id; mal(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); }))));
      felt.appendChild(h('div', { 'class': 'bytt iark' }, [['Én dag', false], ['Hver uke', true]].map(function (v) { return h('button', { 'class': a.hver === v[1] ? 'paa' : '', onclick: function () { a.hver = v[1]; if (a.hver && !a.dager.length) { a.dager = [(fraIso(a.dag).getDay() + 6) % 7]; } mal(); }, text: v[0] }); })));
      if (!a.hver) { felt.appendChild(dagvelger(a, mal)); return; }
      felt.appendChild(h('div', { 'class': 'valg' }, KORT.map(function (k, i) { var paa = a.dager.indexOf(i) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), 'aria-label': DAGER[(i + 1) % 7], onclick: function () { if (paa) { a.dager.splice(a.dager.indexOf(i), 1); } else { a.dager.push(i); } mal(); }, text: k }); })));
      felt.appendChild(h('p', { 'class': 'svak', style: 'margin-top:8px', text: 'Har personen skolefri den dagen, vises det ikke.' }));
    }
    inp.addEventListener('input', function () {
      a.tekst = inp.value; feilen.textContent = ''; if (a.id) { return; }
      var o = tolk(inp.value, true), foer = [a.person, a.hver, a.dager.join(), a.dag].join('|');
      if (o.hvem.length === 1) { a.person = o.hvem[0]; }
      if (o.hver !== undefined) { a.hver = true; a.dager = [o.hver]; } else if (o.dag) { a.hver = false; a.dag = o.dag; }
      if (foer !== [a.person, a.hver, a.dager.join(), a.dag].join('|')) { mal(); }
    });
    function lagre() {
      var t = a.id ? a.tekst.trim() : tolk(a.tekst, true).tittel;
      if (!t) { feilen.textContent = t_('Skriv hva som skal huskes.'); inp.focus(); return; }
      ark = null; gjor('remember', { id: a.id || null, text: stor(t), person: a.person, days: a.hver ? a.dager : [], date: a.dag }, 'Lagret: ' + stor(t) + '.', a);
    }
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { lagre(); } });
    mal();
    return bakgrunn([a.id ? h('h2', { 'class': 'stor', text: 'Endre' }) : huskEllerBeskjed('husk'), h('div', { 'class': 'felt' }, [inp]), feilen, felt, h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' }),
      a.id ? h('button', { 'class': 'knapp', onclick: function () { ark = null; gjor('remember/delete', { id: a.id }, 'Fjernet.'); }, text: 'Slett' }) : h('button', { 'class': 'knapp', onclick: visHuskeliste, text: 'Se alt' })])]);
  }
  function datoTekst(i) { var d = fraIso(i); return d.getDate() + '. ' + MND[d.getMonth()] + (d.getFullYear() !== naa().getFullYear() ? ' ' + d.getFullYear() : ''); }
  function naarHusk(r) { return r.days.length === 7 ? 'hver dag' : r.days.length ? 'hver ' + r.days.map(function (d) { return DAGER[(d + 1) % 7]; }).join(' og ') : DAGER[fraIso(r.date).getDay()] + ' ' + datoTekst(r.date); }
  function visHuskeliste() { ark = { type: 'huskeliste' }; tegn(); }
  function huskelisteArk() {
    return bakgrunn([h('h2', { 'class': 'stor', text: 'Alt som skal huskes' }), h('div', { 'class': 'retter' }, st.remember.length ? st.remember.map(function (r) {
      return h('button', { onclick: function () { ark = { type: 'husk', id: r.id, tekst: r.text, person: r.person, hver: r.days.length > 0, dager: r.days.slice(), dag: r.date || iso(naa()) }; tegn(); } }, [h('b', { text: r.text }), h('span', { text: (r.person ? navn([r.person]) : 'Alle') + ', ' + naarHusk(r) })]);
    }) : [h('p', { 'class': 'svak', text: 'Ingenting ennå.' })]), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { nyHusk(); }, text: 'Legg til' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])]);
  }

  // ---------- oppdrag: hvem er du? ----------
  var barnet = null;
  function barnPerson(k) { return st.people.filter(function (p) { return p.kid === k.id; })[0] || { id: '', name: k.name, color: '#5f6b73', avatar: DYRNAVN[st.kids.indexOf(k)] }; }
  function oppdragSide() {
    if (st.kids.length === 1) { barnet = st.kids[0].id; }
    if (barnet) { return null; }
    return h('div', { 'class': 'side flate2' }, [h('div', { 'class': 'topp' }, [h('h1', { 'class': 'tittel', text: 'Hvem er du?' })]), h('div', { 'class': 'barna' }, st.kids.map(function (k) {
      return h('button', { 'class': 'barnkort', onclick: function () { barnet = k.id; tegn(); } }, [hode(barnPerson(k)), h('b', { text: k.name }), h('span', { 'class': 'linja1', text: k.ready + (k.ready === 1 ? ' oppdrag klart' : ' oppdrag klare') }),
        h('span', { 'class': 'tall1' }, [k.screen_time ? h('span', null, [h('b', { text: k.minutes + ' min' }), 'skjermtid']) : null, h('span', null, [h('b', { text: k.kr_week + ' kr' }), 'denne uka'])]), k.waiting ? h('span', { 'class': 'venter1', text: k.waiting + ' venter på en voksen' }) : null]);
    }))]);
  }

  // ---------- ny avtale ----------
  // «Tannlege Alex fredag 14:30» fyller ut skjemaet mens man skriver
  function tolk(t, medHver) {
    var o = { hvem: [] }, n = naa(), m, i;
    function ta_(re, f) { m = re.exec(t); if (m && f(m) !== false) { t = t.replace(m[0], ' '); return true; } return false; }
    st.people.forEach(function (p) {
      var ren = p.name.replace(/[^\wæøåÆØÅ -]/g, ''), re = new RegExp('(^|[\\s,])' + ren + '(?=[\\s,]|$)', 'i'), x = re.exec(t);
      if (!x) { return; }
      o.hvem.push(p.id);
      if (!/(^|\s)(av|til|for|med|hos|på|of|to|with|at|from)$/i.test(t.slice(0, x.index))) { t = t.replace(re, ' '); }
    });
    if (S.lang !== 'nb') { return tolkAndre(function () { return t; }, o, n, ta_, medHver); }
    if (medHver && ta_(/(^|\s)hver (søn|man|tirs|ons|tors|fre|lør)dag(?=\s|,|$)/i, function (m) { o.hver = (['søn', 'man', 'tirs', 'ons', 'tors', 'fre', 'lør'].indexOf(m[2].toLowerCase()) + 6) % 7; })) { o.tittel = rens(t); return o; }
    ta_(/(^|\s)i morgen(?=\s|,|$)/i, function () { o.dag = iso(pluss(n, 1)); }) || ta_(/(^|\s)i dag(?=\s|,|$)/i, function () { o.dag = iso(n); }) ||
      ta_(/(^|\s)(?:på )?(søndag|mandag|tirsdag|onsdag|torsdag|fredag|lørdag)(?=\s|,|$)/i, function (m) { i = (DAGER.indexOf(m[2].toLowerCase()) - n.getDay() + 7) % 7; o.dag = iso(pluss(n, i)); }) ||
      ta_(/(^|\s)(?:den )?(\d{1,2})\. ?(januar|februar|mars|april|mai|juni|juli|august|september|oktober|november|desember)(?=\s|,|$)/i, function (m) {
        var d = new Date(n.getFullYear(), MND.indexOf(m[3].toLowerCase()), +m[2]); if (d < pluss(n, 0)) { d.setFullYear(d.getFullYear() + 1); } o.dag = iso(d); });
    ta_(/(^|\s)(?:kl\.? ?(\d{1,2})(?:[:.](\d\d))?|(\d{1,2})[:.](\d\d)|(\d{1,2})(?= ?[-–] ?\d))(?: ?(?:-|–|til) ?(\d{1,2})(?:[:.](\d\d))?)?(?=\s|,|$)/i, function (m) {
      var a = +(m[2] || m[4] || m[6]), b = +(m[3] || m[5] || 0);
      if (a > 23 || b > 59) { return false; }
      o.fra = to(a) + ':' + to(b); if (m[7] && +m[7] < 24) { o.til = to(+m[7]) + ':' + (m[8] || '00'); }
    });
    o.tittel = rens(t);
    return o;
  }
  // Andre språk bruker dagene og månedene fra språkfila. Ordene for i dag, i morgen og hver er engelske
  function tolkAndre(rest, o, n, ta_, medHver) {
    var D7 = DAGER.join('|'), M12 = MND.join('|'), K3 = DAGER.map(function (d) { return d.slice(0, 3); }).join('|');
    function dagnr(x) { var k = x.toLowerCase().slice(0, 3); return DAGER.map(function (d) { return d.toLowerCase().slice(0, 3); }).indexOf(k); }
    function dato(d, m) { var x = new Date(n.getFullYear(), MND.map(function (y) { return y.toLowerCase(); }).indexOf(m.toLowerCase()), +d); if (x < pluss(n, 0)) { x.setFullYear(x.getFullYear() + 1); } o.dag = iso(x); }
    if (medHver && ta_(new RegExp('(^|\\s)(?:every |on )?(' + D7 + ')s(?=\\s|,|$)|(^|\\s)every (' + D7 + '|' + K3 + ')(?=\\s|,|$)', 'i'), function (m) { o.hver = (dagnr(m[2] || m[4]) + 6) % 7; })) { o.tittel = rens(rest()); return o; }
    ta_(/(^|\s)tomorrow(?=\s|,|$)/i, function () { o.dag = iso(pluss(n, 1)); }) || ta_(/(^|\s)(today|tonight)(?=\s|,|$)/i, function () { o.dag = iso(n); }) ||
      ta_(new RegExp('(^|\\s)(?:on )?(?:' + '(\\d{1,2})(?:st|nd|rd|th|\\.)? (?:of )?(' + M12 + ')|(' + M12 + ') (\\d{1,2})(?:st|nd|rd|th)?' + ')(?=\\s|,|$)', 'i'), function (m) { dato(m[2] || m[5], m[3] || m[4]); }) ||
      ta_(new RegExp('(^|\\s)(?:on |next )?(' + D7 + '|' + K3 + ')(?=\\s|,|$)', 'i'), function (m) { o.dag = iso(pluss(n, (dagnr(m[2]) - n.getDay() + 7) % 7)); });
    ta_(/(^|\s)(?:at |from )?(\d{1,2})(?:[:.](\d\d))? ?(am|pm)?(?: ?(?:-|–|to|until|till) ?(\d{1,2})(?:[:.](\d\d))? ?(am|pm)?)?(?=\s|,|$)/i, function (m) {
      function tt(x, ap) { x = +x; return /pm/i.test(ap || '') && x < 12 ? x + 12 : /am/i.test(ap || '') && x === 12 ? 0 : x; }
      if (!m[3] && !m[4] && !m[5] && !/(^|\s)at /i.test(m[0])) { return false; }  // «Room 12» er ikke et klokkeslett
      var a = tt(m[2], m[4] || (m[5] && m[7])), b = +(m[3] || 0); if (a > 23 || b > 59) { return false; }
      o.fra = to(a) + ':' + to(b); if (m[5]) { var c = tt(m[5], m[7] || m[4]); if (c < 24) { o.til = to(c) + ':' + (m[6] || '00'); } }
    });
    o.tittel = rens(rest()); return o;
  }
  function rens(t) { return t.replace(/\s+/g, ' ').replace(/^( |,|og |and )+|( og| med| and| with| at| on|,| )+$/gi, ''); }
  function timeEtter(k) { var p = k.split(':'); return +p[0] >= 23 ? '23:59' : to(+p[0] + 1) + ':' + p[1]; }
  function nyAvtale(dag, hvem) {
    if (st.calendar === false) { si('Velg en kalender først: Innstillinger, Enheter og tjenester, Familie-oppdrag, tannhjulet, Familietavla.', true); return; }
    var t = Math.min(22, naa().getHours() + 1);
    ark = { type: 'avtale', tekst: '', dag: dag || iso(naa()), hvem: hvem ? [hvem] : [], hele: false, sted: '', notat: '', fra: to(t) + ':00', til: to(t + 1) + ':00' }; ark.slutt = ark.dag; tegn(); fokus();
  }
  function dagfra(t) { return new Date(t.slice(0, 10) + 'T12:00:00'); }
  function sisteDag(e) { return e.all_day ? iso(pluss(dagfra(e.end), -1)) : iso(new Date(e.end)); }
  function endreAvtale(e) {
    var forste = e.all_day ? e.start : iso(new Date(e.start));
    ark = { type: 'avtale', id: e.id, tekst: e.title, dag: forste, slutt: sisteDag(e), sted: e.place || '', notat: e.notes || '', hvem: e.people.length === st.people.length ? [] : e.people.slice(), hele: e.all_day, gjentas: e.repeats, fra: e.all_day ? '12:00' : kl(e.start), til: e.all_day ? '13:00' : kl(e.end) }; tegn();
  }
  // Et trykk viser avtalen. Valgene for å endre den kommer først når man ber om dem
  function visAvtale(e) { ark = { type: 'vis', e: e }; tegn(); }
  function visArk() {
    var e = ark.e, a = dagfra(e.all_day ? e.start : iso(new Date(e.start))), b = dagfra(sisteDag(e)), flere = iso(a) !== iso(b), alle = e.people.length === st.people.length && !e.free;
    function dato(d) { return stor(DAGER[d.getDay()]) + ' ' + d.getDate() + '. ' + MND[d.getMonth()]; }
    function rad(ik, kids) { var i = h('span'); i.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + ik + '" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'; return h('div', { 'class': 'vrad' }, [i.firstChild, h('div', null, kids)]); }
    var naar = !flere ? [h('b', { text: dato(a) }), h('span', { text: e.all_day ? 'Hele dagen' : kl(e.start) + '–' + kl(e.end) })] :
      [h('b', { text: dato(a) + (e.all_day ? '' : ' kl. ' + kl(e.start)) }), h('span', { text: 'til og med' }), h('b', { text: dato(b) + (e.all_day ? '' : ' kl. ' + kl(e.end)) })];
    if (e.repeats) { naar.push(h('span', { text: 'Gjentas' })); }
    var laast = e.school ? 'Skoletiden endres under Foreldre.' : e.free ? 'Fridager endres under Foreldre.' : !e.editable ? 'Denne må endres i kalenderen den kommer fra.' : null;
    return bakgrunn([h('h2', { 'class': 'stor', text: e.title }),
      rad('M4 6h16v14H4zM4 10h16M8 3v4M16 3v4', naar),
      rad('M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21c0-4 3-6 7-6s7 2 7 6M16 3.500a4 4 0 0 1 0 7M18 15.500c2.500.800 4 2.600 4 5.500', alle ? [h('b', { text: 'Hele familien' })] : [h('div', { 'class': 'vfolk' }, e.people.map(function (i) { var p = person(i); return p ? h('span', null, [hode(p), h('b', { raa: p.name })]) : null; }))]),
      e.place ? rad('M12 21s7-6.500 7-12a7 7 0 0 0-14 0c0 5.500 7 12 7 12zM12 11.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z', [h('b', { raa: e.place }),
        mobil() && !e.school ? h('a', { 'class': 'lenke', target: '_blank', rel: 'noopener noreferrer', href: 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(e.place), text: 'Åpne i kart' }) : null]) : null,
      e.notes ? rad('M4 6h16M4 12h16M4 18h10', [notat(e.notes)]) : null,
      laast ? h('p', { 'class': 'svak vlaast', text: laast }) : null,
      h('div', { 'class': 'rad' }, [laast ? null : h('button', { 'class': 'knapp sterk', onclick: function () { endreAvtale(e); }, text: 'Endre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])]);
  }
  // Lenker i beskrivelsen kan åpnes på telefonen. På en skjerm på veggen ville de tatt bort tavla
  function notat(t) {
    if (!mobil()) { return h('p', { 'class': 'notat', raa: t }); }
    return h('p', { 'class': 'notat' }, t.split(/(https?:\/\/[^\s<>"]+)/).map(function (x, i) { return i % 2 ? h('a', { href: x, target: '_blank', rel: 'noopener noreferrer', raa: x }) : h('span', { raa: x }); }));
  }
  function fokus() { var i = rot.querySelector('.ark input'); if (i) { i.focus(); } }
  function bakgrunn(kids) { return h('div', { 'class': 'slor', onclick: function (e) { if (e.target === e.currentTarget) { ark = null; tegn(); } } }, [h('div', { 'class': 'ark', role: 'dialog' }, kids)]); }
  function lukk() { ark = null; tegn(); }

  function avtaleArk() {
    var a = ark, felt = h('div'), inp = h('input', { type: 'text', maxlength: 120, placeholder: 'For eksempel: Tannlege Alex fredag 14:30', 'aria-label': 'Hva skal skje?' }), feilen = h('p', { 'class': 'feiltekst', role: 'alert' });
    inp.value = a.tekst;
    var sted = h('input', { type: 'text', maxlength: 250, placeholder: 'Adresse eller sted', 'aria-label': 'Hvor?', autocomplete: 'off' }), notatet = h('textarea', { rows: 2, maxlength: 8000, placeholder: 'Beskrivelse, for eksempel hva som skal være med', 'aria-label': 'Beskrivelse' });
    sted.value = a.sted; notatet.value = a.notat;
    sted.addEventListener('input', function () { a.sted = sted.value; }); notatet.addEventListener('input', function () { a.notat = notatet.value; });
    function flytt(dag) { var n = Math.round((dagfra(a.slutt) - dagfra(a.dag)) / 864e5); a.dag = dag; a.slutt = iso(pluss(dagfra(dag), n)); }  // like lang som før
    function mal() {
      felt.innerHTML = '';
      var dager = [], i, f;
      for (i = 0; i < 7; i += 1) { dager.push(pluss(naa(), i)); }
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvem gjelder det? Velger du ingen, gjelder det alle.' }));
      felt.appendChild(h('div', { 'class': 'valg' }, st.people.map(function (p) {
        var paa = a.hvem.indexOf(p.id) >= 0;
        return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), onclick: function () { if (paa) { a.hvem.splice(a.hvem.indexOf(p.id), 1); } else { a.hvem.push(p.id); } mal(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]);
      })));
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Når?' }));
      f = h('input', { type: 'date', 'class': 'liten', 'aria-label': 'Annen dag', value: a.dag });
      f.addEventListener('change', function () { if (f.value) { flytt(f.value); mal(); } });
      felt.appendChild(h('div', { 'class': 'valg' }, dager.map(function (d, nr) {
        return h('button', { 'class': a.dag === iso(d) ? 'paa' : '', onclick: function () { flytt(iso(d)); mal(); }, text: nr === 0 ? 'I dag' : nr === 1 ? 'I morgen' : stor(DAGER[d.getDay()]) });
      }).concat([f])));
      var fra = h('input', { type: 'time', 'class': 'liten', 'aria-label': 'Fra', value: a.fra }), til = h('input', { type: 'time', 'class': 'liten', 'aria-label': 'Til', value: a.til });
      fra.addEventListener('change', function () { if (fra.value) { a.fra = fra.value; if (a.til <= a.fra && a.slutt === a.dag) { a.til = timeEtter(a.fra); til.value = a.til; } } });
      til.addEventListener('change', function () { if (!til.value) { return; } a.til = til.value;
        if (a.slutt === a.dag && a.til < a.fra) { a.slutt = iso(pluss(dagfra(a.dag), 1)); a.natt = true; mal(); } else if (a.natt && a.til > a.fra) { a.slutt = a.dag; a.natt = false; mal(); } });
      var siste = h('input', { type: 'date', 'class': 'liten', 'aria-label': 'Siste dag', value: a.slutt, min: a.dag });
      siste.addEventListener('change', function () { if (siste.value) { a.slutt = siste.value < a.dag ? a.dag : siste.value; a.natt = false; mal(); } });
      felt.appendChild(h('div', { 'class': 'valg' }, (a.hele ? [h('span', { 'class': 'mellom', text: 'til og med' }), siste] : [fra, h('span', { 'class': 'mellom', text: 'til' }), til].concat(a.slutt !== a.dag ? [siste] : [])).concat([h('button', { 'class': a.hele ? 'paa' : '', 'aria-pressed': String(a.hele), onclick: function () { a.hele = !a.hele; if (!a.hele) { a.slutt = a.dag; if (a.til <= a.fra) { a.til = timeEtter(a.fra); } } mal(); }, text: 'Hele dagen' })])));
    }
    inp.addEventListener('input', function () {
      a.tekst = inp.value; feilen.textContent = '';
      if (a.id) { return; }
      var o = tolk(inp.value), f = a.fra, t = a.til, d = a.dag, n = a.hvem.length;
      if (o.dag) { flytt(o.dag); }
      if (o.fra) { a.fra = o.fra; a.til = o.til && o.til > o.fra ? o.til : timeEtter(o.fra); a.hele = false; a.slutt = a.dag; }
      o.hvem.forEach(function (p) { if (a.hvem.indexOf(p) < 0) { a.hvem.push(p); } });
      if (f !== a.fra || t !== a.til || d !== a.dag || n !== a.hvem.length) { mal(); }
    });
    function lagre() {
      var tittel = a.id ? a.tekst.trim() : tolk(a.tekst).tittel;
      if (!tittel) { feilen.textContent = t_('Skriv hva som skal skje.'); inp.focus(); return; }
      ark = null; gjor('event', { id: a.id || null, title: tittel, date: a.dag, last: a.slutt, all_day: a.hele, start: a.fra, end: a.til, people: a.hvem, place: a.sted, notes: a.notat }, a.id ? 'Avtalen er lagret.' : tittel + ' er lagt i kalenderen.', a);
    }
    [inp, sted].forEach(function (x) { x.addEventListener('keydown', function (e) { if (e.key === 'Enter') { lagre(); } }); });
    mal();
    return bakgrunn([h('h2', { 'class': 'stor', text: a.id ? 'Endre avtale' : 'Ny avtale' }), a.gjentas ? h('p', { 'class': 'svak', text: 'Avtalen gjentas. Endringen gjelder bare denne dagen.' }) : null, h('div', { 'class': 'felt' }, [inp]), feilen, felt,
      h('div', { 'class': 'felt' }, [sted]), h('div', { 'class': 'felt' }, [notatet]),
      h('div', { 'class': 'rad fast' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' }),
        a.id ? h('button', { 'class': 'knapp', onclick: function () { ark = null; gjor('event/delete', { id: a.id }, 'Avtalen er fjernet.'); }, text: 'Fjern avtalen' }) : null])]);
  }

  // ---------- når ingen bruker tavla: bilder og klokke, eller mørk skjerm om natta ----------
  var visEl = null, visListe = [], visNr = 0, visNeste = 0, visLaster = false, visProve = false;
  function hentFil(sti, ferdig) {
    var ha = haInne();
    if (!ha || !ha.fetchWithAuth) { ferdig(API + sti); return; }
    ha.fetchWithAuth(API + sti).then(function (r) { if (!r.ok) { throw new Error(); } return r.blob(); }).then(function (b) { ferdig(URL.createObjectURL(b), true); }, function () { ferdig(''); });
  }
  function erNatt() { var s = st.show, n = naa(), k = to(n.getHours()) + ':' + to(n.getMinutes()); return !!s.night && (s.from <= s.to ? k >= s.from && k < s.to : k >= s.from || k < s.to); }
  function vekk(e) { if (!visEl) { return; } if (e) { e.stopPropagation(); e.preventDefault(); } var b = visEl; visEl = null; visProve = false; sist = Date.now(); document.body.removeChild(b); hent(); }
  function visInfo() {
    var n = naa(), i = visEl.querySelector('.visinfo'), v0 = st.weather.now, neste = T.videre(iso(n), true).filter(function (e) { return !e.all_day && Date.parse(e.start) > n; })[0], natt = erNatt() && !visProve;
    visEl.className = 'vis' + (natt ? ' natta' : visListe.length ? '' : ' utenbilder');
    i.innerHTML = '';
    i.appendChild(h('div', { 'class': 'visklokke', raa: S.klokka(n) }));
    if (natt) { i.style.marginBottom = 4 + n.getMinutes() % 12 * 3 + 'vh'; return; }  // klokka flytter seg, så den ikke brenner seg inn
    i.style.marginBottom = '';
    i.appendChild(h('div', { 'class': 'visdato', text: stor(DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + MND[n.getMonth()] + (v0 ? ', ' + Math.round(v0.temperature) + '°' : '') }));
    if (neste) { i.appendChild(h('div', { 'class': 'visneste' }, [h('b', { text: kl(neste.start) }), ' ' + neste.title + (neste.people.length && neste.people.length < st.people.length ? ', ' + navn(neste.people) : '')])); }
    hentes().filter(function (a) { return !a.idag; }).forEach(function (a) { i.appendChild(h('div', { 'class': 'visneste medDunk' }, a.dunker.map(dunk).concat([h('span', { text: a.fet + ' ' + a.tekst })]))); });
    st.messages.slice(-3).forEach(function (m) { i.appendChild(h('div', { 'class': 'visneste visbeskjed', text: (m.who ? m.who + ': ' : '') + m.text })); });
  }
  function nesteBilde() {
    if (!visEl || visLaster || !visListe.length || (erNatt() && !visProve)) { return; }
    var id = visListe[visNr % visListe.length], her = visEl; visNr += 1; visLaster = true;
    hentFil('vis/' + id, function (url, egen) {
      var img = new Image();
      function ferdig() { visLaster = false; visNeste = Date.now() + Math.max(5, st.show.every) * 1000; }
      img.onerror = function () { visLaster = false; visNeste = Date.now() + 3000; };
      img.onload = function () {
        ferdig(); if (visEl !== her) { return; }
        var r = img.width / img.height / (window.innerWidth / window.innerHeight), ny = h('div', { 'class': 'visbilde' + (r < .72 || r > 1.4 ? ' helt1' : ''), style: 'background-image:url("' + url + '")' }), gamle = her.querySelectorAll('.visbilde');
        her.insertBefore(ny, her.querySelector('.visskygge')); ny.offsetWidth; ny.className += ' paa';
        setTimeout(function () { [].forEach.call(gamle, function (g) { if (g.parentNode) { g.parentNode.removeChild(g); } if (g.fil) { URL.revokeObjectURL(g.fil); } }); }, 1500);
        if (egen) { ny.fil = url; }
      };
      if (url) { img.src = url; } else { img.onerror(); }
    });
  }
  function stokk(l) { var i, j, x; for (i = l.length - 1; i > 0; i -= 1) { j = Math.floor(Math.random() * (i + 1)); x = l[i]; l[i] = l[j]; l[j] = x; } return l; }
  function hvil(prove) {
    if (visEl || !st) { return; }
    visProve = !!prove; visNr = 0; visNeste = 0; visLaster = false; visListe = [];
    visEl = h('div', { 'class': 'vis', role: 'button', 'aria-label': 'Tilbake til tavla', onclick: vekk }, [h('div', { 'class': 'visskygge' }), h('div', { 'class': 'visinfo' })]);
    document.body.appendChild(visEl); visInfo();
    if (st.show.on || prove) { call('vis').then(function (l) { visListe = stokk(l); if (visEl) { visInfo(); nesteBilde(); } }, function () {}); }
  }
  setInterval(function () {
    if (!st || !st.show) { return; }
    if (visEl) {
      visInfo();
      if (!visProve && !st.show.on && !erNatt()) { vekk(); return; }
      if (!visListe.length && (st.show.on || visProve) && Date.now() > visNeste) { visNeste = Date.now() + 60000; call('vis').then(function (l) { if (l.length) { visListe = stokk(l); visNeste = 0; } }, function () { visNeste = Date.now() + 10000; }); return; }  // Home Assistant kan ha startet på nytt
      if (visNr && visNr % Math.max(1, visListe.length) === 0 && !visLaster && Date.now() > visNeste) { call('vis').then(function (l) { if (l.length) { visListe = stokk(l); } }, function () {}); }
      if (Date.now() > visNeste) { nesteBilde(); }
      return;
    }
    if (!mobil() && (st.show.on || erNatt()) && !ark && !document.hidden && Date.now() - sist > st.show.after * 60000) { hvil(false); }
  }, 2000);

  // ---------- beskjeder ----------
  function beskjedArk() {
    var a = ark, inp = h('textarea', { maxlength: 200, rows: 3, placeholder: 'Skriv beskjeden her', 'aria-label': 'Beskjed' }), feilen = h('p', { 'class': 'feiltekst', role: 'alert' }), felt = h('div');
    inp.value = a.tekst; inp.addEventListener('input', function () { a.tekst = inp.value; feilen.textContent = ''; });
    function valg(n, l) { return h('div', { 'class': 'valg' }, l.map(function (v) { return h('button', { 'class': a[n] === v[0] ? 'paa' : '', 'aria-pressed': String(a[n] === v[0]), onclick: function () { a[n] = v[0]; mal(); } }, [v[2] ? h('span', { 'class': 'prikk', style: 'background:' + v[2] }) : null, v[1]]); })); }
    function mal() {
      felt.innerHTML = '';
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Fra hvem?' })); felt.appendChild(valg('fra', st.people.map(function (p) { return [p.name, p.name, p.color]; }).concat([['', 'Ingen avsender']])));
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvor lenge skal den stå?' })); felt.appendChild(valg('dager', [[1, 'Ut dagen'], [2, 'Til i morgen kveld'], [7, 'En uke']]));
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Skal de voksne få den på telefonen?' })); felt.appendChild(valg('tlf', [[false, 'Bare på tavla'], [true, 'Tavla og telefonen']]));
    }
    function lagre() { if (!a.tekst.trim()) { feilen.textContent = t_('Skriv en beskjed først.'); inp.focus(); return; } ark = null; gjor('message', { text: a.tekst, who: a.fra, days: a.dager, phone: a.tlf }, a.tlf ? 'Beskjeden er sendt.' : 'Beskjeden står på tavla.', a); tegn(); }
    mal();
    return bakgrunn([huskEllerBeskjed('beskjed'), h('div', { 'class': 'felt' }, [inp]), feilen, felt, h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' })])]);
  }
  function huskEllerBeskjed(paa) { return h('div', { 'class': 'bytt iark' }, [['Husk', 'husk'], ['Beskjed', 'beskjed']].map(function (v) { return h('button', { 'class': v[1] === paa ? 'paa' : '', onclick: function () { var t = ark.tekst; if (v[1] === paa) { return; } if (paa === 'husk') { nyBeskjed(t); } else { nyHusk(null); ark.tekst = t; tegn(); fokus(); } }, text: v[0] }); })); }
  function nyBeskjed(t) { ark = { type: 'beskjed', tekst: t || '', fra: '', dager: 1, tlf: false }; tegn(); fokus(); }
  function visBeskjed(m) {
    var til = new Date(Date.parse(m.until) - 60000);
    T.visArk(function () { return bakgrunn([h('h2', { 'class': 'stor', text: m.who ? 'Fra ' + m.who : 'Beskjed' }), h('p', { 'class': 'langbeskjed', text: m.text }), h('p', { 'class': 'svak', text: 'Står ut ' + (iso(til) === iso(naa()) ? 'dagen' : DAGER[til.getDay()] + ' ' + til.getDate() + '. ' + MND[til.getMonth()]) }),
      h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lukk, text: 'Lukk' }), h('button', { 'class': 'knapp', onclick: function () { ark = null; st.messages = st.messages.filter(function (x) { return x.id !== m.id; }); tegn(); gjor('message/delete', { id: m.id }); }, text: 'Lest, ta den bort' })])]); });
  }

  // ---------- tegn ----------
  var FANER = [['idag', 'I dag'], ['kalender', 'Kalender'], ['middag', 'Middag'], ['handle', 'Handleliste'], ['oppdrag', 'Oppdrag'], ['foreldre', 'Foreldre']], ramme = null;
  function synlige() { return FANER.filter(function (f) { return f[0] !== 'oppdrag' || st.kids.length; }); }
  // Fanen står i adressen, så en oppdatert side kommer tilbake til samme sted. Foreldre huskes ikke, for der må man taste PIN
  function merk() { try { history.replaceState(null, '', location.pathname + location.search + (fane === 'idag' || fane === 'foreldre' ? '' : '#' + fane)); } catch (e) { /* gammel nettleser */ } }
  function bytt(f) {
    if (f === 'oppdrag') { barnet = null; }
    if (fane === 'foreldre' && f !== 'foreldre') { window.FORELDRE.las(); }
    fane = f; merk(); dagvalg = null; ark = null; si(''); clearTimeout(senere); senere = 0; if (uke) { uke = 0; hent(); } tegn(); }
  function tegn() {
    if (!st) { rot.textContent = t_(melding || 'Laster …'); return; }
    document.body.className = st.dark ? 'mork' : '';
    var gammel = rot.querySelector('.side'), rull = gammel ? gammel.scrollTop : 0, sammeFane = rot.getAttribute('data-fane') === fane;
    var side;
    side = fane === 'oppdrag' ? oppdragSide() : null;
    if (fane === 'oppdrag' && !side) {  // barnets egen side. Den beholdes mellom tegningene, så ingenting forsvinner midt i et trykk
      if (sammeFane && ramme && ramme.barn === barnet) { return; }
      if (!ramme || ramme.barn !== barnet) { ramme = h('iframe', { 'class': 'ramme', src: 'barn.html?barn=' + encodeURIComponent(barnet) + '&drakt=' + DRAKTNAVN + (window.UTGAVE || '').replace('?', '&'), title: 'Oppdrag' }); ramme.barn = barnet; }
      side = ramme;
    } else { ramme = null; }
    if (!side) { side = fane === 'foreldre' ? window.FORELDRE.side(T) : (D[fane] ? D[fane](T) : { kalender: kalenderSide, middag: middagSide, handle: handleSide, idag: idagSide }[fane]()); }
    var igjen = st.shopping.filter(function (v) { return !v.done; }).length;
    rot.innerHTML = ''; rot.setAttribute('data-fane', fane); rot.style.height = '100%';
    rot.appendChild(h('div', { 'class': 'app' }, [side,
      h('div', { 'class': 'faner', role: 'tablist' }, synlige().map(function (f) {
        var tall = f[0] === 'handle' ? igjen : f[0] === 'foreldre' ? st.waiting : 0;
        return h('button', { role: 'tab', 'aria-selected': String(fane === f[0]), 'class': fane === f[0] ? 'paa' : '', onclick: function () { bytt(f[0]); } }, [D.ikoner ? fikon(f[0]) : null, h('span', { 'class': 'fnavn', text: f[0] === 'handle' && mobil() ? 'Handle' : f[1] }), tall ? h('span', { 'class': 'antall', text: String(tall) }) : null]);
      }))]));
    if (sammeFane && /^side( |$)/.test(side.className)) { side.scrollTop = rull; }
    if (ark) { rot.appendChild(arket()); }
  }

  // Det draktene bygger med
  T = {
    hentFil: hentFil, hvil: hvil, nyBeskjed: nyBeskjed, visBeskjed: visBeskjed, bussrad: bussrad, busskort: busskort, kjoretoy: kjoretoy, dunk: dunk, dunkSvg: dunkSvg, hentes: hentes, avfallRad: avfallRad, beskjed: beskjed, dunkNavn: dunkNavn, liten: liten,
    t: t_, klokka: S.klokka, call: call, ta: ta, si: si, gjor: gjor, bakgrunn: bakgrunn, lukk: lukk, visArk: function (f) { ark = { lag: f }; tegn(); }, API: API, DYR: DYRNAVN, fraIso: fraIso, datoTekst: datoTekst, KORT: KORT, nyHusk: nyHusk, huskeRader: huskeRader, huskeTopp: huskeTopp, visHuskeliste: visHuskeliste, barnPerson: barnPerson, gjorBilde: gjorBilde, drakt: DRAKTNAVN, laast: LAAST,
    h: h, dyr: dyr, hode: hode, mat: mat, iso: iso, pluss: pluss, kl: kl, to: to, naa: naa, stor: stor, mobil: mobil, mandag: mandag, ukenr: ukenr, DAGER: DAGER, MND: MND, ikon: ikon, IK: IK, VAER: VAER, person: person, farge: farge, navn: navn, avtaler: avtaler, striper: striper,
    st: function () { return st; }, tegn: tegn, nyAvtale: nyAvtale, visAvtale: visAvtale, velgMiddag: velgMiddag, visRetter: visRetter, varerTilLista: varerTilLista, bytt: bytt,
    uke: function () { return uke; }, bla: function (n) { uke = n === 0 ? 0 : uke + n; tegn(); hent(); },
    esc: function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
    svg: function (s) { var e = h('div', { 'class': 'tegning' }); e.innerHTML = s; return e; },
    time: function (s, dag) { return klokketall(s, dag); },
    /* « regn fra kl. 18», hvis det kommer senere i dag */
    nedbor: function () { var n = naa(), i = iso(n), w = st.weather.hours.filter(function (x) { var d = new Date(x.time); return iso(d) === i && d > n && /rain|pour|snow|light|hail/.test(x.condition); })[0]; return w && !/rain|pour|snow|light|hail/.test((st.weather.now || {}).condition || '') ? ', ' + (/snow/.test(w.condition) ? 'snø' : 'regn') + ' fra kl. ' + new Date(w.time).getHours() : ''; },
    middagstid: function () { var p = (st.dinner_time || '17:00').split(':'); return +p[0] + p[1] / 60; },
    /* Hvilken dag I dag-siden viser. Etter klokka 20 er det morgendagen. */
    valgtDag: function () { var n = naa(), m = dagvalg === null ? n.getHours() >= 20 : dagvalg; return { imorgen: m, dato: pluss(n, m ? 1 : 0), dag: iso(pluss(n, m ? 1 : 0)) }; },
    bytter: function () { var m = T.valgtDag().imorgen; return h('div', { 'class': 'bytt' }, [['I dag', false], ['I morgen', true]].map(function (v) { return h('button', { 'class': v[1] === m ? 'paa' : '', onclick: function () { dagvalg = v[1]; tegn(); }, text: v[0] }); })); },
    ukevalg: function () {
      return h('div', { 'class': 'rad ukevalg' }, [h('button', { 'class': 'knapp', 'aria-label': 'Forrige uke', onclick: function () { T.bla(-1); }, text: '‹' }), h('button', { 'class': 'knapp', disabled: !uke, onclick: function () { T.bla(0); }, text: 'Denne uka' }),
        h('button', { 'class': 'knapp', 'aria-label': 'Neste uke', onclick: function () { T.bla(1); }, text: '›' }), h('button', { 'class': 'knapp sterk', onclick: function () { nyAvtale(uke ? iso(pluss(mandag(naa()), uke * 7)) : null); }, text: 'Ny avtale' })]);
    },
    /* Det som gjenstår av dagen, tidligst først */
    videre: function (dag, erIdag) { var n = naa().getTime(); return avtaler(dag).filter(function (e) { return e.all_day || !erIdag || Date.parse(e.end) > n; }).sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; }); },
    husk: function (v) { var n = naa(), i = !v.imorgen && n.getHours() >= 15 ? iso(pluss(n, 1)) : v.dag; return { dag: i, tittel: i === iso(n) ? 'Husk i dag' : 'Husk til i morgen', liste: st.pack[i] || [] }; },
    beskjeder: function () { return hentes().concat(st.messages.map(function (x) { return { fet: x.who ? x.who + ':' : '', tekst: x.text, m: x }; })); }
  };

  ['touchstart', 'mousedown', 'keydown'].forEach(function (e) { document.addEventListener(e, function () { sist = Date.now(); }, true); });
  window.addEventListener('blur', function () { if (fane === 'oppdrag') { sist = Date.now(); } });
  window.addEventListener('resize', function () { if (st && !skriver()) { tegn(); } });
  setInterval(function () {  // tilbake til I dag når ingen bruker tavla
    if (st && Date.now() - sist > HVILE * (fane === 'oppdrag' || ark ? 3 : 1) && (fane !== 'idag' || ark || dagvalg !== null)) { varetekst = ''; bytt('idag'); }
  }, 5000);
  setInterval(function () { var k = document.getElementById('klokke'), n = naa(), t = S.klokka(n); if (k && k.textContent !== t && !ark) { tegn(); } }, 1000);
  setInterval(function () { if (!ark && !document.hidden) { hent(); } }, 15000);
  setInterval(function () { if (fane === 'handle' && !ark && !document.hidden) { hent(); } }, 4000);  // flere handler gjerne samtidig
  // Barnesiden ligger i en ramme og låner tegningene herfra
  window.TAVLE = { hode: function (id) { var k = st.kids.filter(function (x) { return x.id === id; })[0]; return k ? hode(barnPerson(k)) : null; }, bilde: gjorBilde, bytt: function () { barnet = null; tegn(); }, flere: function () { return st.kids.length > 1; }, rort: function () { sist = Date.now(); }, nytt: hent };
  var start = /#(\w+)/.exec(location.hash);
  if (start && FANER.some(function (f) { return f[0] === start[1]; })) { fane = start[1]; }
  merk();
  hent();
})();
