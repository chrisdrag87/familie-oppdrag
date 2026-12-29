/* Værmeldingen: trykk på været på forsiden. Først det som betyr noe for planene i dag, og så time for time for den som vil vite mer. */
window.VAERET = (function () {
  'use strict';
  var T, h, VAAT = /rain|pour|hail|lightning-rainy/, SNO = /snow/, NAVN = { sunny: 'Sol', 'clear-night': 'Klart', partlycloudy: 'Delvis skyet', cloudy: 'Skyet', rainy: 'Regn', pouring: 'Mye regn', 'snowy-rainy': 'Sludd', snowy: 'Snø', hail: 'Hagl', lightning: 'Torden', 'lightning-rainy': 'Regn og torden', fog: 'Tåke', windy: 'Vind', 'windy-variant': 'Vind', exceptional: 'Uvær' };
  function v() { return T.st().weather; }
  function har() { return !!(v().now && ((v().hours || []).length || (v().days || []).length)); }
  function grad(t) { return Math.round(t) + '°'; }
  function celsius(t) { return v().warm ? (t - 32) / 1.8 : t; }
  function tall(n) { return n >= 10 ? String(Math.round(n)) : String(Math.round(n * 10) / 10).replace('.', ','); }
  function mm(n) { return tall(n) + ' ' + (v().rain_unit || 'mm'); }
  function vaat(x) { return VAAT.test(x.condition) || SNO.test(x.condition); }
  function time(x) { return new Date(x.time).getHours(); }
  function timer() { var n = T.naa().getTime() - 36e5; return (v().hours || []).filter(function (x) { return Date.parse(x.time) > n; }); }
  function sum(l) { return l.reduce(function (s, x) { return s + (x.rain || 0); }, 0); }
  /* Nedbør sier mest. Ellers det det er mest av */
  function vanligst(l) {
    var tell = {}, best = null, w = l.filter(vaat);
    (w.length > 1 || (w.length && l.length < 4) ? w : l.filter(function (x) { return !vaat(x); })).concat(w.length === l.length ? w : []).forEach(function (x) { tell[x.condition] = (tell[x.condition] || 0) + 1; if (!best || tell[x.condition] > tell[best]) { best = x.condition; } });
    return best || l[0].condition;
  }

  /* Hva dere bør ha på. Barna trenger regntøy, de voksne klarer seg med paraply */
  function klaer(x, barn) {
    var t = celsius(x.temperature);
    if (SNO.test(x.condition)) { return ['Vinterklær', 'kaldt']; }
    if (VAAT.test(x.condition)) { return t <= 1 ? ['Vinterklær', 'kaldt'] : [barn ? 'Regntøy' : 'Paraply', 'vaatt']; }
    return t <= 2 ? ['Vinterklær', 'kaldt'] : t <= 9 ? ['Varm jakke', 'kaldt'] : t < 15 ? ['Jakke', ''] : t < 22 ? ['Vanlige klær', ''] : ['Lette klær', 'varmt'];
  }
  /* Første periode med nedbør, i dag eller i morgen hvis det er kveld */
  function periode(l) {
    var i, a = -1, b;
    for (i = 0; i < l.length && a < 0; i += 1) { if (vaat(l[i])) { a = i; } }
    if (a < 0) { return null; }
    b = a; while (b + 1 < l.length && vaat(l[b + 1])) { b += 1; }
    return { fra: l[a], til: l[b], sno: SNO.test(l[a].condition), varer: b + 1 < l.length };
  }
  function periodeTekst(p) {
    var slutt = p.varer ? T.to((time(p.til) + 1) % 24) : '', ute = p.sno ? 'Snø' : 'Regn';
    if (Date.parse(p.fra.time) <= T.naa().getTime()) { return slutt ? ute + ' til kl. ' + slutt : ute + ' resten av dagen'; }  // det har begynt
    return ute + ' fra kl. ' + T.to(time(p.fra)) + (slutt ? ' til ' + slutt : '');
  }
  function neste() {  // resten av dagen. Sent på kvelden er det morgendagen som teller
    var n = T.naa(), sent = n.getHours() >= 20, dag = T.iso(sent ? T.pluss(n, 1) : n);
    return { sent: sent, liste: timer().filter(function (x) { return T.iso(new Date(x.time)) === dag && (!sent || time(x) >= 6); }) };
  }
  function overskrift() {
    var d = neste(), l = d.liste, p = periode(l), naar = d.sent ? 'i morgen' : p && time(p.fra) >= 17 ? 'i kveld' : 'i dag', varmest = Math.max.apply(null, l.map(function (x) { return celsius(x.temperature); }));
    if (!l.length) { return NAVN[v().now.condition] || 'Været'; }
    if (p) { return p.sno ? 'Det blir snø ' + naar : sum(l) && sum(l) < .3 ? 'Kanskje litt regn ' + naar : 'Ta med regntøy ' + naar; }
    return varmest <= 0 ? 'Kle dere godt ' + naar : varmest >= 22 ? 'Husk solkrem ' + naar : 'Det blir tørt ' + naar;
  }
  function under() {
    var d = neste(), p = periode(d.liste), n = v().now, a = [h('span', { text: grad(n.temperature) }), h('span', { text: NAVN[n.condition] || '' })];
    if (p) { a.push(h('span', { 'class': 'vperiode', text: periodeTekst(p) })); }
    return h('p', { 'class': 'vunder' }, a);
  }

  // ---------- deler av døgnet ----------
  function deler() {
    var n = T.naa(), ut = [], i, b, fra, l, NAVNENE = ['Natt', 'Formiddag', 'Ettermiddag', 'Kveld'];
    for (i = Math.floor(n.getHours() / 6); ut.length < 3 && i < 8; i += 1) {
      b = T.pluss(n, Math.floor(i / 4)); fra = (i % 4) * 6;
      l = timer().filter((function (dag, f) { return function (x) { return T.iso(new Date(x.time)) === dag && time(x) >= f && time(x) < f + 6; }; })(T.iso(b), fra));
      if (l.length > (ut.length ? 2 : 0)) { ut.push({ navn: NAVNENE[i % 4], l: l, natt: i % 4 === 0 }); }
    }
    return ut.map(function (d) { var g = d.l.map(function (x) { return x.temperature; }), r = sum(d.l), c = vanligst(d.l); return { navn: d.navn, c: c, t: d.natt ? Math.min.apply(null, g) : Math.max.apply(null, g), r: r, natt: d.natt }; });
  }
  function flate(d) { var w = VAAT.test(d.c) || SNO.test(d.c); return w ? ' vaatt' : /sunny/.test(d.c) ? ' sol' : d.natt ? ' natt' : ''; }
  function boks(d) { return h('div', { 'class': 'vdel' + flate(d) }, [h('b', { text: d.navn }), T.ikon(d.c), h('strong', { text: grad(d.t) }), h('span', { text: d.r >= .1 ? mm(d.r) : NAVN[d.c] || '' })]); }

  // ---------- når dere skal ut ----------
  function turer(antall) {
    var n = T.naa(), l = timer(), st = T.st(), dager = [T.iso(n), T.iso(T.pluss(n, 1))], ut = [], skole = {};
    st.events.filter(function (e) { return !e.all_day && Date.parse(e.start) > n && dager.indexOf(T.iso(new Date(e.start))) >= 0 && (e.school || !window.KALENDER.fast(e, st.events)); }).sort(function (a, b) { return a.start < b.start ? -1 : 1; }).forEach(function (e) {
      var s = new Date(e.start), x = l.filter(function (y) { var d = s - Date.parse(y.time); return d >= 0 && d < 36e5; })[0], dag = T.iso(s), barn = e.people.some(function (i) { var p = T.person(i); return p && (p.kid || p.school); });
      if (!x) { return; }
      if (e.school && skole[dag]) { skole[dag].navn.push(e.title); skole[dag].folk = skole[dag].folk.concat(e.people); return; }  // skole og barnehage på én linje
      var r = { navn: [e.title], folk: e.people.slice(), x: x, e: e, barn: barn, morgen: dag !== dager[0] }; if (e.school) { skole[dag] = r; } ut.push(r);
    });
    return ut.slice(0, antall);
  }
  function rad(r) {
    var k = klaer(r.x, r.barn), navn = r.navn.filter(function (x, i) { return r.navn.indexOf(x) === i; }).map(function (x, i) { return i ? T.liten(T.t(x)) : T.t(x); });
    return h('button', { 'class': 'vtur', onclick: function () { T.visAvtale(r.e); } }, [h('span', { 'class': 'vnaar' }, r.morgen ? [h('small', { text: 'I morgen' }), h('span', { text: T.kl(r.e.start) })] : [h('span', { text: T.kl(r.e.start) })]),
      h('span', { 'class': 'flere' }, r.folk.slice(0, 4).map(function (i) { var p = T.person(i); return p ? T.hode(p) : null; })), h('b', { raa: navn.length > 1 ? navn.slice(0, -1).join(', ') + ' ' + T.t('og') + ' ' + navn[navn.length - 1] : navn[0] }), T.ikon(r.x.condition), h('strong', { text: grad(r.x.temperature) }), h('span', { 'class': 'vklaer ' + k[1], text: k[0] })]);
  }

  // ---------- time for time ----------
  function kurve(l, bredde) {
    var g = l.map(function (x) { return x.temperature; }), hoy = Math.max.apply(null, g), lav = Math.min.apply(null, g), sp = Math.max(hoy - lav, 4), maks = Math.max.apply(null, l.map(function (x) { return x.rain || 0; }).concat([2])), H = 150, s = '', d = '';
    l.forEach(function (x, i) {
      var a = i * bredde + bredde / 2, y = 14 + (hoy - x.temperature) / sp * 62, r = x.rain ? Math.max(5, x.rain / maks * 48) : 0, f = i ? (i - 1) * bredde + bredde / 2 : 0, y0 = i ? 14 + (hoy - l[i - 1].temperature) / sp * 62 : 0;
      if (r) { s += '<rect x="' + (a - bredde * .32).toFixed(1) + '" y="' + (H - r).toFixed(1) + '" width="' + (bredde * .64).toFixed(1) + '" height="' + r.toFixed(1) + '" rx="' + Math.min(7, r / 2).toFixed(1) + '" fill="#5fa8e6"/>'; }
      d += i ? 'C' + (f + bredde / 2) + ' ' + y0.toFixed(1) + ' ' + (f + bredde / 2) + ' ' + y.toFixed(1) + ' ' + a + ' ' + y.toFixed(1) : 'M' + a + ' ' + y.toFixed(1);
    });
    var e = h('div', { 'class': 'vkurve' }); e.innerHTML = '<svg width="' + l.length * bredde + '" height="' + H + '" aria-hidden="true">' + s + '<path d="' + d + '" fill="none" stroke="#e08a00" stroke-width="5" stroke-linecap="round"/></svg>'; return e;
  }
  function dagene() {
    var i = T.iso(T.naa()), l = (v().days || []).filter(function (x) { return x.date > i; }).slice(0, 6);
    return l.length ? h('div', { 'class': 'vdager' }, l.map(function (x) {
      var d = T.fraIso(x.date);
      return h('div', { 'class': 'vdag' }, [h('b', { text: T.stor(T.DAGER[d.getDay()]) }), T.ikon(x.condition), h('span', { 'class': 'vgrader' }, [h('strong', { text: grad(x.high) }), x.low === null ? null : h('span', { text: ' ' + grad(x.low) })]), h('small', { text: x.rain === null || x.rain === undefined ? NAVN[x.condition] || '' : x.rain >= .1 ? mm(x.rain) : 'Tørt' })]);
    })) : null;
  }
  function timene() {
    var l = timer().slice(0, 24), b = T.mobil() ? 62 : 84, n = T.iso(T.naa());
    return l.length ? h('div', { 'class': 'vtimer' }, [h('div', { style: 'width:' + l.length * b + 'px' }, [
      h('div', { 'class': 'vrekke' }, l.map(function (x) { return h('div', { style: 'width:' + b + 'px' }, [T.ikon(x.condition), h('strong', { text: grad(x.temperature) })]); })), kurve(l, b),
      h('div', { 'class': 'vrekke vklokker' }, l.map(function (x, i) { var ny = T.iso(new Date(x.time)) !== n && time(x) === 0; return h('div', { style: 'width:' + b + 'px' }, [h('span', i === 0 && Date.parse(x.time) <= T.naa().getTime() ? { text: 'Nå' } : { raa: window.FOSprak.time(time(x)) }), h('small', { text: ny ? 'I morgen' : '' })]); }))])]) : null;
  }

  // ---------- vinduet ----------
  function vis(alt) {
    var medTimer = timer().length > 0;
    function topp(kids, knapp) { return h('div', { 'class': 'vtopp' }, [h('div', { 'class': 'vhode' }, kids), h('div', { 'class': 'vknapper' }, [knapp, h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Lukk' })])]); }
    function planer() {
      var plass = window.innerHeight * .9 - 380, t = turer(T.mobil() ? 6 : Math.max(2, Math.min(6, Math.floor(plass / 58)))), d = deler(), i = T.iso(T.pluss(T.naa(), 1)), m = (v().days || []).filter(function (x) { return x.date === i; })[0];
      if (m) { d.push({ navn: 'I morgen', c: m.condition, t: m.high, r: m.rain || 0 }); }
      return [topp([h('h2', { text: overskrift() }), under()], h('button', { 'class': 'knapp sterk', onclick: function () { vis(true); }, text: 'Time for time' })), h('div', { 'class': 'vdeler' }, d.map(boks))]
        .concat(t.length ? [h('h3', { text: 'Når dere skal ut' }), h('div', { 'class': 'vturer' }, t.map(rad))] : [dagene()]);
    }
    function detaljer() {
      var n = v().now, i = T.iso(T.naa()), dag = (v().days || []).filter(function (x) { return x.date === i; })[0], p = periode(neste().liste), w = n.wind;
      return [topp([h('div', { 'class': 'vnaa' }, [T.ikon(n.condition), h('strong', { text: grad(n.temperature) }), h('div', null, [h('h2', { text: p ? periodeTekst(p) : NAVN[n.condition] || 'Været' }),
        h('p', { 'class': 'vunder' }, [h('span', { text: dag && dag.rain >= .1 ? mm(dag.rain) + ' i dag' : '' }), h('span', { text: w ? 'Vind ' + w.speed + ' ' + w.unit : '' })])])])], medTimer ? h('button', { 'class': 'knapp sterk', onclick: function () { vis(false); }, text: 'Når dere skal ut' }) : null), timene(), dagene()];
    }
    T.visArk(function () { var b = T.bakgrunn(alt || !medTimer ? detaljer() : planer()); b.firstChild.className += ' vaerark'; return b; });
  }
  /* Gjør været på forsiden til en knapp. Uten værmelding er det bare tekst, som før */
  function trykk(el) {
    if (!el || !har()) { return el; }
    el.className += ' vaerknapp'; el.setAttribute('role', 'button'); el.setAttribute('tabindex', '0'); el.setAttribute('aria-label', T.t('Værmelding') + ': ' + el.textContent);
    el.addEventListener('click', function (e) { e.stopPropagation(); vis(false); });
    el.addEventListener('keydown', function (e) { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); vis(false); } });
    return el;
  }
  return { start: function (t) { T = t; h = T.h; }, vis: vis, trykk: trykk, har: har, dag: function (dag) { return (v().days || []).filter(function (x) { return x.date === dag; })[0] || null; }, grad: grad, navn: function (c) { return NAVN[c] || ''; }, mm: mm };
})();
