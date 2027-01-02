(function () {
  'use strict';
  var API = window.SKJERM.api + 'tavle/', FRA = 7, TIL = 22, HVILE = 180000;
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
  // Byttes språket mens tavla står åpen, følger dagene og månedene med, også tilbake til norsk
  var NORSK = { _dager: DAGER.slice(), _mnd: MND.slice(), _kort: KORT.slice() };
  S.ved = function (d) { [[DAGER, '_dager'], [MND, '_mnd'], [KORT, '_kort']].forEach(function (x) { ((d && d[x[1]]) || NORSK[x[1]]).forEach(function (o, i) { x[0][i] = o; }); }); };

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
  function call(path, body, nokkel, forsok) {
    var opt = { headers: {}, cache: 'no-store' };
    if (nokkel) { opt.headers['X-Tavle'] = nokkel; }
    if (path === 'styring' || path === 'sentral') { opt.headers['X-Styring'] = '1'; }
    if (body) { opt.method = 'POST'; opt.headers['Content-Type'] = 'application/json'; opt.body = JSON.stringify(body); }
    return window.SKJERM.hent(API + path, opt).then(function (r) {
      return r.text().then(function (t) {  // mens Home Assistant starter, svarer den med ren tekst
        var j; try { j = JSON.parse(t); } catch (x) {
          if (body && r.status === 404 && (forsok || 0) < 20) {  // ikke tatt imot ennå: send det samme en gang til, så ingenting går tapt
            si('Home Assistant starter. Prøver igjen straks.', true);
            return new Promise(function (ok) { setTimeout(ok, 3000); }).then(function () { return call(path, body, nokkel, (forsok || 0) + 1); }).then(function (j2) { if (feil) { si(''); } return { ferdig: j2 }; });
          }
          var e = new Error(r.status === 401 || r.status === 403 ? 'Dere må logge inn i Home Assistant igjen.' : r.status === 404 || r.status >= 500 ? 'Home Assistant starter. Prøver igjen straks.' : 'Noe gikk galt.'); e.kode = 'ikke_klar'; throw e; }
        return S.klar(j, '');
      }).then(function (j) { if (j && j.ferdig) { return j.ferdig; } if (j && j.code === 'koble_til') { window.SKJERM.koble('tavle'); } if (!r.ok) { var e = new Error(j.message || 'Noe gikk galt.'); e.kode = j.code; throw e; } return j; });
    });
  }
  function ta(j) {
    if (j.theme !== DRAKTNAVN && !LAAST) { location.replace(location.pathname + '?auto=1&drakt=' + j.theme + (window.VERSJON ? '' : (window.UTGAVE || '').replace('?', '&')) + '#' + fane); }  // familien har valgt et annet utseende
    st = j; st.events.forEach(function (e) { if (!e.people.length) { e.alle = true; e.people = j.people.map(function (p) { return p.id; }); } });  // uten navn gjelder avtalen alle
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
      window.KALENDER.glem();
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
  function skriver() { var a = document.activeElement; return !!(a && a.tagName === 'INPUT' && a.type !== 'file' && a.value); }
  // Knappen som åpner filvelgeren eller kameraet. Selve feltet ligger utenfor det som tegnes på nytt
  function filknapp(id, kl_, tekst, valg, valgt) {
    var f = window.SKJERM.filfelt(id, valg, valgt);
    return h('label', { 'class': 'knapp' + kl_, 'for': id, tabindex: '0', role: 'button', onkeydown: function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); f.click(); } }, text: tekst });
  }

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
  function avtaler(dag) { return st.events.filter(function (e) { return samme(e, dag) && !(e.skip && e.skip.indexOf(dag) >= 0); }); }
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
  var DYR = window.FOTegn.DYR, DYRNAVN = window.FOTegn.DYRNAVN;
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
    [/fisk|laks|torsk|rejer|sild|rødspætte|sei\b|reke|sushi|makrell|fish|salmon|\bcod\b|tuna|shrimp|prawn/i, '<path d="M22 52c14-24 44-24 58-2l16-14v32L80 54c-14 22-44 22-58-2z" fill="#6fa8c9"/><path d="M40 37c6 10 6 20 0 30" stroke="#3f7899" stroke-width="3" fill="none"/><circle cx="33" cy="48" r="3.500" fill="#1d3544"/>'],
    [/taco|burrito|lefse|wrap/i, '<path d="M16 66a36 36 0 0 1 72 0z" fill="#c8482f"/><path d="M20 60c4-8 8-3 12-9s9-3 13-7 8 2 12 0 6 5 10 5 6 6 10 11" stroke="#5fa84a" stroke-width="9" fill="none" stroke-linecap="round"/><path d="M12 72a38 38 0 0 1 76 0z" fill="#f3bd4b"/>'],
    [/pizza/i, '<path d="M50 88L16 28c20-14 48-14 68 0z" fill="#f6cf62"/><path d="M14 30c22-16 50-16 72 0" stroke="#c98440" stroke-width="10" fill="none" stroke-linecap="round"/><circle cx="42" cy="44" r="7" fill="#c8402f"/><circle cx="62" cy="42" r="6" fill="#c8402f"/><circle cx="51" cy="63" r="6.500" fill="#c8402f"/>'],
    [/suppe|gryte|grøt|grød|gryde|chili|lapskaus|soup|stew|curry|casserole|porridge/i, '<path d="M14 48h72c0 24-14 38-36 38S14 72 14 48z" fill="#3f7899"/><ellipse cx="50" cy="48" rx="36" ry="11" fill="#e8663f"/><circle cx="42" cy="47" r="3.500" fill="#ffd9a0"/><circle cx="58" cy="50" r="3.500" fill="#7cb85c"/><path d="M38 30c-5-6 5-8 0-14M56 30c-5-6 5-8 0-14" stroke="#b9c6cc" stroke-width="4" fill="none" stroke-linecap="round"/>'],
    [/pannekake|pandekage|vaffel|vafler|lapper|vaffel|pancake|waffle/i, '<ellipse cx="50" cy="76" rx="38" ry="10" fill="#c98440"/><ellipse cx="50" cy="67" rx="38" ry="10" fill="#eeb765"/><ellipse cx="50" cy="59" rx="38" ry="10" fill="#c98440"/><ellipse cx="50" cy="50" rx="38" ry="10" fill="#f2c57c"/><path d="M42 40h18v10c0 6-18 6-18 0z" fill="#ffe588"/>'],
    [/pasta|lasagn|spagetti|spaghetti|makaroni|nudler|macaroni|noodle|bolognese/i, '<path d="M14 54h72c-2 20-14 32-36 32S16 74 14 54z" fill="#c8482f"/><path d="M20 54c4-22 18-10 20-20s16-10 20 0 18 0 20 20" fill="#f6cf62"/><path d="M28 52c4-12 14-6 18-14m8 14c-2-12 10-8 12-14" stroke="#d9a53a" stroke-width="3.500" fill="none"/><circle cx="50" cy="34" r="8" fill="#a5432c"/>'],
    [/kjøttkake|kjøttbolle|kødbolle|frikadelle|karbonade|medisterkake|meatball/i, '<ellipse cx="50" cy="62" rx="42" ry="22" fill="#fff"/><ellipse cx="50" cy="60" rx="34" ry="16" fill="#e6ecec"/><circle cx="38" cy="53" r="12" fill="#8d5136"/><circle cx="58" cy="55" r="12" fill="#a05f41"/><circle cx="74" cy="60" r="4" fill="#6bb04f"/><circle cx="68" cy="67" r="4" fill="#6bb04f"/><circle cx="26" cy="64" r="5" fill="#f3bd4b"/>']
  ];
  function gjorBilde(n) { var s = h('span', { 'class': 'mat' }); s.innerHTML = window.FOTegn.gjor(n); return s; }
  function mat(n) { var m = MAT.filter(function (x) { return x[0].test(n || ''); })[0]; return hSvg(n ? (m ? m[1] : '<path d="M14 70a36 36 0 0 1 72 0z" fill="#8aa7ab"/><circle cx="50" cy="31" r="5" fill="#8aa7ab"/><rect x="8" y="72" width="84" height="8" rx="4" fill="#5f7f84"/><path d="M28 60a24 24 0 0 1 14-14" stroke="#d3e0e0" stroke-width="4" fill="none" stroke-linecap="round"/>') : '<circle cx="50" cy="52" r="34" fill="none" stroke="currentColor" stroke-width="4" stroke-dasharray="7 8" opacity=".45"/><path d="M50 38v28M36 52h28" stroke="currentColor" stroke-width="5" stroke-linecap="round" opacity=".7"/>'); }
  function rettbilde(m) { var f = window.OPPSKRIFT.bilde(m); if (!f) { return mat(m && m.name); } f.className = 'opfoto mat'; return f; }  // bildet fra oppskriften, ellers tegningen
  function hSvg(inn) { var s = h('span', { 'class': 'mat' }); s.innerHTML = '<svg viewBox="0 0 100 100" aria-hidden="true">' + inn + '</svg>'; return s; }
  var VAER = { sunny: 'sol', 'clear-night': 'maane', partlycloudy: 'delt', cloudy: 'sky', rainy: 'regn', pouring: 'regn', 'snowy-rainy': 'sno', snowy: 'sno', hail: 'sno', lightning: 'torden', 'lightning-rainy': 'torden', fog: 'taake' };
  function ikon(c, kl_) { var s = h('span'); s.innerHTML = '<svg class="' + (kl_ || '') + '" viewBox="0 0 24 24" fill="none" aria-hidden="true">' + (IK[VAER[c]] || IK.sky) + '</svg>'; return s.firstChild; }

  // ---------- I dag ----------
  function andel(t) { return Math.max(0, Math.min(1, (t - FRA) / (TIL - FRA))); }
  function klokketall(s, dag) { var d = new Date(s), i = iso(d); return i < dag ? 0 : i > dag ? 24 : d.getHours() + d.getMinutes() / 60; }

  function dagen(dag, erIdag) {
    var n = naa(), t = n.getHours() + n.getMinutes() / 60, din = T.middagstid(dag), i, bredde = window.innerWidth - 204, box = h('div', { 'class': 'dagen' });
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
    if (st.weather.hours.length) { box.appendChild(window.VAERET.trykk(h('div', { 'class': 'linje vaer utenstrek' }, [h('div', { 'class': 'hode' }, [h('div', null, [h('b', { text: 'Været' })])]), vaer]))); }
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
          h('span', null, [e.title, T.bil(e), h('br'), h('small', { text: kl(e.start) + '–' + kl(e.end) })])]));
      });
      var under = borte(p, dag) ? borte(p, dag) : hele.length ? hele.join(', ') : p.home === null || p.home === undefined || !erIdag ? '' : p.home ? 'Hjemme' : p.where || 'Ute';
      box.appendChild(h('div', { 'class': 'linje' }, [h('div', { 'class': 'hode' }, [
        h('div', { 'class': 'merke' + (erIdag && p.home === false || borte(p, dag) ? ' ute' : ''), style: 'background:' + p.color + ';border-color:' + p.color }),
        h('div', null, [h('b', { text: p.name }), h('small', { text: under })])]), bane]));
    });
    box.appendChild(h('div', { 'class': 'linje tall' }, [h('div', { 'class': 'hode' }), tall]));
    if (erIdag && t > FRA && t < TIL) { spor.appendChild(h('div', { 'class': 'naa', style: 'left:' + 100 * andel(t) + '%' }, [h('b', { text: 'nå' })])); }
    return box;
  }

  function dagenSmal(dag, erIdag) {
    return h('div', { 'class': 'dagen' }, st.people.map(function (p) {
      var mine = avtaler(dag).filter(function (e) { return e.people.indexOf(p.id) >= 0; });
      return h('div', { 'class': 'pers' }, [h('div', { 'class': 'merke' + (erIdag && p.home === false || borte(p, dag) ? ' ute' : ''), style: 'background:' + p.color + ';border-color:' + p.color }),
        h('div', null, [h('b', { text: p.name })].concat(mine.length ? mine.map(function (e) { return h('p', { role: 'button', tabindex: 0, onclick: function () { visAvtale(e); } }, [h('span', { text: e.all_day ? 'Hele dagen' : kl(e.start) + '–' + kl(e.end) }), e.title, T.bil(e)]); }) : [h('p', { 'class': 'svak', text: borte(p, dag) || 'Ingen avtaler' })]))]);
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
  // Posten: en konvolutt på dagene i kalenderen, og en linje den dagen den kommer. Et trykk sier at den er hentet
  function brev() { var s = h('span', { 'class': 'brev', title: 'Posten kommer' }); s.innerHTML = '<svg viewBox="0 0 28 20" aria-hidden="true"><rect x="1.500" y="1.500" width="25" height="17" rx="3" fill="#fff" stroke="#c8372d" stroke-width="2.500"/><path d="M3 4l11 8 11-8" fill="none" stroke="#c8372d" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/></svg>'; return s; }
  function posten() { return st.mail && st.mail.today ? [{ fet: 'Posten', tekst: 'kommer i dag', post: true }] : []; }
  function postHentet() { st.mail.today = false; tegn(); gjor('remember/done', { date: iso(naa()), id: 'post', done: true }, 'Posten er hentet.'); }
  function avfallRad(dag, klasse) { var r = dunkRad(dag, klasse), kommer = st.mail && st.mail.days.indexOf(dag) >= 0; if (!kommer) { return r; } if (r) { r.insertBefore(brev(), r.firstChild); return r; } return h('div', { 'class': klasse + ' barepost' }, [brev()]); }
  function dunkRad(dag, klasse) { var l = st.waste.filter(function (a) { return a.date === dag; }); return l.length ? h('div', { 'class': klasse + ' medDunk', title: dunkNavn(l) + ' hentes' }, l.map(dunk).concat([h('span', { text: dunkNavn(l) })])) : null; }
  function huset() { return (st.house || []).map(function (x) { return { fet: x.name, tekst: x.kind === 'annet' ? 'trenger noen' : 'er ferdig', hus: true }; }); }
  // Er det mange, samles de på én linje, så resten av tavla får plass
  function husetKort() { var l = huset(); return l.length > 2 ? [{ fet: l.length + ' oppdrag klare', tekst: '', hus: true }] : l; }
  // Det som er klart, nederst i kortet. Er det trangt, blir det én knapp med bildene, se passKlare
  function klare() {
    var l = st.house || [];
    return l.length ? h('button', { 'class': 'klare', onclick: function () { bytt('oppdrag'); } }, [h('b', { text: l.length + (l.length === 1 ? ' oppdrag klart' : ' oppdrag klare') }), h('span', { 'class': 'klarliste' }, l.map(function (x) { return h('span', { 'class': 'klar1' }, [gjorBilde(x.name), h('span', { text: x.name })]); }))]) : null;
  }
  function passKlare() {  // navnene vises bare når de får plass uten at noe annet må flytte seg
    var k = rot.querySelector('.klare'), lapper = rot.querySelector('.lapper'), krull = rot.querySelector('.krull'), foer;
    if (!k || mobil()) { return; }
    function hoyde() { return (lapper ? lapper.offsetHeight : 0) + (krull ? krull.scrollHeight : 0); }
    k.className = 'klare tett'; foer = hoyde(); k.className = 'klare';
    if (hoyde() > foer + 1) { k.className = 'klare tett'; }
    var boks = krull || rot.querySelector('.side');
    if (boks.scrollHeight > boks.clientHeight + 8) { k.className = 'klare tett oppe'; }  // den skal synes uten å bla
  }
  function info(b) {  // dunker, beskjeder og nedtelling, med bildet i samme kolonne som huskelista
    var p = b.m && st.people.filter(function (x) { return x.name === b.m.who; })[0];
    return h(b.m || b.post ? 'button' : 'p', { 'class': 'info' + (b.ekstra ? ' ekstra' : ''), onclick: function () { if (b.m) { visBeskjed(b.m); } else if (b.post) { postHentet(); } } }, [h('span', { 'class': 'infobilde' }, b.post ? [brev()] : b.dunker ? b.dunker.slice(0, 2).map(dunk) : b.dager !== undefined ? [h('span', { 'class': 'dagtall', text: b.dager ? String(b.dager) : '🎉' })] : p ? [hode(p)] : [h('span', { 'class': 'hodet alle', 'aria-hidden': 'true', text: '!' })]), h('span', null, [h('b', { text: b.fet }), ' ' + b.tekst])]);
  }
  function hentesVis() { return hentes().filter(function (x) { return x.idag || !window.MORGEN.vises(); }); }  // om kvelden står morgendagens dunker i I morgen-kortet
  function infoer(ned) { return posten().concat(hentesVis()).concat(st.messages.map(somInfo)).concat(!ned ? [] : gleder().map(function (x, i) { return { fet: x.name, tekst: omDager(x.days), dager: x.days, ekstra: x !== ned, forst: !i }; })); }
  // Barn med to hjem: hva som står i stedet for «Hjemme» når de ikke er her
  function borte(p, dag) {
    if (!p.away || p.away[dag] === undefined) { return ''; }
    var b = p.away[dag], n = b && Math.round((fraIso(b) - fraIso(iso(naa()))) / 864e5);
    return !b ? 'Ikke her' : n === 0 ? 'Kommer i dag' : n === 1 ? 'Kommer i morgen' : n < 7 ? 'Kommer ' + DAGER[fraIso(b).getDay()] : 'Kommer ' + datoTekst(b);
  }
  function omDager(n) { return n === 0 ? 'i dag!' : n === 1 ? 'i morgen' : 'om ' + n + ' dager'; }
  // Det familien selv har lagt inn, går foran feriene. Er det plass til bare én, er det den nærmeste av dem
  function viktigst() { return st.countdowns.filter(function (c) { return !c.free; })[0] || st.countdowns[0]; }
  function gleder() { var e = st.countdowns.filter(function (c) { return !c.free; }).slice(0, 3), f = st.countdowns.filter(function (c) { return c.free; }).slice(0, e.length > 1 ? 1 : 2 - e.length); return e.concat(f).sort(function (a, b) { return a.days - b.days; }); }
  function passGleder() {  // det som ikke får plass, tas bort igjen: overskriften først, så feriene og det som er lengst fram
    var boks = rot.querySelector('.krull') || rot.querySelector('.side'), l = [].slice.call(rot.querySelectorAll('.info.ekstra')), o = rot.querySelector('.gledeover'); if (o) { l.push(o); }
    while (l.length && boks.scrollHeight > boks.clientHeight + 4) { o = l.pop(); o.parentNode.removeChild(o); }
  }
  // En tavle på veggen skal få plass uten å bla. Først flyttes beskjeder til det store kortet i Huset hvis det er ledig der, så blir radene litt tettere
  var trangt = 0;
  function passSiden() {
    var side = rot.querySelector('.side'), kort = side.querySelector('.lapp.bred'), husk = side.querySelector('.huskelapp'), under = null, l, x;
    function full() { return side.scrollHeight > side.clientHeight + 4; }
    side.className += ' skjulrull'; var boks = side.querySelector('.krull');
    // Er det trangt om kvelden, står det som skal huskes, bare inne i I morgen-kortet
    if (side.querySelector('.medklar') && (full() || boks && boks.scrollHeight > boks.clientHeight + 4)) { side.className += ' sammen'; }
    if (kort && husk && window.innerWidth > 960) {
      l = [].slice.call(husk.querySelectorAll('.info:not(.ekstra)'));
      if (full()) { passGleder(); }
      while (l.length && full()) {
        x = l.pop();
        if (!under) { under = h('div', { 'class': 'ellers' }); kort.appendChild(under); }
        under.insertBefore(x, under.firstChild);
        if (under.getBoundingClientRect().bottom > side.getBoundingClientRect().bottom - 14) { husk.insertBefore(x, husk.querySelector('.klare')); break; }
      }
      if (under && !under.firstChild) { kort.removeChild(under); }
    }
    passGleder(); passKlare();
    if (full()) { side.className += ' trang'; passKlare(); }
    if (full() && kort && !trangt && window.innerWidth > 960) { trangt = side.scrollHeight - side.clientHeight; tegn(); trangt = 0; return true; }  // til slutt blir huset litt lavere
    return false;
  }
  function somInfo(x) { return { fet: x.who ? x.who + ':' : '', tekst: x.text, m: x }; }
  function beskjed(b, klasse) { var trykk = b.m || b.hus || b.post; return h(trykk ? 'button' : 'p', { onclick: b.m ? function () { visBeskjed(b.m); } : b.post ? postHentet : b.hus ? function () { bytt('oppdrag'); } : function () {},  'class': (klasse || '') + (b.dunker ? ' medDunk' : '') + (trykk ? ' trykkbar' : '') + (b.hus ? ' hus1' : '') + (b.post ? ' medpost' : '') }, (b.post ? [brev()] : (b.dunker || []).map(dunk)).concat([h('span', null, [h('b', { text: b.fet }), ' ' + b.tekst])])); }

  function idagSide() {
    var n = naa(), sent = n.getHours() >= 20, imorgen = dagvalg === null ? sent : dagvalg, d = pluss(n, imorgen ? 1 : 0), dag = iso(d);
    var w = st.weather.now, mid = middagEtter(dag), husk = st.pack[dag] || [], ned = viktigst();
    var avfall = posten().concat(hentesVis());
    // Etter middag er det sekken til i morgen som teller
    var huskI = !imorgen && n.getHours() >= 15 ? iso(pluss(n, 1)) : dag;
    husk = st.pack[huskI] || [];
    return h('div', { 'class': 'side' + (st.stops.length ? ' medbuss' : '') }, [
      h('div', { 'class': 'topp' }, [
        h('div', { 'class': 'bunnjust' }, [h('div', { 'class': 'klokke', id: 'klokke', raa: S.klokka(n) }),
          h('div', { 'class': 'dato' }, [h('span', { text: stor(DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + MND[n.getMonth()] }), h('span', { 'class': 'ukenr', text: 'Uke ' + ukenr(n) }), h('small', { 'class': 'lrad' }, [window.VAERET.trykk(w ? h('span', { 'class': 'lvaer' }, [ikon(w.condition), h('span', { text: Math.round(w.temperature) + '° ute' })]) : null), ned ? h('span', { text: ned.name + ' ' + omDager(ned.days) }) : null])])]),
        h('div', { 'class': 'oppvalg' }, [window.PLAN.knapp(), h('div', { 'class': 'bytt' }, [['I dag', false], ['I morgen', true]].map(function (v) { return h('button', { 'class': v[1] === imorgen ? 'paa' : '', onclick: function () { dagvalg = v[1]; tegn(); }, text: v[0] }); }))])
      ]),
      mobil() ? dagenSmal(dag, !imorgen) : dagen(dag, !imorgen),
      bussrad(mobil() ? 2 : 3),
      h('div', { 'class': 'under' }, [
        h('div', null, [h('div', { 'class': 'ov', text: 'Middag ' + (imorgen ? 'i morgen' : 'i dag') + ' kl. ' + middagTid(dag) }),
          mid ? h('div', { 'class': 'stor', text: mid.name }) : h('button', { 'class': 'lenke', onclick: function () { velgMiddag(dag); }, text: 'Velg middag' }), mid && mid.cook ? h('div', { 'class': 'svak', text: mid.cook + ' lager' }) : null, startTid(dag) ? h('div', { 'class': 'mstart', text: startTid(dag) }) : null]),
        h('div', null, [huskeTopp({ imorgen: imorgen, dag: dag })].concat(huskeRader({ imorgen: imorgen, dag: dag }))),
        h('div', null, [h('div', { 'class': 'ov', text: 'Beskjeder' }), ].concat(husetKort().map(function (a) { return beskjed(a, 'husk'); })).concat(avfall.map(function (a) { return beskjed(a, 'husk'); })).concat(st.messages.map(function (m) { return beskjed({ fet: m.who ? m.who + ':' : '', tekst: m.text, m: m }, 'husk'); })).concat(avfall.length || st.messages.length || huset().length ? [] : [h('div', { 'class': 'svak', text: 'Ingen beskjeder' })]))
      ])
    ]);
  }

  // ---------- Kalender ----------
  function kalenderSide() {
    var start = pluss(mandag(naa()), uke * 7), i, dager = [], idag = iso(naa());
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
            h('button', { 'class': 'post', style: 'background-image:' + striper(e.people), onclick: function (x) { x.stopPropagation(); visAvtale(e); } }, [e.title, T.bil(e), h('small', { text: kl(e.start) + (e.people.length ? ' ' + navn(e.people) : '') })]);
        })).concat([h('button', { 'class': 'pluss', 'aria-label': 'Ny avtale ' + DAGER[d.getDay()], onclick: (function (x) { return function () { nyAvtale(x); }; })(dag), text: '+' })]))]));
    }
    var slutt = pluss(start, 6);
    return h('div', { 'class': 'side' }, [
      h('div', { 'class': 'topp ktopp lkal' }, [h('div', null, [h('h1', { 'class': 'tittel', text: 'Uke ' + ukenr(start) }), h('div', { 'class': 'svak', text: start.getDate() + '. ' + (start.getMonth() !== slutt.getMonth() ? MND[start.getMonth()] + ' ' : '') + 'til ' + slutt.getDate() + '. ' + MND[slutt.getMonth()] })]),
        h('div', { 'class': 'hvem' }, st.people.map(function (p) { return h('button', { 'class': skjul[p.id] ? 'av' : '', 'aria-pressed': skjul[p.id] ? 'false' : 'true', onclick: function () { skjul[p.id] = !skjul[p.id]; tegn(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); })),
        T.ukevalg()]),
      h('div', { 'class': 'uke' }, dager)
    ]);
  }

  // ---------- Middag ----------
  // Har middagen en oppskrift, er det den man vil se. Derfra kan middagen byttes
  function velgMiddag(dag) { var m = st.dinners[dag]; if (m && window.OPPSKRIFT.har(m.dish)) { window.OPPSKRIFT.vis(m.dish, dag); } else { byttMiddag(dag); } }
  // En middag fra Mealie kan ikke endres her, bare tiden og hvem som lager maten. Dager uten velges på tavla
  function mealieDag(m, dag) { if (window.OPPSKRIFT.har(m.dish)) { window.OPPSKRIFT.vis(m.dish, dag); } else { tidArk(dag); } }
  function byttesDer(m) { return h('span', { 'class': 'svak byttes' }, [h('span', { text: 'Middagen byttes i Mealie.' }), m && m.own ? h('span', { text: 'Dere hadde valgt ' + m.own + ' selv.' }) : null]); }
  function egneRetter() { return st.dishes.filter(function (r) { return !r.mealie; }); }
  function mealieNaar() { var d = st.mealie.at && new Date(st.mealie.at); return !d ? '' : (iso(d) === iso(naa()) ? '' : d.getDate() + '. ' + MND[d.getMonth()] + ' ') + 'kl. ' + to(d.getHours()) + ':' + to(d.getMinutes()); }
  function mealieMerke() {
    var x = st.mealie, borte = x && !x.ok;
    return x ? h('p', { 'class': 'framealie' + (borte ? ' borte' : ''), role: borte ? 'status' : null }, [fikon('middag'), h('span', { text: !borte ? 'Planen hentes fra Mealie' : x.at ? 'Får ikke kontakt med Mealie. Viser planen fra ' + mealieNaar() : 'Får ikke kontakt med Mealie.' })]) : null;
  }
  function middagTopp(tittel) {
    var borte = st.mealie && !st.mealie.ok;  // beskjeden får sin egen linje, så den ikke klemmes mellom tittelen og knappene
    return h('div', { 'class': 'topp middagtopp' }, [h('div', { 'class': 'mtopp' }, [h('h1', { 'class': 'tittel', text: tittel }), borte ? null : mealieMerke()]), borte ? mealieMerke() : null,
      h('div', { 'class': 'rad' }, [hentKnapp(), h('button', { 'class': 'knapp', onclick: visRetter, text: 'Rettene våre' }), h('button', { 'class': 'knapp sterk', onclick: varerTilLista, text: 'Legg varene på handlelista' })])]);
  }
  function hentKnapp() { return h('button', { 'class': 'knapp', onclick: function () { window.OPPSKRIFT.hent(null); }, text: 'Hent oppskrift' }); }
  function middagTid(dag) { return st.dinner_at[dag] || st.dinner_days[(fraIso(dag).getDay() + 6) % 7] || st.dinner_time || '17:00'; }
  function annenTid(dag) { var t = middagTid(dag); return t === (st.dinner_time || '17:00') ? '' : 'kl. ' + t; }  // bare når den avviker
  function byttMiddag(dag) { var m = st.dinners[dag] || {}; if (m.mealie) { mealieDag(m, dag); return; } ark = { type: 'middag', dag: dag, navn: m.name || '', kokk: m.cook || '', varer: null }; tidFra(ark, dag); tegn(); }
  function tidFra(a, dag) { a.tid = a.tid0 = middagTid(dag); a.fast = a.fast0 = !st.dinner_at[dag] && !!st.dinner_days[(fraIso(dag).getDay() + 6) % 7]; }
  function klokkaPluss(t, min) { var p = t.split(':'), m = +p[0] * 60 + +p[1] + min; return m < 0 || m >= 1440 ? null : to(Math.floor(m / 60)) + ':' + to(m % 60); }
  // Når spiser dere? Vanlig tid, noen andre å trykke på, og dagens avtaler, så man ser hva som kommer i veien
  function tidvalg(a, dag, mal) {
    var vanlig = st.dinner_time || '17:00', l = [-60, -30, 0, 30, 60, 90, 120].map(function (x) { return klokkaPluss(vanlig, x); }).filter(Boolean), felt = h('input', { type: 'time', 'class': 'liten', value: a.tid, 'aria-label': 'Annen tid' });
    if (l.indexOf(a.tid) < 0) { l.push(a.tid); l.sort(); }
    felt.addEventListener('change', function () { if (felt.value) { a.tid = felt.value.slice(0, 5); mal(); } });
    function timer(t) { var x = t.split(':'); return +x[0] + x[1] / 60; }
    var opptatt = avtaler(dag).filter(function (e) { return !e.all_day; }).map(function (e) { var x = new Date(e.start), y = new Date(e.end), f = iso(x) < dag ? 0 : x.getHours() + x.getMinutes() / 60, t = iso(y) > dag ? 24 : y.getHours() + y.getMinutes() / 60; return { e: e, fra: f, til: t }; });
    var folk = st.people.filter(function (q) { return !q.supper || q.supper.indexOf(dag) < 0; });  // de som er her den dagen
    function opptatte(t) { var x = timer(t); return folk.filter(function (q) { return opptatt.some(function (o) { return o.e.people.indexOf(q.id) >= 0 && o.fra < x + .5 && o.til > x; }); }); }  // en halvtime til å spise
    var hvem = opptatte(a.tid), midt = timer(a.tid), A = Math.floor(Math.min(timer(l[0]), midt)), B = Math.min(24, Math.ceil(Math.max(timer(l[l.length - 1]), midt) + 2)), i;
    function sted(x) { return 100 * (Math.max(A, Math.min(B, x)) - A) / (B - A); }
    function linja(q) {
      var mine = opptatt.filter(function (o) { return o.e.people.indexOf(q.id) >= 0 && o.fra < B && o.til > A; });
      return h('div', { 'class': 'trad' }, [hode(q), h('div', { 'class': 'tspor' }, mine.map(function (o) { return h('span', { 'class': 'tavt', title: o.e.title, style: 'left:' + sted(o.fra) + '%;width:' + (sted(o.til) - sted(o.fra)) + '%;background:' + q.color }, [h('b', { raa: o.e.title }), h('small', { raa: kl(o.e.start) + '–' + kl(o.e.end) })]); }))]);
    }
    var skala = []; for (i = A; i <= B; i += 1) { skala.push(h('i', { style: 'left:' + sted(i) + '%', raa: to(i % 24) })); }
    return h('div', { 'class': 'tidvalg' }, [h('p', { 'class': 'ledetekst', text: 'Når spiser dere?' }),
      h('div', { 'class': 'valg' }, l.map(function (x) { var b = opptatte(x); return h('button', { 'class': 'tknapp' + (a.tid === x ? ' paa' : ''), 'aria-pressed': String(a.tid === x), onclick: function () { a.tid = x; mal(); } }, [h('b', { raa: x }), h('span', { 'class': 'tborte' }, b.length ? b.slice(0, 4).map(hode) : [h('small', { text: 'Alle kan' })])]); }).concat([h('label', { 'class': 'tannen' }, [h('small', { text: 'Annen tid' }), felt])])),
      h('div', { 'class': 'tlinje' }, [h('div', { 'class': 'trad tskala' }, [h('span', { 'class': 'hodet' }), h('div', { 'class': 'tspor' }, skala)])].concat(folk.map(linja)).concat([h('div', { 'class': 'trad tmat' }, [h('span', { 'class': 'hodet' }), h('div', { 'class': 'tspor' }, [h('span', { 'class': 'tmiddag', style: 'left:' + sted(midt) + '%;width:' + (sted(midt + .5) - sted(midt)) + '%' })])])])),
      h('p', { 'class': 'tsvar' + (hvem.length ? ' noen' : '') }, [h('b', { text: 'Kl. ' + a.tid + ':' }), ' ', h('span', { text: !hvem.length ? 'Alle kan være med.' : hvem.length === folk.length ? 'Ingen kan være med.' : hvem.length === 1 ? hvem[0].name + ' er opptatt.' : ogListe(hvem.map(function (q) { return q.name; })) + ' er opptatt.' }), a.tid === vanlig ? h('span', { 'class': 'svak', text: ' Vanlig tid' }) : null]),
      a.tid !== vanlig ? h('button', { 'class': 'bryter' + (a.fast ? ' paa' : ''), role: 'switch', 'aria-checked': String(!!a.fast), onclick: function () { a.fast = !a.fast; mal(); } }, [h('span', { text: 'Samme tid hver ' + DAGER[fraIso(dag).getDay()] }), h('i')]) : null]);
  }
  function minutter(m) { var r = m && st.dishes.filter(function (x) { return x.id === m.dish; })[0]; return (r && r.minutes) || 0; }
  function startTid(dag) { var m = st.dinners[dag], n = minutter(m), t = n && klokkaPluss(middagTid(dag), -n), k = naa(); return !t || dag < iso(k) || dag === iso(k) && to(k.getHours()) + ':' + to(k.getMinutes()) > middagTid(dag) ? '' : 'Start kl. ' + t; }
  // Hvor lang tid tar maten? Huskes på retten, og gir når man må begynne
  function lagetid(a, mal) {
    var t = a.min && klokkaPluss(a.tid, -a.min), v = t && st.cook_on && klokkaPluss(t, -st.cook_lead);
    function sett(n) { return function () { a.min = Math.max(0, Math.min(720, n)); mal(); }; }
    return h('div', { 'class': 'lagetid' }, [h('p', { 'class': 'ledetekst', text: 'Hvor lang tid tar det å lage maten?' }), h('div', { 'class': 'opantall' }, [h('button', { 'class': 'rund', disabled: !a.min, 'aria-label': 'Kortere', onclick: sett(a.min - (a.min > 90 ? 15 : 5)), text: '−' }), h('b', { text: a.min ? a.min + ' min' : 'Ikke satt' }), h('button', { 'class': 'rund', 'aria-label': 'Lengre', onclick: sett(a.min ? a.min + (a.min >= 90 ? 15 : 5) : 30), text: '+' }),
      t ? h('span', { 'class': 'lstart' }, [h('b', { text: 'Start kl. ' + t }), v ? h('small', { text: 'Varsel kl. ' + v }) : null]) : null])]);
  }
  function kokkvalg(a, mal) { return h('div', { 'class': 'valg' }, st.people.map(function (p) { return h('button', { 'class': a.kokk === p.name ? 'paa' : '', 'aria-pressed': String(a.kokk === p.name), onclick: function () { a.kokk = a.kokk === p.name ? '' : p.name; mal(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); })); }
  function lagreTid(a, dag, tekst) {
    if (a.tid === a.tid0 && a.fast === a.fast0) { return; }
    var uk = (fraIso(dag).getDay() + 6) % 7, vanlig = st.dinner_time || '17:00'; delete st.dinner_at[dag]; delete st.dinner_days[uk];
    if (a.tid !== vanlig) { if (a.fast) { st.dinner_days[uk] = a.tid; } else { st.dinner_at[dag] = a.tid; } }
    gjor('dinner/time', { date: dag, at: a.tid, weekly: !!a.fast }, tekst || null);
  }
  function tidArk(dag) {
    var m = st.dinners[dag], a = { min: minutter(m), kokk: (m && m.cook) || '' }, foer = a.min, kokk = a.kokk, d = fraIso(dag), fra = m && m.mealie; tidFra(a, dag);
    T.visArk(function () { return bakgrunn([h('h2', { 'class': 'stor', text: 'Middag ' + DAGER[d.getDay()] + ' ' + d.getDate() + '. ' + MND[d.getMonth()] }),
      fra ? h('p', { 'class': 'mealiemat' }, [h('b', { raa: m.name }), m.note ? h('span', { raa: m.note }) : null, byttesDer(m)]) : null, tidvalg(a, dag, tegn), m ? lagetid(a, tegn) : null, fra ? h('p', { 'class': 'ledetekst', text: 'Hvem lager?' }) : null, fra ? kokkvalg(a, tegn) : null, h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { lukk(); lagreTid(a, dag, 'Tiden er endret.'); if (fra && a.kokk !== kokk) { m.cook = a.kokk || null; tegn(); gjor('dinner/cook', { date: dag, cook: a.kokk }, 'Lagret.'); } if (m && a.min !== foer) { st.dishes.forEach(function (r) { if (r.id === m.dish) { r.minutes = a.min; } }); tegn(); gjor('dish/minutes', { id: m.dish, minutes: a.min }, 'Tiden er endret.'); } }, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' })])]); });
  }
  function varerTilLista() {
    gjor('shop/dinners', { from: iso(naa()), days: 8 }, function (j) { return j.added ? j.added + (j.added === 1 ? ' vare' : ' varer') + ' lagt på handlelista.' : 'Alt til middagene står alt på handlelista.'; });
  }
  function middagSide() {
    var start = pluss(naa(), 0), i, rader = [];
    for (i = 0; i < 8; i += 1) {
      (function (d) {
        var dag = iso(d), m = st.dinners[dag];
        rader.push(h('button', { 'class': 'rett' + (i === 0 ? ' idag' : ''), onclick: function () { velgMiddag(dag); } }, [
          h('span', { 'class': 'd', text: i === 0 ? 'I dag' : i === 1 ? 'I morgen' : stor(DAGER[d.getDay()]) }), D.ikoner ? rettbilde(m) : null, h('span', { 'class': 'rnavn' }, [h('span', { 'class': 'n' + (m ? '' : ' tom'), text: m ? m.name : 'Velg middag' }), annenTid(dag) ? h('span', { 'class': 'c mtid', text: annenTid(dag) }) : null, h('span', { 'class': 'c', text: m && m.cook ? m.cook + ' lager' : '' })])]));
      })(pluss(start, i));
    }
    return h('div', { 'class': 'side' }, [
      middagTopp('Middag'),
      h('div', { 'class': 'meny' }, rader)
    ]);
  }
  function rett(navn) { var n = navn.trim().toLowerCase(); return egneRetter().filter(function (r) { return r.name.toLowerCase() === n; })[0]; }
  function middagArk() {
    var a = ark, d = a.dag ? fraIso(a.dag) : null, felt = h('div'), feilen = h('p', { 'class': 'feiltekst', role: 'alert' });
    var inp = h('input', { type: 'text', maxlength: 500, placeholder: d ? 'Skriv en rett, eller lim inn en lenke' : 'Skriv hva retten heter', 'aria-label': 'Rett' });
    var ERLENKE = /^\s*https?:\/\/\S+\.\S+/, lengde = a.navn.length;
    function hentOppskrift(t) { window.OPPSKRIFT.hent(a.dag, a.rett ? a.rett.id : null, t); }
    inp.value = a.navn;
    var mal = stille(function () {
      var kjent = a.rett || rett(a.navn), sok = a.navn.trim().toLowerCase(), treff = egneRetter().filter(function (r) { return !sok || kjent || r.name.toLowerCase().indexOf(sok) >= 0; });
      felt.innerHTML = '';
      if (d && sok && !kjent) { felt.appendChild(h('p', { 'class': 'nyrett' }, [h('b', { text: 'Ny rett. ' }), 'Den huskes til neste gang.'])); }
      if (d && treff.length) { felt.appendChild(h('div', { 'class': 'valg' }, treff.slice().sort(function (x, y) { return (y.recipe ? 1 : 0) - (x.recipe ? 1 : 0); }).map(function (r) { return h('button', { 'class': (kjent === r ? 'paa' : '') + (r.recipe ? ' medbilde' : ''), onclick: function () { a.navn = inp.value = r.name; a.varer = null; mal(); } }, [r.recipe && r.recipe.photo ? window.OPPSKRIFT.foto(r.id, r.recipe.photo) : null, h('span', { raa: r.name })]); }))); }
      felt.appendChild(kjent && kjent.recipe ? h('button', { 'class': 'lenke', onclick: function () { window.OPPSKRIFT.vis(kjent.id, (st.dinners[a.dag] || {}).dish === kjent.id ? a.dag : null); }, text: 'Se oppskriften' }) : h('span'));
      if (d) {
        felt.appendChild(tidvalg(a, a.dag, mal)); var rn = kjent ? kjent.id : sok ? 'ny' : ''; if (a.minFor !== rn) { a.minFor = rn; a.min = kjent ? kjent.minutes || 0 : 0; a.min0 = a.min; }
        if (rn) { felt.appendChild(lagetid(a, mal)); } felt.appendChild(h('span'));
        felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvem lager?' }));
        felt.appendChild(kokkvalg(a, mal));
      }
      felt.appendChild(rettVarer(a, kjent));
    });
    a.mal = mal;
    // Skrives det et nytt navn, skal ikke varene fra den forrige retten bli med
    inp.addEventListener('input', function () { var limt = inp.value.length - lengde > 8; lengde = inp.value.length; if (limt && ERLENKE.test(inp.value)) { hentOppskrift(inp.value.trim()); return; } a.navn = inp.value; feilen.textContent = ''; mal(); });
    function lagre() {
      if (ERLENKE.test(a.navn)) { hentOppskrift(a.navn.trim()); return; }
      if (d && !a.navn.trim() && !st.dinners[a.dag] && (a.tid !== a.tid0 || a.fast !== a.fast0)) { ark = null; tegn(); lagreTid(a, a.dag, 'Tiden er endret.'); return; }  // bare tiden, retten kommer senere
      if (!a.navn.trim()) { feilen.textContent = t_('Skriv hva retten heter.'); inp.focus(); return; }
      var varer = a.varer;
      if ((a.nyvare || '').trim()) { var k = a.rett || rett(a.navn); varer = (varer || (k ? k.items : [])).concat(splitt(a.nyvare).map(function (x) { return x.trim(); }).filter(Boolean)); }
      if (d) { var gammel = (st.dinners[a.dag] || {}).name; ark = null; lagreTid(a, a.dag); gjor('dinner', { date: a.dag, name: a.navn, cook: a.kokk, items: varer, minutes: a.min !== a.min0 ? a.min : null }, function (j) { ryddVarer([gammel], (j.dinners[a.dag] || {}).name); return ''; }, a); }
      else { ark = { type: 'retter' }; gjor('dish', { id: a.rett ? a.rett.id : null, name: a.navn, items: varer === null ? (a.rett ? a.rett.items : []) : varer }, null, a); }
    }
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { lagre(); } });
    mal();
    return bakgrunn([h('h2', { 'class': 'stor', text: d ? 'Middag ' + DAGER[d.getDay()] + ' ' + d.getDate() + '. ' + MND[d.getMonth()] : a.rett ? 'Endre rett' : 'Ny rett' }), h('div', { 'class': 'felt' }, [inp]), feilen, a.rett && a.rett.recipe ? null : h('button', { 'class': 'opphent', onclick: function () { hentOppskrift(); } }, [h('b', { text: 'Hent oppskrift fra Matprat eller en annen side' }), h('span', { text: d ? 'Den blir middagen denne dagen, og huskes til neste gang.' : 'Ingredienser og framgangsmåte kommer med.' })]), felt,
      h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: d ? lukk : visRetter, text: 'Avbryt' }),
        d && st.dinners[a.dag] ? h('button', { 'class': 'knapp', onclick: function () { fjernMiddag(a.dag); }, text: 'Fjern middagen' }) : null,
        a.rett ? h('button', { 'class': 'knapp', onclick: function () { ark = { type: 'retter' }; gjor('dish/delete', { id: a.rett.id }); }, text: 'Slett retten' }) : null])]);
  }
  function fjernMiddag(dag) { var m = st.dinners[dag]; ark = null; delete st.dinners[dag]; tegn(); gjor('dinner', { date: dag, name: '' }, function () { ryddVarer([m && m.name]); return 'Middagen er tatt bort.'; }); }
  function visRetter() { ark = { type: 'retter' }; tegn(); }
  function endreRett(r) { ark = { type: 'middag', dag: null, rett: r || null, navn: r ? r.name : '', kokk: '', varer: null }; tegn(); if (!r) { fokus(); } }
  function retterArk() {
    return bakgrunn([h('h2', { 'class': 'stor', text: 'Rettene våre' }), h('div', { 'class': 'retter' }, egneRetter().map(function (r) {
      return h('button', { onclick: function () { if (r.recipe) { window.OPPSKRIFT.vis(r.id); } else { endreRett(r); } } }, [h('b', { text: r.name }), r.recipe ? h('i', { 'class': 'opmerke', text: 'Oppskrift' }) : null, h('span', { text: brok(r.items.join(', ')) || 'Ingen varer' })]);
    })), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { endreRett(null); }, text: 'Ny rett' }), hentKnapp(), h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])]);
  }
  function arket() { return ark.lag ? ark.lag() : ark.type === 'avtale' ? avtaleArk() : ark.type === 'vis' ? visArk() : ark.type === 'vare' ? vareArk() : ark.type === 'avdelinger' ? avdelingArk() : ark.type === 'husk' ? huskArk() : ark.type === 'beskjed' ? beskjedArk() : ark.type === 'huskeliste' ? huskelisteArk() : ark.type === 'retter' ? retterArk() : middagArk(); }

  // ---------- Handleliste ----------
  var VARER = null, forslagEl = null;
  function hentVarer() { if (VARER) { return; } VARER = []; call('varer').then(function (j) { VARER = j; if (!skriver()) { tegn(); } }, function () { VARER = null; }); }
  function ent(n, en, flere) { return n + ' ' + (n === 1 ? en : flere); }
  // «2 l melk» er melk, 2 l. Samme regel som i Home Assistant
  var ENHET = 'potter?|kg|hg|g|l|dl|cl|ml|stk|pk|pakker?|poser?|bokser?|flasker?|glass|bunt|kartonger?|brett|packs?|bags?|cans?|tins?|bottles?|box|boxes|jars?|lbs?|oz|pcs|bunch|loaf|loaves|cartons?';
  function delt(t) {
    t = t.replace(/\s+/g, ' ').trim();
    var m = new RegExp('^(\\d+(?:[.,]\\d+)?)\\s*(?:x\\s+)?(?:(' + ENHET + ')\\.?(?=\\s))?\\s+(.+)$', 'i').exec(t), b;
    if (m) { return { navn: stor(m[3]), mengde: m[1] + (m[2] ? ' ' + m[2] : '') }; }
    b = new RegExp('^(.*[^\\d\\s(].*?)\\s+(?:x\\s*)?\\(?(\\d+(?:[.,]\\d+)?)\\s*(' + ENHET + ')?\\)?$', 'i').exec(t);
    return b ? { navn: stor(b[1]), mengde: b[2] + (b[3] ? ' ' + b[3] : '') } : { navn: stor(t), mengde: '' };
  }
  // «0,25 potte» vises som «¼ potte» i retten, og blir én potte på handlelista
  var DELER = /(\d+)[.,](25|33|5|67|75)(?!\d)(?!\s*(?:kg|hg|g|l|dl|cl|ml|oz|lbs?)(?![a-zæøå]))/gi;
  function brok(t) { return t.replace(DELER, function (x, a, b) { return (a === '0' ? '' : a + ' ') + { 25: '¼', 33: '⅓', 5: '½', 67: '⅔', 75: '¾' }[b]; }); }
  function splitt(t) { return t.replace(/(\d),(?=\d)/g, '$1.').split(','); }  // kommaet i «1,5 l melk» skiller ikke to varer
  function hele(t) { return t.replace(DELER, function (x, a) { return String(+a + 1); }); }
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
      st.shopping.push({ id: '', ny: true, name: d.navn, amount: hele(d.mengde), done: false, section: k ? k.section : 'annet', icon: bildeTil(d.navn), 'for': til ? [til] : [] });
    });
  }
  // En middag er byttet eller tatt bort. Står varene til den på handlelista, kan de bli med ut. Ingenting tas uten at noen har valgt det
  function ryddVarer(retter, ny) {
    retter = retter.filter(function (r, i) { return r && r !== ny && retter.indexOf(r) === i && st.shopping.some(function (v) { return !v.done && v['for'].indexOf(r) >= 0; }); });
    if (!retter.length) { return; }
    var foer = ark;
    call('shop/left', { dishes: retter }).then(function (j) {
      var rader = j.added || [], r = ny && rett(ny), med = false, mangler = r ? r.items.filter(function (t) { return !paaLista(delt(t).navn); }) : [];
      if (ark !== foer || !rader.some(function (x) { return x.chosen; })) { return; }
      function valgte() { return rader.filter(function (x) { return x.chosen; }); }
      function ferdig() {
        var v = valgte(), ut = v.filter(function (x) { return x.to === null; }); lukk();
        ut.forEach(function (x) { fjernVare(x.id); }); v.forEach(function (x) { st.shopping.forEach(function (s) { if (s.id === x.id) { s.amount = x.to; } }); }); if (med) { visNye(mangler, ny); } tegn();
        gjor('shop/release', { dishes: retter, ids: v.map(function (x) { return x.id; }) }, med ? null : 'Handlelista er rettet.');
        if (med) { gjor('shop/add', { items: r.items, 'for': ny, fill: true }, 'Handlelista er rettet.'); }
      }
      T.visArk(function () {
        var n = valgte().length;
        return bakgrunn([h('h2', { 'class': 'stor', text: 'Skal varene bort fra handlelista også?' }), h('p', { 'class': 'svak', text: retter.length === 1 ? 'De ble lagt dit til ' + retter[0] + '.' : 'De ble lagt dit til ' + ogListe(retter) + '.' }),
          h('div', { 'class': 'rydd' }, rader.map(function (x) {
            var hvorfor = x.others.length ? 'Trengs også til ' + ogListe(x.others) : x.own ? 'Sto på lista fra før' : '';
            return h('button', { 'class': 'ryddrad' + (x.chosen ? ' gjort' + (x.to === null ? ' ut' : '') : ''), role: 'checkbox', 'aria-checked': String(x.chosen), onclick: function () { x.chosen = !x.chosen; tegn(); } }, [h('span', { 'class': 'vbilde', 'aria-hidden': 'true', text: x.icon }),
              h('span', { 'class': 'vnavn' }, [h('b', { text: x.name }), hvorfor ? h('small', { text: hvorfor }) : null]), x.amount || x.to ? h('span', { 'class': 'vmengde', text: x.to !== null && x.chosen ? (x.amount || '1') + ' → ' + (x.to || '1') : x.amount }) : null, h('i', { 'class': 'hake', 'aria-hidden': 'true' })]);
          })),
          mangler.length ? h('button', { 'class': 'bryter' + (med ? ' paa' : ''), role: 'switch', 'aria-checked': String(med), onclick: function () { med = !med; tegn(); } }, [h('span', { text: 'Legg varene til ' + ny + ' på lista' }), h('i')]) : null,
          h('div', { 'class': 'rad fast' }, [h('button', { 'class': 'knapp sterk', disabled: !n && !med, onclick: ferdig, text: !n || valgte().some(function (x) { return x.to !== null; }) ? 'Rett handlelista' : n === 1 ? 'Ta bort 1 vare' : 'Ta bort ' + n + ' varer' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'La alt stå' })])]);
      });
    }, function () {});
  }
  function fjernVare(id) { st.shopping = st.shopping.filter(function (x) { return x.id !== id; }); }
  function chip(v) { return h('button', { 'class': 'vchip', onclick: function () { visNye([v.name]); st.often = st.often.filter(function (x) { return x.name !== v.name; }); tegn(); gjor('shop/add', { name: v.name }); } }, [h('span', { 'aria-hidden': 'true', text: v.icon }), v.name]); }

  function fokusVare() { var i = rot.querySelector('.skriv input'); if (i && !mobil()) { i.focus(); } }
  // Hver avdeling havner i den korteste spalten, så hele bredden brukes og rekkefølgen i butikken holder seg fra venstre
  function spalter(l) {
    var w = window.innerWidth, k = [], i; for (i = Math.min(l.length, w <= 760 ? 1 : w <= 960 ? 2 : w < 1500 ? 3 : 4); i > 0; i -= 1) { k.push({ n: 0, el: h('div', { 'class': 'aspalte' }) }); }
    l.forEach(function (x) { var s = k.reduce(function (a, b) { return b.n < a.n ? b : a; }); s.el.appendChild(x.el); s.n += x.n + 1.1; });
    return h('div', { 'class': 'avdelinger' }, k.map(function (x) { return x.el; }));
  }
  // ---------- det som krever PIN utenfor Foreldre ----------
  var pinTast = null;
  function pinArk(tittel, tekst, gjorTekst, ferdig) {
    var kode = '', feil = '', travelt = false;
    function send() { travelt = true; tegn(); call('pin', { pin: kode }).then(function (j) { ferdig(j.token); }, function (e) { travelt = false; kode = ''; feil = nettfeil(e) ? 'Får ikke kontakt. Prøv igjen.' : e.message; tegn(); }); }
    pinTast = function (x) { if (travelt || !ark || !ark.pin) { return; } if (x === 'ok') { if (kode.length >= 4) { send(); } return; } feil = ''; kode = x === 'slett' ? kode.slice(0, -1) : (kode + x).slice(0, 8); tegn(); };
    ark = { pin: true, lag: function () {
      var prikker = [], i; for (i = 0; i < Math.max(4, kode.length); i += 1) { prikker.push(h('i', { 'class': i < kode.length ? 'full' : '' })); }
      return bakgrunn([h('h2', { 'class': 'stor', text: tittel }), h('p', { text: tekst })].concat(st.pin === false ? [h('p', { 'class': 'svak', text: 'Lag en PIN under Foreldre først.' }), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])] : [
        h('div', { 'class': 'pinark' }, [h('p', { 'class': 'svak', text: 'Tast PIN-koden' }), h('div', { 'class': 'prikker' + (feil ? ' galt' : ''), role: 'status', 'aria-label': kode.length + ' siffer' }, prikker), h('p', { 'class': 'pinfeil', role: 'alert', text: feil }),
          h('div', { 'class': 'taster' }, ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'slett', '0'].map(function (x) { return h('button', { 'class': x.length > 1 ? 'ord' : '', disabled: travelt || (x === 'slett' && !kode), onclick: function () { pinTast(x); }, text: x === 'slett' ? 'Slett' : x }); }))]),
        h('div', { 'class': 'rad fast' }, [h('button', { 'class': 'knapp fare', disabled: travelt || kode.length < 4, onclick: function () { pinTast('ok'); }, text: gjorTekst }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' })])]));
    } }; tegn();
  }
  document.addEventListener('keydown', function (e) { if (ark && ark.pin && pinTast) { if (/^\d$/.test(e.key)) { pinTast(e.key); } else if (e.key === 'Backspace') { pinTast('slett'); } else if (e.key === 'Enter') { e.preventDefault(); pinTast('ok'); } } });
  function tomLista() {
    var n = st.shopping.length;
    pinArk('Tømme hele handlelista?', n === 1 ? 'Varen blir borte, og kan ikke hentes tilbake.' : 'Alle ' + n + ' varene blir borte, også de i kurven. De kan ikke hentes tilbake.', 'Tøm lista', function (nokkel) {
      ark = null; tegn(); call('voksen/shop/empty' + ukesok(), {}, nokkel).then(function (j) { ta(j); tegn(); si('Handlelista er tom.'); }, function (e) { si(nettfeil(e) ? 'Får ikke kontakt. Prøv igjen.' : e.message, true); });
    });
  }

  function handleSide() {
    hentVarer();
    var inp = h('input', { type: 'text', maxlength: 200, placeholder: 'For eksempel: 2 l melk, brød, egg', 'aria-label': 'Ny vare', enterkeyhint: 'done', autocomplete: 'off' }), forslag = h('div', { 'class': 'forslag' });
    inp.value = varetekst;
    function legg(t) { t = (t || varetekst).trim(); if (!t) { return; } varetekst = ''; inp.value = ''; visNye(splitt(t)); tegn(); fokusVare(); gjor('shop/add', { name: t }); }
    function mal() {
      forslag.innerHTML = '';
      var biter = splitt(varetekst), siste = biter[biter.length - 1], d = delt(siste), n = siste.trim() ? d.navn.toLowerCase() : '', sett = {}, l;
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
        h('div', { 'class': 'rad' }, [igjen.length ? h('button', { 'class': 'knapp', onclick: function () { ark = { type: 'avdelinger', rekke: st.aisles.map(function (a) { return a.id; }) }; tegn(); }, text: mobil() ? 'Rekkefølge' : 'Rekkefølge i butikken' }) : null, kurv.length ? h('button', { 'class': 'knapp sterk', onclick: function () { st.shopping = st.shopping.filter(function (x) { return !x.done; }); tegn(); gjor('shop/clear', {}); }, text: 'Ferdig handlet' }) : null, st.shopping.length ? h('button', { 'class': 'knapp', onclick: tomLista, 'aria-label': 'Tøm lista', text: mobil() ? 'Tøm' : 'Tøm lista' }) : null])]),
      h('div', { 'class': 'skriv' }, [inp, h('button', { 'class': 'knapp sterk', onclick: function () { legg(); }, text: 'Legg til' })]), forslag,
      avd.length || kurv.length ? spalter(avd.map(function (x) {
        return { n: x.v.length, el: h('section', { 'class': 'avd' }, [h('h2', null, [h('span', { 'aria-hidden': 'true', text: x.a.icon }), x.a.name])].concat(x.v.map(vareRad))) };
      }).concat(kurv.length ? [{ n: kurv.length * .8, el: h('section', { 'class': 'avd kurv' }, [h('h2', { text: 'I kurven' })].concat(kurv.map(vareRad))) }] : [])) :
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
    function legg() { var t = splitt(a.nyvare || '').map(function (x) { return x.trim(); }).filter(Boolean); if (!t.length) { return; } a.varer = liste.concat(t); a.nyvare = ''; a.fokus = true; a.mal(); }
    ny.addEventListener('keydown', function (e) { if (e.key === 'Enter') { e.stopPropagation(); legg(); } });
    liste.forEach(function (t, i) {
      var d = delt(t), v = paaLista(d.navn);
      boks.appendChild(h('div', { 'class': 'rvare' + (v ? ' paa' : '') }, [h('span', { 'class': 'vbilde', 'aria-hidden': 'true', text: bildeTil(d.navn) }), h('span', { 'class': 'vnavn' }, [h('b', { text: d.navn }), d.mengde ? h('small', { text: brok(d.mengde) }) : null]),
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
    var topp = h('div', { 'class': 'husktopp' }, [h('h2', { text: x.tittel }), h('button', { 'class': 'rund', 'aria-label': 'Husk noe nytt', onclick: function () { nyHusk(x.dag); }, text: '+' })]), klar = window.MORGEN.rad();
    return klar ? h('div', { 'class': 'medklar' }, [klar, topp]) : topp;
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
    var mal = stille(function () {
      felt.innerHTML = '';
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvem skal huske det?' }));
      felt.appendChild(h('div', { 'class': 'valg' }, [h('button', { 'class': a.person ? '' : 'paa', onclick: function () { a.person = null; mal(); }, text: 'Alle' })].concat(st.people.map(function (p) { return h('button', { 'class': a.person === p.id ? 'paa' : '', onclick: function () { a.person = p.id; mal(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); }))));
      felt.appendChild(h('div', { 'class': 'bytt iark' }, [['Én dag', false], ['Hver uke', true]].map(function (v) { return h('button', { 'class': a.hver === v[1] ? 'paa' : '', onclick: function () { a.hver = v[1]; if (a.hver && !a.dager.length) { a.dager = [(fraIso(a.dag).getDay() + 6) % 7]; } mal(); }, text: v[0] }); })));
      if (!a.hver) { felt.appendChild(dagvelger(a, mal)); return; }
      felt.appendChild(h('div', { 'class': 'valg' }, KORT.map(function (k, i) { var paa = a.dager.indexOf(i) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), 'aria-label': DAGER[(i + 1) % 7], onclick: function () { if (paa) { a.dager.splice(a.dager.indexOf(i), 1); } else { a.dager.push(i); } mal(); }, text: k }); })));
      felt.appendChild(h('p', { 'class': 'svak', style: 'margin-top:8px', text: 'Har personen skolefri den dagen, vises det ikke.' }));
    });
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
  var barnet = null, voksen = null;
  function barnPerson(k) { return st.people.filter(function (p) { return p.kid === k.id; })[0] || { id: '', name: k.name, color: '#5f6b73', avatar: DYRNAVN[st.kids.indexOf(k)] }; }
  function oppdragSide() {
    if (voksen && !window.VOKSEN.med(st, voksen)) { voksen = null; }
    if (voksen) { return window.VOKSEN.side(T, voksen, function () { voksen = null; tegn(); }); }
    if (st.kids.length === 1 && !window.VOKSEN.med(st)) { barnet = st.kids[0].id; }
    if (barnet) { return null; }
    return h('div', { 'class': 'side flate2' }, [h('div', { 'class': 'topp' }, [h('h1', { 'class': 'tittel', text: 'Hvem er du?' })]), h('div', { 'class': 'barna' + (window.VOKSEN.med(st) ? ' medvoksne' : '') }, st.kids.map(function (k) {
      return h('button', { 'class': 'barnkort', onclick: function () { barnet = k.id; tegn(); } }, [hode(barnPerson(k)), h('b', { text: k.name }), h('span', { 'class': 'linja1', text: k.ready + (k.ready === 1 ? ' oppdrag klart' : ' oppdrag klare') }),
        h('span', { 'class': 'tall1' }, [k.screen_time ? h('span', null, [h('b', { text: k.minutes + ' min' }), 'skjermtid']) : null, h('span', null, [h('b', { text: k.kr_week + ' kr' }), 'denne uka'])]), k.waiting ? h('span', { 'class': 'venter1', text: k.waiting + ' venter på en voksen' }) : null]);
    }).concat(window.VOKSEN.kort(T, function (id) { voksen = id; tegn(); rot.querySelector('.side').scrollTop = 0; })))]);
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
    if (!/^(nb|da)$/.test(S.lang)) { return tolkAndre(function () { return t; }, o, n, ta_, medHver); }
    if (medHver && ta_(/(^|\s)hver (søn|man|tirs|ons|tors|fre|lør)dag(?=\s|,|$)/i, function (m) { o.hver = (['søn', 'man', 'tirs', 'ons', 'tors', 'fre', 'lør'].indexOf(m[2].toLowerCase()) + 6) % 7; })) { o.tittel = rens(t); return o; }
    ta_(/(^|\s)i morgen(?=\s|,|$)/i, function () { o.dag = iso(pluss(n, 1)); }) || ta_(/(^|\s)i dag(?=\s|,|$)/i, function () { o.dag = iso(n); }) ||
      ta_(/(^|\s)(?:på )?(søndag|mandag|tirsdag|onsdag|torsdag|fredag|lørdag)(?=\s|,|$)/i, function (m) { i = (DAGER.indexOf(m[2].toLowerCase()) - n.getDay() + 7) % 7; o.dag = iso(pluss(n, i)); }) ||
      ta_(/(^|\s)(?:den )?(\d{1,2})\. ?(januar|februar|mars|marts|april|mai|maj|juni|juli|august|september|oktober|november|desember|december)(?=\s|,|$)/i, function (m) {
        var d = new Date(n.getFullYear(), MND.map(function (y) { return y.slice(0, 3).replace('des', 'dec'); }).indexOf(m[3].toLowerCase().slice(0, 3).replace('mai', S.lang === 'da' ? 'maj' : 'mai').replace('des', 'dec')), +m[2]); if (d < pluss(n, 0)) { d.setFullYear(d.getFullYear() + 1); } o.dag = iso(d); });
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
    ark = { type: 'avtale', fortur: e.trip || null, foer: { title: e.title, people: e.people, repeats: !!e.repeats }, id: e.id, tekst: e.title, dag: forste, slutt: sisteDag(e), sted: e.place || '', notat: e.notes || '', hvem: e.people.length === st.people.length ? [] : e.people.slice(), hele: e.all_day, gjentas: e.repeats, fra: e.all_day ? '12:00' : kl(e.start), til: e.all_day ? '13:00' : kl(e.end) }; tegn();
  }
  // Et trykk viser avtalen. Valgene for å endre den kommer først når man ber om dem
  function visAvtale(e) { ark = { type: 'vis', e: e }; tegn(); }
  function visArk() {
    ark.e = st.events.filter(function (x) { return x.id === ark.e.id && x.start === ark.e.start; })[0] || ark.e;  // den nyeste, etter et trykk
    var e = ark.e, a = dagfra(e.all_day ? e.start : iso(new Date(e.start))), b = dagfra(sisteDag(e)), flere = iso(a) !== iso(b), alle = e.people.length === st.people.length && !e.free;
    function dato(d) { return stor(DAGER[d.getDay()]) + ' ' + d.getDate() + '. ' + MND[d.getMonth()]; }
    function rad(ik, kids) { var i = h('span'); i.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="' + ik + '" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'; return h('div', { 'class': 'vrad' }, [i.firstChild, h('div', null, kids)]); }
    var naar = !flere ? [h('b', { text: dato(a) }), h('span', { text: e.all_day ? 'Hele dagen' : kl(e.start) + '–' + kl(e.end) })] :
      [h('b', { text: dato(a) + (e.all_day ? '' : ' kl. ' + kl(e.start)) }), h('span', { text: 'til og med' }), h('b', { text: dato(b) + (e.all_day ? '' : ' kl. ' + kl(e.end)) })];
    if (e.repeats) { naar.push(h('span', { text: 'Gjentas' })); }
    var laast = e.swap ? 'Byttedagene endres under Foreldre, Familien.' : e.school ? 'Skoletiden endres under Foreldre.' : e.free ? 'Fridager endres under Foreldre.' : e.private ? 'Kalenderen er satt til å vise bare «Opptatt». Det kan endres under Foreldre, Kalendere.' : !e.editable ? 'Denne må endres i kalenderen den kommer fra.' : null;
    return bakgrunn([h('h2', { 'class': 'stor', text: e.title }),
      rad('M4 6h16v14H4zM4 10h16M8 3v4M16 3v4', naar),
      rad('M9 11a4 4 0 1 0 0-8 4 4 0 0 0 0 8zM2 21c0-4 3-6 7-6s7 2 7 6M16 3.500a4 4 0 0 1 0 7M18 15.500c2.500.800 4 2.600 4 5.500', alle ? [h('b', { text: 'Hele familien' })] : [h('div', { 'class': 'vfolk' }, e.people.map(function (i) { var p = person(i); return p ? h('span', null, [hode(p), h('b', { raa: p.name })]) : null; }))]),
      e.place ? rad('M12 21s7-6.500 7-12a7 7 0 0 0-14 0c0 5.500 7 12 7 12zM12 11.500a2.500 2.500 0 1 0 0-5 2.500 2.500 0 0 0 0 5z', [h('b', { raa: e.place }), reiseRad(e),
        mobil() && !e.school ? h('a', { 'class': 'lenke', target: '_blank', rel: 'noopener noreferrer', href: 'https://www.google.com/maps/search/?api=1&query=' + encodeURIComponent(e.place), text: 'Åpne i kart' }) : null]) : null,
      e.notes ? rad('M4 6h16M4 12h16M4 18h10', [notat(e.notes)]) : null].concat(window.TURER.rader(e, rad)).concat([
      laast ? h('p', { 'class': 'svak vlaast', text: laast }) : null,
      h('div', { 'class': 'rad' }, [laast ? null : h('button', { 'class': 'knapp sterk', onclick: function () { endreAvtale(e); }, text: 'Endre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])]));
  }
  // Lenker i beskrivelsen kan åpnes på telefonen. På en skjerm på veggen ville de tatt bort tavla
  function notat(t) {
    if (!mobil()) { return h('p', { 'class': 'notat', raa: t }); }
    return h('p', { 'class': 'notat' }, t.split(/(https?:\/\/[^\s<>"]+)/).map(function (x, i) { return i % 2 ? h('a', { href: x, target: '_blank', rel: 'noopener noreferrer', raa: x }) : h('span', { raa: x }); }));
  }
  function fokus() { var i = rot.querySelector('.ark input'); if (i) { i.focus(); } }
  function bakgrunn(kids) { return h('div', { 'class': 'slor', onclick: function (e) { if (e.target === e.currentTarget) { ark = null; tegn(); } } }, [h('div', { 'class': 'ark', role: 'dialog' }, kids)]); }
  function lukk() { ark = null; tegn(); }

  // ---------- adresser: forslag mens man skriver, og reisetid ----------
  function stedforslag(inp, sett, valgt) {
    var boks = h('div', { 'class': 'stedene', role: 'listbox' }), vent = 0, nr = 0;
    function mal(l) {
      boks.innerHTML = '';
      l.forEach(function (x) {
        boks.appendChild(h('button', { role: 'option', onclick: function () {
          nr += 1; if (x.street) { inp.value = x.name + ' '; sett(inp.value); inp.focus(); sok(); return; }  // bare gata: skriv nummeret, så kommer resten
          inp.value = x.text; sett(x.text); boks.innerHTML = ''; if (valgt) { valgt(); }
        } }, [h('b', { raa: x.name }), h('span', { raa: x.where })]));
      });
      var a = l.length && rot.querySelector('.ark'); if (a && boks.getBoundingClientRect().bottom > a.getBoundingClientRect().bottom - 90) { a.scrollTop += inp.getBoundingClientRect().top - a.getBoundingClientRect().top - 16; }  // forslagene skal synes over tastaturet
    }
    function sok() {
      var t = inp.value.trim(), denne = nr += 1; clearTimeout(vent);
      if (!st.places_on || t.replace(/\d/g, '').trim().length < 3) { boks.innerHTML = ''; return; }
      vent = setTimeout(function () { call('place/search', { text: t }).then(function (j) { if (denne === nr) { mal(j.added || []); } }, function () { if (denne === nr) { boks.innerHTML = ''; } }); }, 280);
    }
    inp.addEventListener('input', function () { sett(inp.value); sok(); });
    return boks;
  }
  function stedNokkel(s) { return String(s || '').replace(/\s+/g, ' ').trim().toLowerCase(); }
  var bussreiser = {};  // bussen avhenger av når dere skal være der, så svaret gjelder bare den ene avtalen
  function reise(sted, mate, start) {
    mate = mate || st.travel_mode; if (mate === 'buss') { return bussreiser[stedNokkel(sted) + '|' + start] || null; }
    var t = st.travel && st.travel[stedNokkel(sted)]; return t && t[mate] ? { name: t.name, min: t[mate].min, km: t[mate].km } : null;
  }
  var MATE = { bil: 'med bil', sykkel: 'på sykkel', gange: 'til fots' }, MIDDEL = { buss: 'Buss', trikk: 'Trikk', bane: 'Bane', tog: 'Tog', bat: 'Båt', fly: 'Fly' };
  function varer(m) { return m < 60 ? m + ' min' : Math.floor(m / 60) + ' t ' + m % 60 + ' min'; }
  function reiseTekst(r, mate) {
    if (r.legs) { return r.legs.map(function (l) { return (t_(MIDDEL[l.mode] || 'Buss') + ' ' + l.line).trim() + ' ' + t_('kl. ' + kl(l.at)); }).join(', ') + '. ' + t_('Framme kl. ' + kl(r.arrive)); }
    return 'Ca. ' + varer(r.min) + ' ' + MATE[mate || st.travel_mode] + ', ' + String(r.km).replace('.', ',') + ' km';
  }
  // Under adressen på en avtale: tiden, som regnes ut av seg selv når avtalen åpnes
  var provd = {};
  function reiseRad(e) {
    if (!st.places_on || !e.place || e.private || e.all_day || Date.parse(e.start) < naa().getTime()) { return null; }
    var mate = e.trip && e.trip.mode || st.travel_mode, r = reise(e.place, mate, e.start), k = stedNokkel(e.place) + '|' + e.start + '|' + mate; if (r) { return r.legs ? h('span', { raa: reiseTekst(r, mate) }) : h('span', { text: reiseTekst(r, mate) }); }
    if (provd[k] === undefined) { provd[k] = null; regnReise(e.place, mate, function () { delete provd[k]; if (ark && ark.type === 'vis') { tegn(); } }, function (m) { provd[k] = mate === 'buss' ? m : ''; setTimeout(function () { delete provd[k]; }, 300000); if (ark && ark.type === 'vis') { tegn(); } }, e.start); }
    return provd[k] === null ? h('span', { text: 'Regner ut …' }) : provd[k] ? h('span', { text: provd[k] }) : null;  // et sted som ikke finnes på kartet, er ikke noe å mase om
  }
  function reisevalg(mate, velg) { return h('div', { 'class': 'valg' }, [['bil', 'Bil'], ['buss', 'Buss'], ['sykkel', 'Sykkel'], ['gange', 'Til fots']].map(function (m) { return h('button', { 'class': mate === m[0] ? 'paa' : '', 'aria-pressed': String(mate === m[0]), onclick: function () { velg(m[0]); }, text: m[1] }); })); }
  function regnReise(sted, mate, ferdig, feilet, start) {
    call('place/travel', { place: sted, mode: mate, start: start }).then(function (j) { if (mate === 'buss') { bussreiser[stedNokkel(sted) + '|' + start] = j.added; } ta(j); ferdig(j.added); }, function (x) { feilet(x.message); });
  }

  function avtaleArk() {
    var a = ark, felt = h('div'), inp = h('input', { type: 'text', maxlength: 120, placeholder: 'For eksempel: Tannlege Alex fredag 14:30', 'aria-label': 'Hva skal skje?' }), feilen = h('p', { 'class': 'feiltekst', role: 'alert' });
    inp.value = a.tekst;
    var sted = h('input', { type: 'text', maxlength: 250, placeholder: 'Adresse eller sted', 'aria-label': 'Hvor?', autocomplete: 'off' }), notatet = h('textarea', { rows: 2, maxlength: 8000, placeholder: 'Beskrivelse, for eksempel hva som skal være med', 'aria-label': 'Beskrivelse' });
    // Reisen regnes ut så snart stedet er klart. Endrer man tid, sted eller måte, regnes den ut på nytt
    var reisen = h('div'), venter = 0;
    if (!a.tur) { a.tur = { mate: a.fortur && a.fortur.mode || st.travel_mode, walk: a.fortur ? a.fortur.walk : null, paa: !a.id || !a.sted || !!a.fortur && a.fortur.walk !== null, sted: '', r: null, feil: '' }; }
    function nyReise(bruk) {
      var t = a.tur, s = a.sted.trim(), start = a.dag + 'T' + a.fra, merke = s + '|' + start + '|' + t.mate;
      if (!st.places_on || !s || a.hele) { t.sted = ''; malReise(); return; }
      if (t.sted === s && t.merke === merke && (t.r || t.regner)) { malReise(); return; }
      function svar(r, feil) { if (t.merke !== merke) { return; } t.regner = false; t.r = r; t.feil = feil || ''; if (bruk || t.walk === null || t.mate === 'buss') { t.walk = r ? r.leave ? r.walk : Math.min(240, Math.ceil((r.min + 5) / 5) * 5) : null; } malReise(); if (bruk) { synlig(); } }
      t.sted = s; t.merke = merke; t.r = null; t.feil = ''; t.regner = true; malReise();
      var k = reise(s, t.mate, start); if (k) { svar(k); } else { regnReise(s, t.mate, svar, function (m) { svar(null, m); }, start); }
    }
    function synlig() { var x = rot.querySelector('.ark'), n = x ? reisen.getBoundingClientRect().bottom - x.getBoundingClientRect().bottom + 90 : 0; if (n > 0) { x.scrollTop += n; } }  // over «Lagre», også på telefonen
    var malReise = stille(function () {
      var t = a.tur; reisen.innerHTML = ''; if (!t.sted || a.hele) { return; }
      reisen.appendChild(h('div', { 'class': 'reise' }, [reisevalg(t.mate, function (m) { t.mate = m; nyReise(true); }),
        t.regner ? h('p', { 'class': 'svak', text: 'Regner ut …' }) : t.feil ? h('p', { 'class': t.mate === 'buss' ? 'feiltekst' : 'svak', text: t.feil }) : t.r ? h('p', null, [t.r.legs ? h('b', { raa: reiseTekst(t.r, t.mate) }) : h('b', { text: reiseTekst(t.r, t.mate) }), h('span', { 'class': 'svak', text: ' hjemmefra' })]) : null,
        t.r && t.walk !== null ? h('button', { 'class': 'bryter' + (t.paa ? ' paa' : ''), role: 'switch', 'aria-checked': String(t.paa), onclick: function () { t.paa = !t.paa; malReise(); } }, [h('span', { text: 'Minn oss på å gå kl. ' + kl(new Date(Date.parse(a.dag + 'T' + a.fra) - t.walk * 60000)) }), h('i')]) : null,
        t.r ? h('p', { 'class': 'svak kart', text: t.r.legs ? 'Framme minst fem minutter før.' : 'Uten kø, med fem minutter ekstra. Kart: © OpenStreetMap, FOSSGIS.' }) : null]));
    });
    // Skriver man stedet selv, vent litt, så «Lagre» ikke flytter seg under fingeren
    sted.addEventListener('change', function () { clearTimeout(venter); venter = setTimeout(function () { if (ark === a && a.tur.sted !== a.sted.trim()) { nyReise(true); } }, 400); });
    sted.value = a.sted; notatet.value = a.notat;
    var forslagene = stedforslag(sted, function (v) { a.sted = v; a.tur.sted = ''; malReise(); }, function () { nyReise(true); }); notatet.addEventListener('input', function () { a.notat = notatet.value; });
    function flytt(dag) { var n = Math.round((dagfra(a.slutt) - dagfra(a.dag)) / 864e5); a.dag = dag; a.slutt = iso(pluss(dagfra(dag), n)); }  // like lang som før
    var mal = stille(function () {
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
      fra.addEventListener('change', function () { if (fra.value) { a.fra = fra.value; if (a.til <= a.fra && a.slutt === a.dag) { a.til = timeEtter(a.fra); til.value = a.til; } if (a.tur.sted) { nyReise(false); } } });
      til.addEventListener('change', function () { if (!til.value) { return; } a.til = til.value;
        if (a.slutt === a.dag && a.til < a.fra) { a.slutt = iso(pluss(dagfra(a.dag), 1)); a.natt = true; mal(); } else if (a.natt && a.til > a.fra) { a.slutt = a.dag; a.natt = false; mal(); } });
      var siste = h('input', { type: 'date', 'class': 'liten', 'aria-label': 'Siste dag', value: a.slutt, min: a.dag });
      siste.addEventListener('change', function () { if (siste.value) { a.slutt = siste.value < a.dag ? a.dag : siste.value; a.natt = false; mal(); } });
      felt.appendChild(h('div', { 'class': 'valg' }, (a.hele ? [h('span', { 'class': 'mellom', text: 'til og med' }), siste] : [fra, h('span', { 'class': 'mellom', text: 'til' }), til].concat(a.slutt !== a.dag ? [siste] : [])).concat([h('button', { 'class': a.hele ? 'paa' : '', 'aria-pressed': String(a.hele), onclick: function () { a.hele = !a.hele; if (!a.hele) { a.slutt = a.dag; if (a.til <= a.fra) { a.til = timeEtter(a.fra); } } mal(); }, text: 'Hele dagen' })])));
      if (a.tur.sted || a.hele) { nyReise(false); } else if (a.sted && a.id) { nyReise(false); }
    });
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
      var t = a.tur, vei = t.sted && t.sted === a.sted.trim() && !a.hele ? { mode: t.mate, walk: t.paa && !t.regner ? t.walk : null, auto: t.paa && !!t.regner, before: a.foer || null } : null;
      ark = null; gjor('event', { trip: vei, id: a.id || null, title: tittel, date: a.dag, last: a.slutt, all_day: a.hele, start: a.fra, end: a.til, people: a.hvem, place: a.sted, notes: a.notat }, a.id ? 'Avtalen er lagret.' : tittel + ' er lagt i kalenderen.', a);
    }
    [inp, sted].forEach(function (x) { x.addEventListener('keydown', function (e) { if (e.key === 'Enter') { lagre(); } }); });
    mal();
    return bakgrunn([h('h2', { 'class': 'stor', text: a.id ? 'Endre avtale' : 'Ny avtale' }), a.gjentas ? h('p', { 'class': 'svak', text: 'Avtalen gjentas. Endringen gjelder bare denne dagen.' }) : null, h('div', { 'class': 'felt' }, [inp]), feilen, felt,
      h('div', { 'class': 'felt' }, [sted]), forslagene, reisen, h('div', { 'class': 'felt' }, [notatet]),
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
  function hentBilde(sti, nokkel) {  // gir en adresse som bare gjelder her. Den som bruker den, rydder den bort
    var ha = haInne(), o = { cache: 'no-store', headers: nokkel ? { 'X-Tavle': nokkel } : {} };
    return (ha && ha.fetchWithAuth ? ha.fetchWithAuth(API + sti, o) : fetch(API + sti, o)).then(function (r) { if (!r.ok) { throw new Error(); } return r.blob(); }).then(function (b) { return URL.createObjectURL(b); });
  }
  function erNatt() { var s = st.show, n = naa(), k = to(n.getHours()) + ':' + to(n.getMinutes()); return !!s.night && (s.from <= s.to ? k >= s.from && k < s.to : k >= s.from || k < s.to); }
  function vekk(e) { if (!visEl) { return; } if (e) { e.stopPropagation(); e.preventDefault(); } var b = visEl; visEl = null; [].forEach.call(b.querySelectorAll('.visbilde'), slippBilde); visProve = false; sist = Date.now(); document.body.removeChild(b); window.STYRING.vaaken(); hent(); }
  function slippBilde(g) { if (g.fil) { URL.revokeObjectURL(g.fil); g.fil = ''; } }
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
      img.onerror = function () { if (egen) { URL.revokeObjectURL(url); } visLaster = false; visNeste = Date.now() + 3000; };
      img.onload = function () {
        ferdig(); if (visEl !== her) { if (egen) { URL.revokeObjectURL(url); } return; }
        var r = img.width / img.height / (window.innerWidth / window.innerHeight), ny = h('div', { 'class': 'visbilde' + (r < .72 || r > 1.4 ? ' helt1' : ''), style: 'background-image:url("' + url + '")' }), gamle = her.querySelectorAll('.visbilde');
        her.insertBefore(ny, her.querySelector('.visskygge')); ny.offsetWidth; ny.className += ' paa';
        setTimeout(function () { [].forEach.call(gamle, function (g) { if (g.parentNode) { g.parentNode.removeChild(g); } slippBilde(g); }); }, 1500);
        if (egen) { ny.fil = url; }
      };
      if (url) { img.src = url; } else { img.onerror(); }
    });
  }
  function stokk(l) { var i, j, x; for (i = l.length - 1; i > 0; i -= 1) { j = Math.floor(Math.random() * (i + 1)); x = l[i]; l[i] = l[j]; l[j] = x; } return l; }
  function hvil(prove) {
    if (visEl || !st) { return; }
    if (!prove) { window.STYRING.hviler(); }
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
    if (!mobil() && (st.show.on || erNatt()) && !ark && !window.SKJERM.opptatt() && !window.TURER.aktiv() && !window.OPPSKRIFT.aktiv() && !window.PLAN.aktiv() && !document.hidden && Date.now() - sist > st.show.after * 60000) { hvil(false); }
  }, 2000);

  // ---------- beskjeder ----------
  function beskjedArk() {
    var a = ark, inp = h('textarea', { maxlength: 200, rows: 3, placeholder: 'Skriv beskjeden her', 'aria-label': 'Beskjed' }), feilen = h('p', { 'class': 'feiltekst', role: 'alert' }), felt = h('div');
    inp.value = a.tekst; inp.addEventListener('input', function () { a.tekst = inp.value; feilen.textContent = ''; });
    function valg(n, l) { return h('div', { 'class': 'valg' }, l.map(function (v) { return h('button', { 'class': a[n] === v[0] ? 'paa' : '', 'aria-pressed': String(a[n] === v[0]), onclick: function () { a[n] = v[0]; mal(); } }, [v[2] ? h('span', { 'class': 'prikk', style: 'background:' + v[2] }) : null, v[1]]); })); }
    var mal = stille(function () {
      felt.innerHTML = '';
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Fra hvem?' })); felt.appendChild(valg('fra', st.people.map(function (p) { return [p.name, p.name, p.color]; }).concat([['', 'Ingen avsender']])));
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvor lenge skal den stå?' })); felt.appendChild(valg('dager', [[1, 'Ut dagen'], [2, 'Til i morgen kveld'], [7, 'En uke']]));
      felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Skal de voksne få den på telefonen?' })); felt.appendChild(valg('tlf', [[false, 'Bare på tavla'], [true, 'Tavla og telefonen']]));
    });
    function lagre() { if (!a.tekst.trim()) { feilen.textContent = t_('Skriv en beskjed først.'); inp.focus(); return; } ark = null; gjor('message', { text: a.tekst, who: a.fra, days: a.dager, phone: a.tlf }, a.tlf ? 'Beskjeden er sendt.' : 'Beskjeden står på tavla.', a); tegn(); }
    mal();
    return bakgrunn([huskEllerBeskjed('beskjed'), h('div', { 'class': 'felt' }, [inp]), feilen, felt, h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: lukk, text: 'Avbryt' })])]);
  }
  function huskEllerBeskjed(paa) { return h('div', { 'class': 'bytt iark' }, [['Husk', 'husk'], ['Beskjed', 'beskjed']].concat(st.kids.length ? [['Oppdrag', 'legg']] : []).map(function (v) { return h('button', { 'class': v[1] === paa ? 'paa' : '', onclick: function () { var t = ark.tekst; if (v[1] === paa) { return; } if (v[1] === 'legg') { leggUt(); } else if (v[1] === 'beskjed') { nyBeskjed(t); } else { nyHusk(null); ark.tekst = t || ''; tegn(); fokus(); } }, text: v[0] }); })); }
  // Legg ut et oppdrag med ett trykk, når noen ser at maskinen er ferdig
  function husknapper() {
    return h('div', { 'class': 'husknapper' }, st.house_all.map(function (x) {
      return h('button', { 'class': x.ready ? 'ute' : '', 'aria-pressed': String(!!x.ready), onclick: function () {
        var paa = !x.ready; x.ready = paa ? naa().toISOString() : null; st.house = st.house.filter(function (y) { return y.id !== x.id; }).concat(paa ? [x] : []); tegn(); gjor(paa ? 'house/ready' : 'house/skip', { id: x.id }, paa ? 'Oppdraget er lagt ut.' : 'Oppdraget er tatt bort.');
      } }, [gjorBilde(x.name), h('b', { text: x.kind === 'annet' ? x.name : x.name + ' er ferdig' }), h('span', { text: x.ready ? 'Lagt ut. Trykk for å ta bort' : x.asked ? 'Venter på svar. Trykk for å legge ut' : 'Trykk for å legge ut' })]);
    }));
  }
  function leggUt() {
    T.visArk(function () { return bakgrunn([huskEllerBeskjed('legg'), h('p', { 'class': 'svak', style: 'margin-top:14px', text: 'Oppdraget kommer med en gang. Den som er først, får det.' }), st.house_all.length ? husknapper() : h('p', { style: 'margin-top:14px', text: 'Ingen er lagt inn ennå. En voksen legger dem inn under Foreldre, Oppdrag, Huset følger med.' }), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', onclick: lukk, text: 'Lukk' })])]); });
  }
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
    window.STYRING.familien();
    if (f === 'oppdrag') { barnet = null; voksen = null; }
    if (fane === 'foreldre' && f !== 'foreldre') { window.FORELDRE.las(); }
    fane = f; merk(); dagvalg = null; ark = null; window.KALENDER.nullstill(); si(''); clearTimeout(senere); senere = 0; if (uke) { uke = 0; hent(); } tegn(); }
  var forrigeArk = null;
  function stille(mal) { return function () { var a = rot.querySelector('.ark'), r = a ? a.scrollTop : 0; mal.apply(null, arguments); if (a) { a.scrollTop = r; } }; }  // lista bygges på nytt uten at vinduet hopper
  function tegn() {
    if (!st) { rot.textContent = t_(melding || 'Laster …'); return; }
    document.body.className = st.dark ? 'mork' : '';
    if (window.STYRING.aktiv()) {
      rot.setAttribute('data-fane', 'styring'); rot.style.height = '100%'; ramme = null; window.STYRING.tegn(rot);
      if (ark) { rot.appendChild(arket()); } forrigeArk = ark; window.TURER.mal(); return;
    }
    var gammel = rot.querySelector('.side'), rull = gammel ? gammel.scrollTop : 0, sammeFane = rot.getAttribute('data-fane') === fane;
    // Der man har bladd, der blir man, også i vinduer og på foreldresiden
    var gark = rot.querySelector('.ark'), arkrull = gark ? gark.scrollTop : 0, gdel = rot.querySelector('.innhold'), delt = gdel && [gdel.getAttribute('data-del'), gdel.scrollTop];
    var side;
    side = fane === 'oppdrag' ? oppdragSide() : null;
    if (fane === 'oppdrag' && !side) {  // barnets egen side. Den beholdes mellom tegningene, så ingenting forsvinner midt i et trykk
      if (sammeFane && ramme && ramme.barn === barnet) { return; }
      if (!ramme || ramme.barn !== barnet) { ramme = h('iframe', { 'class': 'ramme', src: 'barn.html?barn=' + encodeURIComponent(barnet) + '&drakt=' + DRAKTNAVN + (window.UTGAVE || '').replace('?', '&'), title: 'Oppdrag' }); ramme.barn = barnet; }
      side = ramme;
    } else { ramme = null; }
    if (!side) { side = fane === 'foreldre' ? window.FORELDRE.side(T) : (fane === 'kalender' && window.KALENDER.egen()) || (D[fane] ? D[fane](T) : { kalender: kalenderSide, middag: middagSide, handle: handleSide, idag: idagSide }[fane]()); }
    var igjen = st.shopping.filter(function (v) { return !v.done; }).length;
    rot.innerHTML = ''; rot.setAttribute('data-fane', fane); rot.style.height = '100%';
    rot.appendChild(h('div', { 'class': 'app' }, [side,
      h('div', { 'class': 'faner', role: 'tablist' }, synlige().map(function (f) {
        var tall = f[0] === 'handle' ? igjen : f[0] === 'foreldre' ? st.waiting : 0;
        return h('button', { role: 'tab', 'aria-selected': String(fane === f[0]), 'class': fane === f[0] ? 'paa' : '', onclick: function () { bytt(f[0]); } }, [D.ikoner ? fikon(f[0]) : null, h('span', { 'class': 'fnavn', text: f[0] === 'handle' && mobil() ? 'Handle' : f[1] }), tall ? h('span', { 'class': 'antall', text: String(tall) }) : null]);
      }).concat([window.STYRING.knapp()]))]));
    if (sammeFane && /^side( |$)/.test(side.className)) { side.scrollTop = rull; }
    if (fane === 'idag' && !mobil()) { if (passSiden()) { return; } } else { passGleder(); passKlare(); }
    var delen = rot.querySelector('.innhold'); if (sammeFane && delen && delt && delen.getAttribute('data-del') === delt[0]) { delen.scrollTop = delt[1]; }
    if (ark) { rot.appendChild(arket()); if (ark === forrigeArk) { var na = rot.querySelector('.ark'); if (na) { na.scrollTop = arkrull; } } }
    forrigeArk = ark;
    window.TURER.mal();
  }

  // Det draktene bygger med
  T = {
    hentBilde: hentBilde, forside: function () { return h('div', { 'class': 'app' }, [D.idag ? D.idag(T) : idagSide()]); },
    hentFil: hentFil, filknapp: filknapp, rettbilde: rettbilde, husknapper: husknapper, klare: klare, info: info, infoer: infoer, hvil: hvil, nyBeskjed: nyBeskjed, visBeskjed: visBeskjed, bil: window.TURER.merke, fane: function () { return fane; }, hviler: function () { return !!visEl && !visProve; }, vekk: function () { vekk(); }, sist: function () { return sist; }, arkOppe: function () { return !!ark; }, ledig: function () { return !ark && !skriver() && Date.now() - sist > 15000; }, bussrad: bussrad, busskort: busskort, kjoretoy: kjoretoy, dunk: dunk, brev: brev, posten: posten, viktigst: viktigst, gleder: gleder, borte: borte, reise: reise, regnReise: regnReise, reisevalg: reisevalg, reiseTekst: reiseTekst, omDager: omDager, dunkSvg: dunkSvg, hentes: hentes, avfallRad: avfallRad, beskjed: beskjed, dunkNavn: dunkNavn, liten: liten,
    t: t_, trangt: function () { return trangt; }, klokka: S.klokka, call: call, ta: ta, si: si, gjor: gjor, bakgrunn: bakgrunn, lukk: lukk, visArk: function (f) { if (!ark || ark.lag !== f) { ark = { lag: f }; } tegn(); }, API: API, DYR: DYRNAVN, fraIso: fraIso, datoTekst: datoTekst, KORT: KORT, nyHusk: nyHusk, dagvelger: dagvelger, naarHusk: naarHusk, stille: stille, huskeRader: huskeRader, huskeTopp: huskeTopp, visHuskeliste: visHuskeliste, barnPerson: barnPerson, gjorBilde: gjorBilde, drakt: DRAKTNAVN, laast: LAAST,
    h: h, dyr: dyr, hode: hode, mat: mat, iso: iso, pluss: pluss, kl: kl, to: to, naa: naa, stor: stor, mobil: mobil, mandag: mandag, ukenr: ukenr, DAGER: DAGER, MND: MND, ikon: ikon, IK: IK, VAER: VAER, person: person, farge: farge, navn: navn, avtaler: avtaler, striper: striper,
    st: function () { return st; }, tegn: tegn, nyAvtale: nyAvtale, visAvtale: visAvtale, velgMiddag: velgMiddag, byttMiddag: byttMiddag, endreRett: endreRett, fjernMiddag: fjernMiddag, ryddVarer: ryddVarer, middagTopp: middagTopp, byttesDer: byttesDer, fikon: fikon, bytt: bytt,
    uke: function () { return uke; }, bla: function (n) { uke = n === 0 ? 0 : uke + n; tegn(); hent(); },
    esc: function (s) { return String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/"/g, '&quot;'); },
    svg: function (s) { var e = h('div', { 'class': 'tegning' }); e.innerHTML = s; return e; },
    time: function (s, dag) { return klokketall(s, dag); },
    /* « regn fra kl. 18», hvis det kommer senere i dag */
    nedbor: function () { var n = naa(), i = iso(n), w = st.weather.hours.filter(function (x) { var d = new Date(x.time); return iso(d) === i && d > n && /rain|pour|snow|light|hail/.test(x.condition); })[0]; return w && !/rain|pour|snow|light|hail/.test((st.weather.now || {}).condition || '') ? ', ' + (/snow/.test(w.condition) ? 'snø' : 'regn') + ' fra kl. ' + new Date(w.time).getHours() : ''; },
    middagTid: middagTid, startTid: startTid, annenTid: annenTid, tidArk: tidArk, middagstid: function (dag) { var p = middagTid(dag).split(':'); return +p[0] + p[1] / 60; },
    /* Hvilken dag I dag-siden viser. Etter klokka 20 er det morgendagen. */
    valgtDag: function () { var n = naa(), m = dagvalg === null ? n.getHours() >= 20 : dagvalg; return { imorgen: m, dato: pluss(n, m ? 1 : 0), dag: iso(pluss(n, m ? 1 : 0)) }; },
    bytter: function () { var m = T.valgtDag().imorgen; return h('div', { 'class': 'bytt' }, [['I dag', false], ['I morgen', true]].map(function (v) { return h('button', { 'class': v[1] === m ? 'paa' : '', onclick: function () { dagvalg = v[1]; tegn(); }, text: v[0] }); })); },
    ukevalg: function () { return window.KALENDER.valg(); },
    settUke: function (n) { var ny = uke !== n; uke = n; tegn(); if (ny) { hent(); } },
    /* Det som gjenstår av dagen, tidligst først */
    videre: function (dag, erIdag) { var n = naa().getTime(); return avtaler(dag).filter(function (e) { return e.all_day || !erIdag || Date.parse(e.end) > n; }).sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; }); },
    husk: function (v) { var n = naa(), i = !v.imorgen && n.getHours() >= 15 ? iso(pluss(n, 1)) : v.dag; return { dag: i, tittel: i === iso(n) ? 'Husk i dag' : 'Husk til i morgen', liste: st.pack[i] || [] }; },
    beskjeder: function () { return husetKort().concat(posten()).concat(hentesVis()).concat(st.messages.map(somInfo)); }
  };

  ['touchstart', 'mousedown', 'keydown'].forEach(function (e) { document.addEventListener(e, function () { sist = Date.now(); }, true); });
  window.addEventListener('blur', function () { if (fane === 'oppdrag') { sist = Date.now(); } });
  // Tastaturet på Android gjør vinduet lavere. Da skal feltet beholde fokus, også når det er tomt, og et åpent vindu skal stå i ro.
  var bredden = window.innerWidth;
  function iFelt() { var a = document.activeElement; return !!a && /^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName); }
  function nyBredde() { if (st && !iFelt() && window.innerWidth !== bredden) { bredden = window.innerWidth; tegn(); } }
  window.addEventListener('resize', function () { if (ark || iFelt()) { nyBredde(); } else if (st) { bredden = window.innerWidth; tegn(); } });
  document.addEventListener('focusout', function () { setTimeout(nyBredde, 300); });  // skjermen ble snudd mens noen skrev
  // Tavla fyller skjermen og skal aldri rulle selv. Safari kan likevel flytte den, og da treffer trykkene feil sted
  var flyttet = null;
  function paaPlass() { var v = window.visualViewport; if (!iFelt() && !(v && v.scale > 1.01) && (window.pageYOffset || window.pageXOffset)) { window.scrollTo(0, 0); } }
  function blirFlyttet() { clearTimeout(flyttet); flyttet = setTimeout(paaPlass, 120); }
  window.addEventListener('scroll', blirFlyttet); document.addEventListener('focusout', blirFlyttet);
  setInterval(function () {  // tilbake til I dag når ingen bruker tavla
    if (window.SKJERM.opptatt()) { sist = Date.now(); return; }
    if (st && !window.OPPSKRIFT.aktiv() && Date.now() - sist > HVILE * (fane === 'oppdrag' || ark ? 3 : 1) && !window.STYRING.aktiv() && (fane !== 'idag' || ark || dagvalg !== null)) { varetekst = ''; bytt('idag'); }
  }, 5000);
  setInterval(function () { var k = document.getElementById('klokke'), n = naa(), t = S.klokka(n); if (k && k.textContent !== t && !ark) { tegn(); } }, 1000);
  setInterval(function () { if (!ark && !document.hidden) { hent(); } }, 15000);
  setInterval(function () { if (fane === 'handle' && !ark && !document.hidden) { hent(); } }, 4000);  // flere handler gjerne samtidig
  // Barnesiden ligger i en ramme og låner tegningene herfra
  window.TAVLE = { hode: function (id) { var k = st.kids.filter(function (x) { return x.id === id; })[0]; return k ? hode(barnPerson(k)) : null; }, bilde: gjorBilde, bytt: function () { barnet = null; tegn(); }, flere: function () { return st.kids.length > 1 || window.VOKSEN.med(st); }, rort: function () { sist = Date.now(); }, nytt: hent, plan: function (id) { var p = st.people.filter(function (x) { return x.kid === id; })[0]; return p && window.PLAN.har(p.id) ? function () { window.PLAN.vis(p.id); } : null; } };
  window.TURER.start(T); window.OPPSKRIFT.start(T); window.PLAN.start(T); window.VAERET.start(T); window.MORGEN.start(T); window.KALENDER.start(T); window.STYRING.start(T);
  var start = /#(\w+)/.exec(location.hash);
  if (start && FANER.some(function (f) { return f[0] === start[1]; })) { fane = start[1]; }
  merk();
  hent();
})();
