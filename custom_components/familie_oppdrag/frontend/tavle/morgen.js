/* I morgen-kortet: det som mangler før dere er klare til i morgen. Vises om kvelden, øverst ved huskelista. Safari 12. */
window.MORGEN = (function () {
  'use strict';
  var T, h, FRA = 18;
  var PIL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 5l7 7-7 7" fill="none" stroke="currentColor" stroke-width="3" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var HAKE = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.500 12.500l4.500 4.500 9-10" fill="none" stroke="#fff" stroke-width="3.500" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  function dato() { return T.pluss(T.naa(), 1); }
  function dag() { return T.iso(dato()); }
  function vises() { return T.naa().getHours() >= FRA; }
  function ventende() { return T.avtaler(dag()).filter(function (e) { return !e.all_day && !e.school && e.trip && e.trip.need && !e.trip.who; }); }
  function dunker() { return (T.st().pickup || []).filter(function (a) { return a.date === dag(); }); }
  // Bare de som bruker middagsplanen, får vite at den mangler
  function middagen() { var d = T.st().dinners, i; if (d[dag()]) { return false; } for (i in d) { if (d[i]) { return true; } } return false; }
  function mangler() {
    var st = T.st(), l = [], sekk = (st.pack[dag()] || []).filter(function (x) { return !x.done; }).length, n = ventende().length;
    if (n) { l.push(n === 1 ? 'sjåfør' : n + ' sjåfører'); }
    if (middagen()) { l.push('middag'); }
    if (sekk) { l.push(sekk === 1 ? '1 ting i sekken' : sekk + ' ting i sekken'); }
    if (dunker().length && !st.bins_out) { l.push('søpla ut'); }
    return l;
  }
  function tegnet(klasse, svg) { var s = h('span', { 'class': klasse, 'aria-hidden': 'true' }); s.innerHTML = svg; return s; }
  /* Én linje på forsiden */
  function rad() {
    if (!vises()) { return null; }
    var l = mangler();
    return h('button', { 'class': 'mklar' + (l.length ? '' : ' alt'), onclick: function () { T.visArk(arket); } }, [l.length ? h('span', { 'class': 'mtall', text: String(l.length) }) : tegnet('mtall', HAKE),
      h('span', { 'class': 'mtekst' }, [h('b', { text: l.length ? 'Klar til i morgen?' : 'Alt er klart til i morgen' }), l.length ? h('small', null, l.map(function (x, i) { return h('span', { text: (i ? ', ' : '') + (i ? T.t(x) : T.stor(T.t(x))) }); })) : null]), tegnet('mpil', PIL)]);
  }
  function sett(e, p) { e.trip.who = p.id; e.trip.name = p.name; T.tegn(); T.gjor('trip/driver', { title: e.title, people: e.alle ? [] : e.people, start: e.start, who: p.id }, 'Lagret.'); }
  function arket() {
    var d = dato(), i = dag(), st = T.st(), sekk = st.pack[i] || [], bins = dunker();
    var voksne = st.people.filter(function (p) { return !p.kid && !p.school; }), turer = T.avtaler(i).filter(function (e) { return !e.all_day && !e.school && e.trip && e.trip.need; }), m = st.dinners[i], bruker = !!m || middagen();
    function del(tittel, kids) { return kids.length ? [h('p', { 'class': 'ledetekst', text: tittel })].concat(kids) : []; }
    return T.bakgrunn([h('div', { 'class': 'mark' }, [h('h2', { 'class': 'stor', text: mangler().length ? 'Klar til i morgen?' : 'Alt er klart til i morgen' }), h('p', { 'class': 'svak', text: T.stor(T.DAGER[d.getDay()]) + ' ' + d.getDate() + '. ' + T.MND[d.getMonth()] })]
      .concat(del('Hvem kjører?', turer.map(function (e) {
        var hvem = e.people.map(T.person).filter(Boolean)[0];
        return h('div', { 'class': 'mtur' }, [hvem ? T.hode(hvem) : null, h('span', { 'class': 'mtekst' }, [h('b', { text: e.title }), h('small', { text: 'kl. ' + T.kl(e.start) })]), h('span', { 'class': 'valg' }, voksne.map(function (p) { return h('button', { 'class': e.trip.who === p.id ? 'paa' : '', 'aria-pressed': String(e.trip.who === p.id), onclick: function () { sett(e, p); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), p.name]); }))]);
      })))
      .concat(del('Middag', !bruker ? [] : [h('button', { 'class': 'mtur', onclick: function () { T.byttMiddag(i); } }, [T.rettbilde(m), h('span', { 'class': 'mtekst' }, [h('b', { text: m ? m.name : 'Velg middag' }), m && m.cook ? h('small', { text: m.cook + ' lager' }) : null]), tegnet('mpil', PIL)])]))
      .concat(del('I sekken', T.huskeRader({ imorgen: true, dag: i })))
      .concat(del('Søpla', !bins.length ? [] : [h('button', { 'class': 'huskes' + (st.bins_out ? ' gjort' : ''), role: 'checkbox', 'aria-checked': String(!!st.bins_out), onclick: function () { st.bins_out = !st.bins_out; T.tegn(); T.gjor('remember/done', { date: i, id: 'dunker', done: st.bins_out }); } }, bins.slice(0, 3).map(T.dunk).concat([h('span', { 'class': 'huskt', text: T.dunkNavn(bins) }), h('i', { 'class': 'hake', 'aria-hidden': 'true' })]))]))
      .concat([h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: T.lukk, text: 'Lukk' }), h('button', { 'class': 'knapp', onclick: function () { T.nyHusk(i); }, text: 'Husk noe' })])]))]);
  }
  return { start: function (t) { T = t; h = T.h; }, vises: vises, rad: rad, mangler: mangler };
})();
