/* Døgnet: hele dagen som en rund klokke. Midnatt nederst, middag øverst, og en ring for hver person. */
window.DRAKT = (function () {
  'use strict';
  var valgt = null;
  function lysne(c) { return '#' + [1, 3, 5].map(function (i) { var x = parseInt(c.substr(i, 2), 16); return ('0' + Math.round(x + (255 - x) * .34).toString(16)).slice(-2); }).join(''); }
  function pkt(r, t) { var a = (t / 24 * 360 + 90) * Math.PI / 180; return [300 + r * Math.cos(a), 300 + r * Math.sin(a)]; }
  function r1(x) { return Math.round(x * 10) / 10; }
  function bue(r, a, b) { var p = pkt(r, a), q = pkt(r, b); return 'M' + r1(p[0]) + ' ' + r1(p[1]) + 'A' + r + ' ' + r + ' 0 ' + (b - a > 12 ? 1 : 0) + ' 1 ' + r1(q[0]) + ' ' + r1(q[1]); }

  function skive(T, dag, stor, erIdag) {
    var st = T.st(), n = st.people.length, o = '<svg viewBox="' + (stor ? '-34 -34 668 668' : '40 40 520 520') + '" aria-hidden="true">', ytre = stor ? 236 : 236, bredde = stor ? Math.min(25, 118 / n) : 26, steg = bredde + (stor ? 6 : 8), t = T.naa().getHours() + T.naa().getMinutes() / 60, i, p;
    if (stor) {
      // dag og natt
      o += '<path d="' + bue(268, 7, 19.500) + '" stroke="#ffd98a" stroke-width="5" fill="none" stroke-linecap="round"/><path d="' + bue(268, 19.9, 24) + bue(268, 0, 6.6) + '" stroke="#4a4f86" stroke-width="5" fill="none" stroke-linecap="round"/>';
      for (i = 0; i < 24; i += 1) { p = pkt(256, i); var q = pkt(i % 6 ? 251 : 247, i); o += '<path d="M' + r1(p[0]) + ' ' + r1(p[1]) + 'L' + r1(q[0]) + ' ' + r1(q[1]) + '" stroke="#7d82b8" stroke-width="' + (i % 6 ? 1.500 : 3) + '"/>'; }
    }
    // middagen går på tvers av alle ringene
    var m0 = T.middagstid(dag), inn = ytre - steg * n + bredde / 2 - 2, a1 = pkt(ytre + bredde / 2 + 4, m0), a2 = pkt(ytre + bredde / 2 + 4, m0 + 1), a3 = pkt(inn, m0 + 1), a4 = pkt(inn, m0), R = ytre + bredde / 2 + 4;
    st.people.forEach(function (pe, nr) { o += '<circle cx="300" cy="300" r="' + (ytre - steg * nr) + '" fill="none" stroke="#2b2f59" stroke-width="' + bredde + '"/>'; });
    if (st.dinners[dag]) { o += '<path d="M' + a1 + 'A' + R + ' ' + R + ' 0 0 1 ' + a2 + 'L' + a3 + 'A' + inn + ' ' + inn + ' 0 0 0 ' + a4 + 'z" fill="#ffc857" opacity=".5"/>'; }
    st.people.forEach(function (pe, nr) {
      var r = ytre - steg * nr, f = lysne(pe.color);
      T.avtaler(dag).filter(function (e) { return e.people.indexOf(pe.id) >= 0; }).forEach(function (e, k) {
        var a = e.all_day ? 7 : T.time(e.start, dag), b = e.all_day ? 21 : T.time(e.end, dag), id = 'r' + nr + '-' + k, len = (b - a) / 24 * 2 * Math.PI * r, forbi = erIdag && !e.all_day && b < t, pynt = bredde / 2 / r * 24 / (2 * Math.PI);
        if (b - a < .05) { return; }
        o += '<path id="' + id + '" d="' + bue(r, a + Math.min(pynt, (b - a) / 3), b - Math.min(pynt, (b - a) / 3)) + '" stroke="' + f + '" stroke-width="' + bredde + '" stroke-linecap="round" fill="none" opacity="' + (e.all_day ? .35 : forbi ? .42 : 1) + '"/>';
        // tekst bare der den kan leses fra venstre mot høyre
        if (stor && len > T.t(e.title).length * 9.500 + 14 && a >= 5.5 && a < 16) { o += '<path id="t' + id + '" d="' + bue(r - 5.500, a + pynt * .9, b) + '" fill="none"/><text font-size="17" font-weight="700" fill="' + (forbi ? '#fff' : '#14162b') + '"><textPath xlink:href="#t' + id + '">' + T.esc(T.t(e.title)) + '</textPath></text>'; }
      });
    });
    if (erIdag) { p = pkt(ytre + (stor ? 38 : 26), t); var c = pkt(inn - 4, t); o += '<path d="M' + r1(c[0]) + ' ' + r1(c[1]) + 'L' + r1(p[0]) + ' ' + r1(p[1]) + '" stroke="#fff" stroke-width="' + (stor ? 4 : 9) + '" stroke-linecap="round"/>' + (stor ? '<circle cx="' + r1(p[0]) + '" cy="' + r1(p[1]) + '" r="9" fill="#fff"/>' : ''); }
    if (stor) {
      st.weather.hours.filter(function (w) { var d = new Date(w.time), k = d.getHours(); return T.iso(d) === dag && [8, 10, 14, 16, 20].indexOf(k) >= 0; }).forEach(function (w) {
        var k = new Date(w.time).getHours(), a = pkt(307, k); o += '<g transform="translate(' + r1(a[0] - 15) + ' ' + r1(a[1] - 25) + ') scale(1.250)">' + (T.IK[T.VAER[w.condition]] || T.IK.sky) + '</g><text x="' + r1(a[0]) + '" y="' + r1(a[1] + 22) + '" text-anchor="middle" font-size="17" font-weight="600" fill="#f3f1ff">' + Math.round(w.temperature) + '°</text>';
      });
      [[0, '24'], [6, '06'], [12, '12'], [18, '18']].forEach(function (x) { { var a = pkt(290, x[0]); o += '<text x="' + a[0] + '" y="' + (a[1] + 6) + '" text-anchor="middle" font-size="17" fill="#a9abd0">' + x[1] + '</text>'; } });
    }
    return o + '</svg>';
  }
  function linje(T, e) {
    var h = T.h;
    return h('button', { 'class': 'lin', onclick: function () { T.visAvtale(e); } }, [h('span', { 'class': 'pr', style: 'background-image:' + T.striper(e.people) }), h('span', { 'class': 'kl1', text: e.all_day ? 'Hele' : T.kl(e.start) }), h('span', { 'class': 'hva' }, [h('b', { text: e.title }), h('small', { text: T.stor(T.navn(e.people) || 'Familien') + (e.all_day ? '' : ', til ' + T.kl(e.end)) })]), T.bil(e)]);
  }
  return {
    ikoner: true,
    idag: function (T) {
      var h = T.h, st = T.st(), v = T.valgtDag(), n = T.naa(), m = st.dinners[v.dag], husk = T.husk(v), l = T.videre(v.dag, !v.imorgen), besk = T.beskjeder(), ned = T.viktigst(), buss = T.bussrad(2), plass = !buss || window.innerHeight > 850 || T.mobil() ? 5 : T.hentes().length ? 2 : 3;
      T.gleder().filter(function (x) { return x === ned || besk.length < 2; }).forEach(function (x) { besk.push({ fet: x.name, tekst: T.omDager(x.days) }); });
      return h('div', { 'class': 'side dognet' }, [
        h('div', { 'class': 'skiva' + (st.people.length > 5 ? ' mange' : '') }, [T.svg(skive(T, v.dag, true, !v.imorgen)), h('div', { 'class': 'midt' }, [h('div', { 'class': 'klokke', id: 'klokke', raa: T.klokka(n) }), h('div', { text: v.imorgen ? 'viser i morgen' : T.DAGER[n.getDay()] }), h('div', { text: v.imorgen ? T.DAGER[v.dato.getDay()] : n.getDate() + '. ' + T.MND[n.getMonth()] }), h('span', { 'class': 'ukenr', text: 'Uke ' + T.ukenr(v.dato) })])]),
        h('div', { 'class': 'ved' }, [
          h('div', { 'class': 'vedtopp' }, [window.VAERET.trykk(st.weather.now ? h('span', { 'class': 'dvaer' }, [T.ikon(st.weather.now.condition), h('b', { text: Math.round(st.weather.now.temperature) + '°' })]) : null), window.PLAN.knapp(), T.bytter()]),
          h('div', { 'class': 'folk' }, st.people.map(function (p) { return h('div', { 'class': !v.imorgen && p.home === false || T.borte(p, v.dag) ? 'ute' : '' }, [h('i', { style: 'background:' + lysne(p.color) + ';border-color:' + lysne(p.color) }), h('b', { text: p.name }), h('small', { text: T.borte(p, v.dag) ? T.borte(p, v.dag) : v.imorgen || p.home === undefined || p.home === null ? '' : p.home ? 'Hjemme' : p.where || 'Ute' })]); })),
          h('div', { 'class': 'linjer' }, l.length ? l.slice(0, plass).map(function (e) { return linje(T, e); }).concat(l.length > plass ? [h('button', { 'class': 'lenke', onclick: function () { T.bytt('kalender'); }, text: 'Og ' + (l.length - plass) + ' til' })] : []) : [h('p', { 'class': 'rolig', text: 'Ingen flere avtaler i dag.' })]),
          h('button', { 'class': 'mid2', onclick: function () { T.velgMiddag(v.dag); } }, [T.rettbilde(m), h('span', null, [h('small', { text: 'Middag kl. ' + T.middagTid(v.dag) + (m && m.cook ? ', ' + m.cook + ' lager' : '') }), h('b', { text: m ? m.name : 'Velg middag' }), T.startTid(v.dag) ? h('small', { 'class': 'mstart', text: T.startTid(v.dag) }) : null])]),
          buss, T.huskeTopp(v), h('div', { 'class': 'huskene' }, T.huskeRader(v)), h('div', { 'class': 'smaatt' }, [].concat(besk.map(function (x) { return T.beskjed(x); })))
        ])]);
    },
    kalender: function (T) {
      var h = T.h, start = T.pluss(T.mandag(T.naa()), T.uke() * 7), idag = T.iso(T.naa()), slutt = T.iso(T.pluss(start, 6)), dag = valgt && valgt >= T.iso(start) && valgt <= slutt ? valgt : T.uke() ? T.iso(start) : idag, d0 = null;
      var ringer = [0, 1, 2, 3, 4, 5, 6].map(function (i) {
        var d = T.pluss(start, i), x = T.iso(d); if (x === dag) { d0 = d; }
        if (T.mobil() && x < idag && !T.uke()) { return null; }
        return h('button', { 'class': 'mini' + (x === dag ? ' paa' : x < idag ? ' forbi' : ''), 'aria-pressed': String(x === dag), onclick: function () { valgt = x; T.tegn(); } }, [h('span', { text: x === idag ? 'I dag' : T.stor(T.DAGER[d.getDay()]) }), h('span', { 'class': 'ring' }, [T.svg(skive(T, x, false, x === idag)), h('b', { text: String(d.getDate()) })])]);
      });
      var l = T.avtaler(dag).slice().sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; }), m = T.st().dinners[dag];
      return h('div', { 'class': 'side uka' }, [h('div', { 'class': 'topp ktopp' }, [h('h1', { 'class': 'tittel', text: 'Uke ' + T.ukenr(start) }), T.ukevalg()]), h('div', { 'class': 'minier' }, ringer),
        h('div', { 'class': 'dagen1' }, [h('div', { 'class': 'dtopp' }, [h('h2', { 'class': 'stor', text: T.stor(T.DAGER[d0.getDay()]) + ' ' + d0.getDate() + '. ' + T.MND[d0.getMonth()] }), h('span', { text: m ? 'Middag: ' + m.name : '' }), T.avfallRad(dag, 'davf'), h('button', { 'class': 'knapp', onclick: function () { T.nyAvtale(dag); }, text: 'Legg til denne dagen' })]), h('div', { 'class': 'linjer to' }, l.length ? l.map(function (e) { return linje(T, e); }) : [h('p', { 'class': 'rolig', text: 'Ingen avtaler.' })])])]);
    }
  };
})();
