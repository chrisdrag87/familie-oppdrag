/* Kalenderen kan vises som dag, uke eller måned. Uka tegnes av hvert utseende. Dag og måned er felles, og får farger og skrift derfra.
   Hver skjerm husker sitt eget valg. */
window.KALENDER = (function () {
  'use strict';
  var T, h, NOKKEL = 'familietavla-kalender', valgt = 'uke', dag = null, mnd = 0, prikk = null, lager = {}, henter = {};
  try { valgt = window.localStorage.getItem(NOKKEL) || 'uke'; } catch (e) { valgt = 'uke'; }
  if (['dag', 'uke', 'maaned'].indexOf(valgt) < 0) { valgt = 'uke'; }

  function idag() { return T.iso(T.naa()); }
  function dagen() { return dag || idag(); }
  function dato(d) { return T.stor(T.DAGER[d.getDay()]) + ' ' + d.getDate() + '. ' + T.MND[d.getMonth()]; }
  function uker(a, b) { return Math.round((T.mandag(b) - T.mandag(a)) / 6048e5); }
  function sorter(a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; }
  function finn(l, d) { return l.filter(function (e) { return (e.all_day ? e.start.slice(0, 10) <= d && d < e.end.slice(0, 10) : T.iso(new Date(e.start)) <= d && d <= T.iso(new Date(Date.parse(e.end) - 1))) && !(e.skip && e.skip.indexOf(d) >= 0); }).sort(sorter); }
  function klokka(d, i) { var n = T.time(d, i); return Math.max(0, Math.min(24, n)); }

  /* Jobb, skole og barnehage står nesten hver dag. De skjuler det man leter etter i en måned */
  var husket = null, faste = null;
  function nokkel(e) { return e.title.toLowerCase() + '|' + e.people.slice().sort().join(','); }
  function fast(e, alle) {
    if (e.school) { return true; }
    if (e.all_day) { return false; }
    if (husket !== alle) {
      var uke = {}; husket = alle; faste = {};
      alle.forEach(function (x) { if (x.all_day) { return; } var s = new Date(x.start), k = nokkel(x) + '|' + T.iso(T.mandag(s)); uke[k] = uke[k] || {}; uke[k][s.getDay()] = 1; if (Object.keys(uke[k]).length >= 4) { faste[nokkel(x)] = 1; } });
    }
    return !!faste[nokkel(e)];
  }

  // ---------- bytte visning og bla ----------
  function husk() { try { window.localStorage.setItem(NOKKEL, valgt); } catch (e) { /* privat vindu: da gjelder valget til siden lastes på nytt */ } }
  function tilUke(d) { T.settUke(uker(T.naa(), T.fraIso(d))); }
  function bytt(v) {
    var fra = valgt, n = T.naa(), start = T.pluss(T.mandag(n), T.uke() * 7);
    if (v === fra) { return; }
    valgt = v; husk();
    // Den dagen, uka eller måneden man så på, er den man kommer til
    if (v === 'dag') { dag = fra === 'maaned' ? prikk : T.uke() ? T.iso(start) : null; if (dag === idag()) { dag = null; } }
    if (v === 'maaned') { var s = fra === 'dag' ? T.fraIso(dagen()) : T.uke() ? T.pluss(start, 3) : n; mnd = (s.getFullYear() - n.getFullYear()) * 12 + s.getMonth() - n.getMonth(); prikk = fra === 'dag' ? dagen() : T.uke() ? T.iso(start) : null; }
    if (v === 'uke' && fra === 'maaned') { tilUke(prikk || idag()); return; }
    if (v === 'dag') { tilUke(dagen()); return; }
    T.tegn();
  }
  function aapne(d) { valgt = 'dag'; husk(); dag = d === idag() ? null : d; tilUke(d); }
  function bla(n) {
    if (valgt === 'uke') { T.bla(n); return; }
    if (valgt === 'dag') { dag = n ? T.iso(T.pluss(T.fraIso(dagen()), n)) : null; if (dag === idag()) { dag = null; } tilUke(dagen()); return; }
    mnd = n ? mnd + n : 0; prikk = null; T.tegn();
  }
  function borte() { return valgt === 'uke' ? T.uke() !== 0 : valgt === 'dag' ? !!dag : mnd !== 0 || (prikk && prikk !== idag()); }
  function valg() {
    var hva = { dag: ['Forrige dag', 'Neste dag'], uke: ['Forrige uke', 'Neste uke'], maaned: ['Forrige måned', 'Neste måned'] }[valgt], start = T.pluss(T.mandag(T.naa()), T.uke() * 7);
    return h('div', { 'class': 'rad ukevalg kvalg' }, [window.PLAN.knapp(null, true),
      h('div', { 'class': 'bytt' }, [['dag', 'Dag'], ['uke', 'Uke'], ['maaned', 'Måned']].map(function (v) { return h('button', { 'class': v[0] === valgt ? 'paa' : '', 'aria-pressed': String(v[0] === valgt), onclick: function () { bytt(v[0]); }, text: v[1] }); })),
      h('div', { 'class': 'kbla' }, [h('button', { 'class': 'knapp', 'aria-label': hva[0], onclick: function () { bla(-1); }, text: '‹' }), h('button', { 'class': 'knapp', disabled: !borte(), onclick: function () { bla(0); }, text: 'I dag' }), h('button', { 'class': 'knapp', 'aria-label': hva[1], onclick: function () { bla(1); }, text: '›' })]),
      h('button', { 'class': 'knapp sterk kpluss', 'aria-label': 'Ny avtale', onclick: function () { T.nyAvtale(valgt === 'dag' ? dagen() : valgt === 'maaned' ? valgtDag() : T.uke() ? T.iso(start) : null); }, text: '+' })]);
  }
  function topp(tittel) { return h('div', { 'class': 'topp ktopp' }, [h('h1', { 'class': 'tittel', text: tittel }), valg()]); }
  function medAar(t, d) { return d.getFullYear() === T.naa().getFullYear() ? t : t + ' ' + d.getFullYear(); }

  // ---------- felles biter ----------
  function hoder(e, maks) { return h('span', { 'class': 'flere' }, e.people.slice(0, maks || 4).map(function (i) { var p = T.person(i); return p ? T.hode(p) : null; })); }
  function rad(e, over) {
    return h('button', { 'class': 'krad' + (over ? ' over' : ''), onclick: function () { T.visAvtale(e); } }, [h('span', { 'class': 'knaa' }, e.all_day ? [h('b', { 'class': 'khel', text: 'Hele dagen' })] : [h('b', { text: T.kl(e.start) }), h('small', { text: 'til ' + T.kl(e.end) })]),
      hoder(e, 3), h('span', { 'class': 'khva' }, [h('b', { text: e.title }), e.place && !e.school ? h('small', { raa: e.place.split(',')[0] }) : null]), T.bil(e)]);
  }
  function vaeret(d) {
    var x = window.VAERET.dag(d); if (!x) { return null; }
    return h('button', { 'class': 'kvaeret', onclick: function () { window.VAERET.vis(false); } }, [T.ikon(x.condition), h('b', { text: window.VAERET.grad(x.high) }), h('span', { text: x.rain >= .1 ? window.VAERET.mm(x.rain) : window.VAERET.navn(x.condition) })]);
  }
  function middag(d) {
    var m = T.st().dinners[d];
    return h('button', { 'class': 'kmid', onclick: function () { T.velgMiddag(d); } }, [h('small', { text: 'Middag kl. ' + T.middagTid(d) }), h('b', { text: m ? m.name : 'Velg middag' })]);
  }

  // ---------- dag: side om side ----------
  function baner(l) {  // avtaler som overlapper, får hver sin halvdel
    var slutt = [], gruppe = [], ferdig = 0;
    function lukk() { gruppe.forEach(function (x) { x.antall = slutt.length; }); gruppe = []; slutt = []; }
    l.sort(function (a, b) { return a.a - b.a || b.b - a.b; }).forEach(function (x) {
      if (x.a >= ferdig) { lukk(); }
      for (x.bane = 0; x.bane < slutt.length && slutt[x.bane] > x.a; x.bane += 1) { /* leter etter en ledig bane */ }
      slutt[x.bane] = x.b; ferdig = Math.max(ferdig, x.b); gruppe.push(x);
    });
    lukk(); return l;
  }
  function dagSide() {
    var d = dagen(), dt = T.fraIso(d), st = T.st(), alle = T.avtaler(d).slice().sort(sorter), n = T.naa(), her = d === idag(), naa = n.getHours() + n.getMinutes() / 60;
    if (T.mobil()) { return dagListe(d, dt, alle, her); }
    var tid = alle.filter(function (e) { return !e.all_day; }), hele = alle.filter(function (e) { return e.all_day; }), m = st.dinners[d], mt = T.middagstid(d);
    var fra = 7, til = 21; tid.forEach(function (e) { fra = Math.min(fra, Math.floor(klokka(e.start, d))); til = Math.max(til, Math.ceil(klokka(e.end, d))); });
    if (her) { til = Math.max(til, Math.min(24, Math.ceil(naa + .2))); }
    var remse = [vaeret(d), T.avfallRad(d, 'kavf')].concat(hele.map(function (e) { return h('button', { 'class': 'kheldag' + (e.red ? ' rod' : ''), onclick: function () { T.visAvtale(e); } }, [e.people.length < st.people.length ? hoder(e) : null, h('b', { text: e.title })]); })).filter(Boolean);
    var hoyde = window.innerHeight - 76 - 88 - (T.drakt === 'kjoleskapet' ? 120 : 102) - (remse.length ? 56 : 0), px = Math.max(26, hoyde / (til - fra)), min = 32 / px;
    function y(t) { return Math.round((t - fra) * px); }
    var kol = st.people.map(function (p) {
      return baner(tid.filter(function (e) { return e.people.indexOf(p.id) >= 0; }).map(function (e) { var a = klokka(e.start, d), b = klokka(e.end, d); return { e: e, a: Math.min(a, til - min), b: Math.max(b, Math.min(a, til - min) + min), ekte: b }; }));
    });
    function boks(p, x) {
      var e = x.e, hh = Math.round((x.b - x.a) * px) - 3, hoy = hh > 58;
      return h('button', { 'class': 'kblokk' + (hoy ? ' hoy' : '') + (her && x.ekte <= naa ? ' over' : ''), style: 'top:' + y(x.a) + 'px;height:' + hh + 'px;left:' + 100 * x.bane / x.antall + '%;width:' + 100 / x.antall + '%', onclick: function (z) { z.stopPropagation(); T.visAvtale(e); } }, [
        h('span', { 'class': 'kfyll', style: 'background:' + p.color }, [h('b', { text: e.title }), h('small', { text: hoy ? T.kl(e.start) + ' til ' + T.kl(e.end) : T.kl(e.start) }), T.bil(e)])]);
    }
    // Middagen går på tvers, og navnet står der det er ledig plass
    var stripe = null;
    if (m) {
      var best = [0, 0], start = 0, i, ledig;
      for (i = 0; i <= kol.length; i += 1) { ledig = i < kol.length && !kol[i].some(function (x) { return x.a < mt + 30 / px && x.b > mt; }); if (!ledig) { if (i - start > best[1] - best[0]) { best = [start, i]; } start = i + 1; } }
      if (best[1] > best[0]) { stripe = h('button', { 'class': 'kmiddag1', style: 'top:' + y(mt) + 'px;height:30px;left:' + 100 * best[0] / kol.length + '%;width:' + 100 * (best[1] - best[0]) / kol.length + '%', onclick: function () { T.velgMiddag(d); } }, [h('span', { raa: T.t('Middag kl. ' + T.middagTid(d)) + ': ' + T.t(m.name) })]); }
      else { remse.unshift(h('button', { 'class': 'kheldag kmat', onclick: function () { T.velgMiddag(d); } }, [h('b', { raa: T.t('Middag kl. ' + T.middagTid(d)) + ': ' + T.t(m.name) })])); }
    }
    var linjer = [], tall = [], t; for (t = Math.ceil(fra / 2) * 2; t <= til; t += 2) { if (t > fra && t < til) { linjer.push(h('i', { 'class': 'ktime', style: 'top:' + y(t) + 'px' })); if (!her || Math.abs(t - naa) * px > 22) { tall.push(h('span', { style: 'top:' + y(t) + 'px', raa: window.FOSprak.time(t) })); } } }
    var viser = her && naa >= fra && naa <= til;
    return h('div', { 'class': 'side flate2 kalside' }, [topp(medAar(dato(dt), dt)), remse.length ? h('div', { 'class': 'kremse' }, remse) : null,
      h('div', { 'class': 'kdagen' + (st.people.length > 5 ? ' mange' : '') }, [
        h('div', { 'class': 'khoder' }, st.people.map(function (p) { var b = T.borte(p, d); return h('div', { 'class': b ? 'ute' : '' }, [T.hode(p), h('span', null, [h('b', { raa: p.name }), b ? h('small', { text: b }) : null])]); })),
        h('div', { 'class': 'krutenett', style: 'height:' + y(til) + 'px' }, [h('div', { 'class': 'ktall' }, tall.concat(viser ? [h('span', { 'class': 'naa1', style: 'top:' + y(naa) + 'px', text: 'nå' })] : [])),
          h('div', { 'class': 'kkol' }, linjer.concat([stripe]).concat(st.people.map(function (p, i) { return h('div', { 'class': 'kperson', 'aria-label': 'Ny avtale for ' + p.name, onclick: function (z) { if (z.target === z.currentTarget) { T.nyAvtale(d, p.id); } } }, kol[i].map(function (x) { return boks(p, x); })); })).concat(viser ? [h('i', { 'class': 'knaalinje', style: 'top:' + y(naa) + 'px' })] : []))])])]);
  }
  // På telefonen blir kolonnene for smale. Der er dagen en liste
  var visFerdig = false;
  function dagListe(d, dt, alle, her) {
    var n = T.naa().getTime(), ferdig = [], naa = [], senere = [], hele = [];
    alle.forEach(function (e) { (e.all_day ? hele : !her ? senere : Date.parse(e.end) <= n ? ferdig : Date.parse(e.start) <= n ? naa : senere).push(e); });
    function del(t, l, over) { return l.length ? [t ? h('h2', { text: t }) : null].concat(l.map(function (e) { return rad(e, over); })) : []; }
    var liste = del('', hele).concat(del('Nå', naa)).concat(del(her ? 'Senere i dag' : '', senere));
    if (ferdig.length) { liste.push(h('button', { 'class': 'knapp kferdig', 'aria-expanded': String(visFerdig), onclick: function () { visFerdig = !visFerdig; T.tegn(); }, text: 'Ferdig i dag: ' + ferdig.length })); if (visFerdig) { liste = liste.concat(del('', ferdig, true)); } }
    if (!alle.length) { liste.push(h('p', { 'class': 'svak', text: 'Ingen avtaler.' })); }
    return h('div', { 'class': 'side flate2 kalside' }, [topp(dato(dt)), h('div', { 'class': 'kfliser' }, [vaeret(d), middag(d)]), h('div', { 'class': 'kliste' }, [T.avfallRad(d, 'kavf')].concat(liste))]);
  }

  // ---------- måned og dag ----------
  function forste() { var n = T.naa(); return new Date(n.getFullYear(), n.getMonth() + mnd, 1); }
  function valgtDag() { return prikk || (mnd ? T.iso(forste()) : idag()); }
  function hent(a) {
    var x = lager[a]; if (henter[a] || (x && Date.now() - x.tid < 60000)) { return; }
    henter[a] = true;
    T.call('maaned?fra=' + a).then(function (j) {
      j.events.forEach(function (e) { if (!e.people.length) { e.alle = true; e.people = T.st().people.map(function (p) { return p.id; }); } });
      delete henter[a]; lager[a] = { tid: Date.now(), d: j }; Object.keys(lager).forEach(function (k) { if (Date.now() - lager[k].tid > 6e5) { delete lager[k]; } });
      if (T.fane() === 'kalender' && valgt === 'maaned') { T.tegn(); }
    }, function (e) { lager[a] = { tid: Date.now() - 45000, d: (x || {}).d }; delete henter[a]; T.si(e.kode ? e.message : 'Får ikke kontakt med Home Assistant. Prøver igjen.', true); });
  }
  // Ferier og røde dager varer i dagevis, og jobb og skole kommer hver dag. De har ingen prikk
  function prikker(l, alle) {
    var folk = [], st = T.st();
    l.forEach(function (e) { if (e.red || e.mark || e.free || fast(e, alle)) { return; } e.people.forEach(function (i) { if (folk.indexOf(i) < 0) { folk.push(i); } }); });
    return st.people.filter(function (p) { return folk.indexOf(p.id) >= 0; });
  }
  function maanedSide() {
    var f = forste(), start = T.mandag(f), a = T.iso(start), v = valgtDag(), data = (lager[a] || {}).d, alle = data ? data.events : [], ruter = [h('span')], i, u, st = T.st(), nn = idag(), antall = T.pluss(start, 35).getMonth() === f.getMonth() ? 6 : 5, smal = T.mobil();
    hent(a);
    for (i = 0; i < 7; i += 1) { ruter.push(h('b', { 'class': 'mdnavn', raa: smal ? T.KORT[i] : T.stor(T.DAGER[(i + 1) % 7]).slice(0, 3) })); }
    for (u = 0; u < antall; u += 1) {
      ruter.push(h('span', { 'class': 'mukenr', title: 'Uke ' + T.ukenr(T.pluss(start, u * 7)), text: String(T.ukenr(T.pluss(start, u * 7))) }));
      for (i = 0; i < 7; i += 1) {
        (function (x) {
          var d = T.iso(x), l = finn(alle, d), p = prikker(l, alle), rod = l.filter(function (e) { return e.red; })[0];
          ruter.push(h('button', { 'class': 'mrute' + (x.getMonth() !== f.getMonth() ? ' annen' : '') + (d === nn ? ' idag' : '') + (d === v ? ' valgt' : '') + (rod || x.getDay() === 0 ? ' rod' : ''), 'aria-pressed': String(d === v), 'aria-label': dato(x) + (p.length ? ', ' + T.navn(p.map(function (y) { return y.id; })) : ''), onclick: function () { prikk = d; T.tegn(); } }, [
            h('span', { raa: String(x.getDate()) }), h('span', { 'class': 'mprikker' }, p.slice(0, 5).map(function (y) { return h('i', { style: 'background:' + y.color }); }))]));
        })(T.pluss(start, u * 7 + i));
      }
    }
    var vd = T.fraIso(v), l = finn(alle, v), egne = l.filter(function (e) { return !fast(e, alle); }), vanlig = l.filter(function (e) { return fast(e, alle); }).map(function (e) { return T.t(e.title); }).filter(function (x, n, y) { return y.indexOf(x) === n; }).map(function (x, n) { return n ? T.liten(x) : x; });
    var dunker = data ? data.waste.filter(function (x) { return x.date === v; }) : [], m = st.dinners[v];
    var panel = h('div', { 'class': 'mdagen' }, [h('h2', { text: dato(vd) }), h('div', { 'class': 'mliste' }, egne.map(function (e) { return rad(e); })
      .concat(vanlig.length ? [h('p', { 'class': 'mvanlig' }, [h('span', { raa: vanlig.join(', ') })])] : []).concat(data && !l.length ? [h('p', { 'class': 'svak', text: 'Ingen avtaler.' })] : []).concat(!data ? [h('p', { 'class': 'svak', role: 'status', text: 'Laster …' })] : [])
      .concat(dunker.length ? [h('div', { 'class': 'kavf medDunk' }, dunker.map(function (x) { return T.dunk(x); }).concat([h('span', { text: T.dunkNavn(dunker) })]))] : [])
      .concat([vaeret(v), m ? h('button', { 'class': 'kmid', onclick: function () { T.velgMiddag(v); } }, [h('small', { text: 'Middag kl. ' + T.middagTid(v) }), h('b', { text: m.name })]) : null])),
      h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', onclick: function () { aapne(v); }, text: 'Åpne dagen' }), h('button', { 'class': 'knapp sterk', onclick: function () { T.nyAvtale(v); }, text: 'Ny avtale' })])]);
    var gjemt = alle.some(function (e) { return fast(e, alle); });
    return h('div', { 'class': 'side flate2 kalside' }, [topp(medAar(T.stor(T.MND[f.getMonth()]), f)), h('div', { 'class': 'mdeler' }, [
      h('div', { 'class': 'market' }, [h('div', { 'class': 'mnett uker' + antall }, ruter), h('div', { 'class': 'mfolk' }, st.people.map(function (p) { return h('span', null, [h('i', { style: 'background:' + p.color }), h('span', { raa: p.name })]); }).concat(gjemt ? [h('small', { text: 'Jobb og skole har ikke prikk' })] : []))]), panel])]);
  }

  return {
    start: function (t) { T = t; h = T.h; setInterval(function () { if (T.fane() === 'kalender' && valgt === 'maaned' && T.ledig()) { hent(T.iso(T.mandag(forste()))); } }, 20000); },
    egen: function () { return valgt === 'dag' ? dagSide() : valgt === 'maaned' ? maanedSide() : null; },
    valg: valg, fast: fast, nullstill: function () { dag = null; prikk = null; mnd = 0; visFerdig = false; }, glem: function () { Object.keys(lager).forEach(function (k) { lager[k].tid = 0; }); }
  };
})();
