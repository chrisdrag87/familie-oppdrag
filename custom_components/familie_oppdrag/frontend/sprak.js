/* Språk. Sidene er skrevet på norsk, og oversettes når de vises, med en fil per språk i mappen sprak.
   I fila står hele setninger. {0} er noe som settes inn, for eksempel et navn. Mangler en setning, vises den på norsk.
   Skrevet for Safari 12. Samme regler ligger i language.py, for varslene. */
window.FOSprak = window.FOSprak || (function () {
  'use strict';
  var ord = null, monstre = [], minne = {}, antall = 0, S = { lang: 'nb', land: '', valuta: 'NOK', ved: null, h12: false };
  var TEGN = { EUR: '€', USD: '$', GBP: '£', AUD: '$', CAD: '$', NZD: '$', JPY: '¥', INR: '₹', BRL: 'R$', ILS: '₪', PLN: ' zł', CZK: ' Kč', HUF: ' Ft', CHF: 'CHF ' };
  function forste(s, opp) { return (opp ? s.charAt(0).toUpperCase() : s.charAt(0).toLowerCase()) + s.slice(1); }
  function eksakt(s) {
    if (Object.prototype.hasOwnProperty.call(ord, s) && s.charAt(0) !== '_') { return ord[s]; }
    var t = forste(s, true);  // «restavfall» midt i en setning er samme ord som «Restavfall»
    return t !== s && Object.prototype.hasOwnProperty.call(ord, t) ? forste(ord[t], false) : null;
  }
  var SKILLE = /([^\d][.!?]) (?=[A-ZÆØÅ«\d])/;  // mellom to setninger. «17. september» er ikke et skille
  function monster(s, flere) {
    var i, m;
    for (i = 0; i < monstre.length; i += 1) {
      m = monstre[i];
      if (flere && !m.flere) { continue; }  // det som settes inn, skal ikke strekke seg over flere setninger
      if (s.indexOf(m.del) >= 0 && (m.treff = m.re.exec(s))) { return m.til.replace(/\{(\d)\}/g, function (x, n) { return inn(m2(m, +n)); }); }
    }
    return null;
    function m2(o, n) { return o.treff[o.plass.indexOf(n) + 1]; }
  }
  // Egen kopi av treffet for hvert mønster, siden det som settes inn også oversettes
  function inn(s) { var lagret = monstre.map(function (m) { return m.treff; }), r = oversett(s); monstre.forEach(function (m, i) { m.treff = lagret[i]; }); return r; }
  function oversett(s) {
    var r = eksakt(s), d, ny;
    if (r !== null) { return r; }
    if (SKILLE.test(s)) {
      r = monster(s, true); if (r !== null) { return r; }
      ny = s.replace(new RegExp(SKILLE.source, 'g'), '$1\n').split('\n').map(oversett).join(' '); if (ny !== s) { return ny; }
    }
    r = monster(s, false); if (r !== null) { return r; }
    if (/[^.]\.$/.test(s) && (ny = oversett(s.slice(0, -1))) !== s.slice(0, -1)) { return ny + '.'; }
    d = s.split(', ');
    return d.length > 1 ? d.map(oversett).join(', ') : s;
  }
  function klokke(t, m) { t = +t; return S.h12 ? (t % 12 || 12) + ':' + m + (t < 12 ? ' am' : ' pm') : null; }
  function penger(n) { var v = S.valuta, t = TEGN[v]; return /^(NOK|SEK|DKK|ISK)$/.test(v) ? n + ' kr' : t ? (t.charAt(0) === ' ' ? n + t : t + n) : n + ' ' + v; }
  function etter(s) {
    if (ord._mnd) { s = s.replace(new RegExp('(\\d{1,2})\\. (' + ord._mnd.join('|') + ')', 'g'), S.lang === 'en' && S.land === 'US' ? '$2 $1' : S.lang === 'en' ? '$1 $2' : '$1. $2'); }
    s = s.replace(/(\d+) \/ (\d+) kr(?![a-zæøå])/g, function (x, a, b) { return / kr$/.test(penger(a)) ? x : penger(a) + ' / ' + penger(b); }).replace(/(^|[^\d])(\d+) kr(?![a-zæøå])/g, function (x, f, n) { return f + penger(n); });
    if (S.lang === 'en') {
      s = s.replace(/(\d),(\d)/g, '$1.$2').replace(/^(\d{1,2})\.$/, '$1').replace(/^at (\d\d)$/, function (x, n) { return S.time(+n) + (S.h12 ? '' : ':00'); });
      if (S.land === 'US') { s = s.replace(new RegExp('(' + ord._dager.join('|') + ') (?=' + ord._mnd.join('|') + ')', 'g'), '$1, '); }
    }
    return S.h12 ? s.replace(/(^|[^\d:])([01]?\d|2[0-3]):([0-5]\d)(?![\d:]| ?[AaPp][Mm])/g, function (x, f, t, m) { return f + klokke(t, m); }) : s;
  }
  S.t = function (s) {
    if (!ord || typeof s !== 'string' || !/[A-Za-zÆØÅæøå\d]/.test(s)) { return s; }
    var m = /^(\s*)([\s\S]*?)(\s*)$/.exec(s), k = m[2];
    if (!Object.prototype.hasOwnProperty.call(minne, k)) { if (antall > 3000) { minne = {}; antall = 0; } antall += 1; minne[k] = etter(oversett(k)); }
    return m[1] + minne[k] + m[3];
  };
  /* Klokka alene, for eksempel den store på forsiden */
  S.klokka = function (d) { var t = d.getHours(), m = ('0' + d.getMinutes()).slice(-2); return (S.h12 ? String(t % 12 || 12) : ('0' + t).slice(-2)) + ':' + m; };
  /* Et helt klokkeslett, for tidslinja: 08 eller 8 am */
  S.time = function (n) { return S.h12 ? (n % 12 || 12) + (n % 24 < 12 ? ' am' : ' pm') : ('0' + n).slice(-2); };
  /* Beløpet et nytt oppdrag begynner med. Samme liste som i language.py */
  S.belop = function () { return S.lang === 'nb' || /^(NOK|SEK|DKK|ISK|CZK|HUF|JPY|INR|PHP|THB|TWD|MXN|ZAR|UAH|TRY|RUB)$/.test(S.valuta) ? 5 : 1; };
  S.sted = function () { return S.lang + (S.land ? '-' + S.land : ''); };
  S.bruk = function (lang, d) {
    if (d && d._land && d._land[S.land]) { Object.keys(d._land[S.land]).forEach(function (k) { d[k] = d._land[S.land][k]; }); }  // ord som er annerledes i landet
    ord = d; minne = {}; antall = 0; monstre = []; S.lang = d ? lang : 'nb';
    S.h12 = S.lang === 'en' && /^(US|CA|AU|NZ|PH|IN)$/.test(S.land);
    Object.keys(d || {}).forEach(function (k) {
      if (k.charAt(0) === '_' || k.indexOf('{0}') < 0) { return; }
      var plass = [], re = k.split(/(\{\d\})/).map(function (x) { var m = /^\{(\d)\}$/.exec(x); if (m) { plass.push(+m[1]); return '([\\s\\S]+?)'; } return x.replace(/[.*+?^${}()|[\]\\]/g, '\\$&'); }).join(''), fast = k.split(/\{\d\}/).sort(function (a, b) { return b.length - a.length; })[0];
      monstre.push({ re: new RegExp('^' + re + '$'), til: d[k], plass: plass, del: fast, n: k.split(/\{\d\}/).map(function (x) { return x.trim(); }).join('').length, flere: SKILLE.test(k.replace(/\{\d\}/g, 'X')), treff: null });
    });
    monstre.sort(function (a, b) { return b.n - a.n; });
    if (!document.querySelector('home-assistant')) { document.documentElement.classList[S.h12 ? 'add' : 'remove']('h12'); document.documentElement.lang = S.lang; }
    if (d && S.ved) { S.ved(d); }
  };
  /* Oversett det som alt er tegnet, for foreldresiden som skrives som HTML */
  S.tre = function (rot) {
    if (!ord) { return; }
    var w = document.createTreeWalker(rot, 4, null, false), n;
    while ((n = w.nextNode())) { if (n.parentNode.nodeName !== 'STYLE') { var ny = S.t(n.nodeValue); if (ny !== n.nodeValue) { n.nodeValue = ny; } } }
    [].forEach.call(rot.querySelectorAll('[placeholder],[aria-label]'), function (e) { ['placeholder', 'aria-label'].forEach(function (a) { if (e.getAttribute(a)) { e.setAttribute(a, S.t(e.getAttribute(a))); } }); });
  };
  var ventet = null, ventetPaa = '';
  /* Kalles med svaret fra Home Assistant. Gir et løfte som er klart når språket er lastet */
  S.klar = function (j, mappe) {
    if (!j || !j.lang) { return Promise.resolve(j); }
    var ny = j.lang + j.country + j.currency;
    if (ny === ventetPaa) { return ventet.then(function () { return j; }); }
    ventetPaa = ny; S.land = j.country || ''; S.valuta = j.currency || 'NOK';
    if (j.lang === 'nb') { if (ord) { S.bruk('nb', null); } ventet = Promise.resolve(); return ventet.then(function () { return j; }); }
    ventet = fetch(mappe + 'sprak/' + j.lang + '.json?v=' + (j.version || '')).then(function (r) { if (!r.ok) { throw new Error(); } return r.json(); }).then(function (d) { S.bruk(j.lang, d); }, function () { ventetPaa = ''; });
    return ventet.then(function () { return j; });
  };
  return S;
})();
