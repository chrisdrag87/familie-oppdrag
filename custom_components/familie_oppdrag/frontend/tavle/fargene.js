/* Fargene: hver person har sin egen farge fra topp til bunn. Alt som gjelder deg, står i din. */
window.DRAKT = (function () {
  'use strict';
  function lys(c) { var v = [1, 3, 5].map(function (i) { var x = parseInt(c.substr(i, 2), 16) / 255; return x <= .03928 ? x / 12.92 : Math.pow((x + .055) / 1.055, 2.4); }); return .2126 * v[0] + .7152 * v[1] + .0722 * v[2] > .36; }
  function stil(p) { return 'background-color:' + p.color + ';color:' + (lys(p.color) ? '#16130f' : '#fff'); }
  function kl(T, e) { return e.all_day ? 'Hele dagen' : T.kl(e.start) + '–' + T.kl(e.end); }
  return {
    ikoner: true,
    idag: function (T) {
      var h = T.h, st = T.st(), v = T.valgtDag(), n = T.naa(), husk = T.husk(v), m = st.dinners[v.dag], v0 = st.weather.now, b = T.beskjeder(), ned = T.viktigst();
      T.gleder().filter(function (x) { return x === ned || b.length < 2; }).forEach(function (x) { b.push({ fet: x.name, tekst: T.omDager(x.days) }); });
      var vaer = st.weather.hours.filter(function (x) { var d = new Date(x.time), t = d.getHours(); return T.iso(d) === v.dag && (v.imorgen ? t >= 8 : t > n.getHours()) && t % 2 === 0 && t <= 22; }).slice(0, window.innerWidth > 1100 ? 5 : 3);
      return h('div', { 'class': 'side' + (st.stops.length ? ' medbuss' : '') }, [
        h('div', { 'class': 'topp' }, [h('div', { 'class': 'bunnjust' }, [h('div', { 'class': 'klokke', id: 'klokke', raa: T.klokka(n) }), h('div', { 'class': 'dato' }, [T.stor(T.DAGER[n.getDay()]), h('small', { text: n.getDate() + '. ' + T.MND[n.getMonth()] }), h('span', { 'class': 'ukenr', text: 'Uke ' + T.ukenr(n) })])]),
          window.VAERET.trykk(h('div', { 'class': 'vaeret' }, [v0 && !v.imorgen ? h('div', null, [T.ikon(v0.condition), h('b', { text: Math.round(v0.temperature) + '°' }), h('span', { text: 'nå' })]) : null].concat(vaer.map(function (x) { return h('div', null, [T.ikon(x.condition), h('b', { text: Math.round(x.temperature) + '°' }), h('span', { text: 'kl. ' + T.to(new Date(x.time).getHours()) })]); })))), h('div', { 'class': 'oppvalg' }, [window.PLAN.knapp(), T.bytter()])]),
        h('div', { 'class': 'soyler' + (st.people.length > 5 ? ' mange' : '') }, st.people.map(function (p) {
          var alle = T.avtaler(v.dag).filter(function (e) { return e.people.indexOf(p.id) >= 0; }), igjen = T.videre(v.dag, !v.imorgen).filter(function (e) { return e.people.indexOf(p.id) >= 0; }), mine = husk.liste.filter(function (x) { return x.person === p.id; });
          var gjort = alle.filter(function (e) { return igjen.indexOf(e) < 0; });
          return h('section', { 'class': 'soyle', style: stil(p) }, [
            h('div', { 'class': 'hvemer' }, [T.hode(p), h('div', null, [h('h2', { text: p.name }), h('span', { text: T.borte(p, v.dag) ? T.borte(p, v.dag) : v.imorgen || p.home === undefined || p.home === null ? '' : p.home ? 'Hjemme' : p.where || 'Ute' })])]),
            h('div', { 'class': 'saker' }, (igjen.length ? igjen.map(function (e) { return h('button', { 'class': 'sak', onclick: function () { T.visAvtale(e); } }, [h('b', { text: e.title }), h('span', { text: kl(T, e) }), T.bil(e)]); }) : [h('p', { 'class': 'fri', text: v.imorgen ? 'Fri hele dagen' : 'Fri resten av dagen' })])
              .concat(gjort.length ? [h('p', { 'class': 'gjort', text: 'Ferdig: ' + gjort.map(function (e) { return e.title.charAt(0).toLowerCase() + e.title.slice(1); }).join(', ') })] : [])),
            mine.length ? h('div', { 'class': 'huskelapp' }, [h('span', { text: husk.tittel })].concat(mine.map(function (x) { return h('button', { 'class': x.done ? 'gjort1' : '', role: 'checkbox', 'aria-checked': String(x.done), onclick: function () { x.done = !x.done; T.gjor('remember/done', { date: husk.dag, id: x.id, done: x.done }); T.tegn(); } }, [h('b', { text: x.text })]); }))) : null,
            h('button', { 'class': 'leggtil', 'aria-label': 'Ny avtale for ' + p.name, onclick: function () { T.nyAvtale(v.dag, p.id); }, text: '+' })
          ]);
        })),
        T.bussrad(T.mobil() ? 2 : 3),
        h('div', { 'class': 'baand' }, [h('button', { 'class': 'mida', onclick: function () { T.velgMiddag(v.dag); } }, [T.rettbilde(m), h('span', null, [h('small', { text: 'Middag kl. ' + T.middagTid(v.dag) }), h('b', { text: m ? m.name : 'Velg middag' }), m && m.cook ? h('small', { text: m.cook + ' lager' }) : null, T.startTid(v.dag) ? h('small', { 'class': 'mstart', text: T.startTid(v.dag) }) : null])]),
          h('div', { 'class': 'nytt' }, [window.MORGEN.rad()].concat(husk.liste.filter(function (x) { return !x.person; }).map(function (x) { return { fet: 'Husk:', tekst: x.text }; }).concat(b).map(function (x) { return T.beskjed(x); }))), h('button', { 'class': 'knapp', onclick: function () { T.nyHusk(husk.dag); }, text: 'Husk noe' })])
      ]);
    },
    kalender: function (T) {
      var h = T.h, st = T.st(), start = T.pluss(T.mandag(T.naa()), T.uke() * 7), idag = T.iso(T.naa()), dager = [0, 1, 2, 3, 4, 5, 6].map(function (i) { return T.pluss(start, i); });
      if (T.mobil() && !T.uke()) { dager = dager.filter(function (d) { return T.iso(d) >= idag; }); }
      function celle(p, d) {
        var dag = T.iso(d), l = T.avtaler(dag).filter(function (e) { return e.people.indexOf(p.id) >= 0; }).sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; });
        return h('div', { 'class': 'celle' + (dag === idag ? ' idag' : dag < idag ? ' forbi' : ''), style: 'background-color:' + p.color, onclick: function (e) { if (e.target === e.currentTarget) { T.nyAvtale(dag, p.id); } } }, l.map(function (e) { return h('button', { onclick: function () { T.visAvtale(e); } }, [h('b', { text: e.title }), h('span', { text: e.all_day ? 'Hele dagen' : T.kl(e.start) }), T.bil(e)]); }));
      }
      var topp = h('div', { 'class': 'topp ktopp' }, [h('h1', { 'class': 'tittel', text: 'Uke ' + T.ukenr(start) }), T.ukevalg()]);
      if (T.mobil()) {
        return h('div', { 'class': 'side' }, [topp].concat(dager.map(function (d) { return h('div', { 'class': 'mdag' }, [h('h2', { text: T.stor(T.DAGER[d.getDay()]) + ' ' + d.getDate() + '.' })].concat(st.people.filter(function (p) { return T.avtaler(T.iso(d)).some(function (e) { return e.people.indexOf(p.id) >= 0; }); }).map(function (p) { return h('div', { 'class': 'mrad', style: stil(p) }, [T.hode(p), celle(p, d)]); }))); })));
      }
      return h('div', { 'class': 'side' }, [topp, h('div', { 'class': 'matrise' }, [h('div', { 'class': 'mhode' }, [h('div')].concat(dager.map(function (d) {
        var dag = T.iso(d);
        return h('div', { 'class': dag === idag ? 'idag' : '' }, [h('span', { text: T.stor(T.DAGER[d.getDay()]) }), h('b', { text: String(d.getDate()) }), T.avfallRad(dag, 'mavf')]);
      })))].concat(st.people.map(function (p) { return h('div', { 'class': 'mlinje', style: stil(p) }, [h('div', { 'class': 'mnavn' }, [T.hode(p), h('b', { text: p.name })])].concat(dager.map(function (d) { return celle(p, d); }))); })))]);
    }
  };
})();
