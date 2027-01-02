/* Kjøleskapet: dagen henger på kjøleskapsdøra. Alle har sin egen magnet, og bildene til familien henger der også. */
window.DRAKT = (function () {
  'use strict';
  var TALL = ['#d63b2f', '#1f6fb8', '#1f6fb8', '#e0980c', '#2b8a4b'], bilde = { liste: null, nr: 0, url: '', id: '', tid: 0 };
  function magnet(T, farge) { return T.h('i', { 'class': 'mag', style: 'background-color:' + farge, 'aria-hidden': 'true' }); }
  // Bokstaven i navnet er magneten. Har to den samme, eller har noen et bilde, brukes hodet
  function hvem(T, p) {
    var like = T.st().people.filter(function (x) { return x.name.charAt(0).toUpperCase() === p.name.charAt(0).toUpperCase(); }).length;
    return like > 1 || p.photo ? T.hode(p, 'magnet') : T.h('b', { 'class': 'bokstav', style: 'color:' + p.color, 'aria-hidden': 'true', raa: p.name.charAt(0).toUpperCase() });
  }
  function klokka(T, n) { return T.klokka(n).split('').map(function (c, i) { return T.h('span', { 'class': 'tall' + i + (c === ':' ? ' kolon' : ''), style: 'color:' + (c === ':' ? '#26343a' : TALL[(i + (T.klokka(n).length < 5 ? 1 : 0)) % 5]), raa: c }); }); }
  var FAT = '<svg viewBox="0 0 220 132" aria-hidden="true"><ellipse cx="110" cy="70" rx="92" ry="52" fill="#fff" stroke="#2f6da3" stroke-width="5"/><ellipse cx="110" cy="68" rx="68" ry="35" fill="none" stroke="#9cc0dd" stroke-width="4"/><path d="M10 34v68M4 34v16c0 10 13 10 13 0V34M210 102V34c-9 9-9 30 0 32" fill="none" stroke="#5a6a70" stroke-width="4.500" stroke-linecap="round" stroke-linejoin="round"/></svg>';
  var TEGNING = '<svg viewBox="0 0 198 158" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 128c30-7 60 5 95-1s60 4 95-2" stroke="#4c9b50" stroke-width="9"/><circle cx="170" cy="24" r="13" stroke="#f0a512" stroke-width="7"/><path d="M170 48v8M146 26h-8M152 42l-6 6" stroke="#f0a512" stroke-width="5"/><path d="M24 120V70l38-32 38 32v50z" stroke="#d63b2f" stroke-width="6"/><path d="M52 120V92h20v28" stroke="#7a4a22" stroke-width="5"/><path d="M34 80h12v12H34zM78 80h12v12H78z" stroke="#1f6fb8" stroke-width="4"/><g stroke="#26343a" stroke-width="4"><circle cx="122" cy="82" r="8"/><path d="M122 90v20M112 98h20M122 110l-7 14M122 110l7 14"/><circle cx="148" cy="88" r="7"/><path d="M148 95v17M139 102h18M148 112l-6 12M148 112l6 12"/><circle cx="174" cy="96" r="6"/><path d="M174 102v12M166 107h16M174 114l-5 10M174 114l5 10"/></g></svg>';

  // Et av familiens egne bilder. Det byttes hvert femte minutt. Lappen viser det forrige, eller tegningen, til det neste er lastet ferdig
  function tomTekst(T) { return T.h('span', { text: 'Heng opp en tegning' }); }
  function visBilde(T) {
    var k = document.querySelector('.kfoto'); if (!k) { return; }
    var i = k.querySelector('i:not(.mag)'), tekst = k.querySelector('span');
    if (bilde.url) { i.innerHTML = ''; i.style.backgroundImage = 'url("' + bilde.url + '")'; } else { i.innerHTML = TEGNING; i.style.backgroundImage = ''; }
    if (tekst && (bilde.url || bilde.liste.length)) { k.removeChild(tekst); }
    if (!tekst && bilde.liste && !bilde.liste.length && !bilde.url) { k.appendChild(tomTekst(T)); }
    k.className = 'papir kfoto' + (k.querySelector('span') ? ' medtekst' : '');
  }
  function byttBilde(T, url, egen, id) {
    var gammel = bilde.egen && bilde.url;
    bilde.url = url; bilde.egen = !!egen; bilde.id = id; visBilde(T);
    if (gammel && gammel !== url) { URL.revokeObjectURL(gammel); }
  }
  // Prøver bildene etter tur til ett lar seg vise, høyst tre
  function proveBilde(T, forsok) {
    var l = bilde.liste, id = l[bilde.nr % l.length];
    function feil() {
      if (forsok < Math.min(3, l.length) - 1) { bilde.nr += 1; proveBilde(T, forsok + 1); return; }
      bilde.tid = Date.now() + 60000;
      if (l.indexOf(bilde.id) < 0) { byttBilde(T, '', false, ''); }  // det gamle er slettet
    }
    T.hentFil('liten/' + id, function (u, egen) {
      if (!u) { feil(); return; }
      var img = new Image();
      img.onload = function () { byttBilde(T, u, egen, id); };
      img.onerror = function () { if (egen) { URL.revokeObjectURL(u); } feil(); };
      img.src = u;
    });
  }
  function hentBilde(T) {
    var n = Date.now();
    if (n < bilde.tid) { return; }
    bilde.tid = n + 300000;  // en henting som aldri svarer, prøves altså på nytt
    T.call('vis').then(function (l) {
      var forste = !bilde.liste || !bilde.liste.length;
      bilde.liste = l;
      if (!l.length) { byttBilde(T, '', false, ''); return; }
      bilde.nr = forste ? Math.floor(Math.random() * l.length) : bilde.nr + 1;
      visBilde(T); proveBilde(T, 0);
    }, function () { bilde.tid = n + 60000; });
  }
  function foto(T) {
    hentBilde(T);
    var i = T.h('i', bilde.url ? { style: 'background-image:url("' + bilde.url + '")' } : {}); if (!bilde.url) { i.innerHTML = TEGNING; }
    var tom = !bilde.url && bilde.liste && !bilde.liste.length;  // ikke «heng opp» før vi vet at de ikke har noen
    return T.h('button', { 'class': 'papir kfoto' + (tom ? ' medtekst' : ''), 'aria-label': 'Bilder', onclick: function () { if (bilde.url || (bilde.liste && bilde.liste.length)) { T.hvil(true); } else { T.bytt('foreldre'); } } }, [magnet(T, '#e0980c'), i, tom ? tomTekst(T) : null]);
  }
  function linje(T, e, medHvem) {
    var h = T.h; return h('button', { 'class': 'klinje', onclick: function () { T.visAvtale(e); } }, [h('span', { 'class': 'knaar', text: e.all_day ? 'Hele dagen' : T.kl(e.start) }), h('span', { 'class': 'ktekst', text: e.title }), medHvem || null, T.bil(e)]);
  }
  function smaa(T, e) { return T.h('span', { 'class': 'flere' }, e.people.slice(0, 4).map(function (i) { var p = T.person(i); return p ? T.hode(p) : null; })); }

  return {
    ikoner: false,
    idag: function (T) {
      var h = T.h, st = T.st(), v = T.valgtDag(), n = T.naa(), v0 = st.weather.now, m = st.dinners[v.dag], mn = st.dinners[T.iso(T.pluss(v.dato, 1))], husk = T.husk(v), ned = T.viktigst(), smal = T.mobil(), hoy = window.innerHeight, folk = st.people.length;
      var alle = T.videre(v.dag, !v.imorgen), felles = alle.filter(function (e) { return e.people.length === folk && folk > 1; });
      // Døra er like høy som skjermen, eller så høy som lista trenger
      var fast = window.innerWidth > 960, plass = hoy - (hoy <= 690 ? 112 : 146) - 88, hf = Math.min(2, felles.length) * 40, trengs = 136 + hf, antall = {}, igjen = Math.max(folk, Math.floor((plass - 136 - hf - 40 * folk) / 34)) - folk, runde;
      function egne(p) { return alle.filter(function (e) { return e.people.indexOf(p.id) >= 0 && felles.indexOf(e) < 0; }); }
      // Alle får én linje. Det som er igjen, deles ut på rundgang til dem som har mer
      st.people.forEach(function (p) { antall[p.id] = 1; });
      for (runde = 2; runde < 5; runde += 1) { st.people.forEach(function (p) { if (egne(p).length >= runde && (igjen > 0 || !fast)) { antall[p.id] = runde; igjen -= 1; } }); }
      var lappene = T.infoer(ned), avfall = lappene.filter(function (b) { return b.dunker; })[0], andre = lappene.filter(function (b) { return !b.dunker; }), klare = T.klare();
      function person(p) {
        var l = egne(p), vis = l.slice(0, antall[p.id]), flere = l.length - vis.length, hvor = T.borte(p, v.dag) ? T.borte(p, v.dag) : v.imorgen || p.home === undefined || p.home === null ? '' : p.home ? 'Hjemme' : p.where || 'Ute';
        trengs += 40 + 34 * Math.max(1, vis.length);
        return h('div', { 'class': 'kperson' }, [hvem(T, p), h('div', null, [h('div', { 'class': 'knavn' }, [h('span', { raa: p.name }), h('small', { text: hvor }), flere ? h('button', { 'class': 'mer', onclick: function () { T.bytt('kalender'); }, text: 'Og ' + flere + ' til' }) : null])].concat(vis.map(function (e) { return linje(T, e); })).concat(!l.length ? [h('div', { 'class': 'klinje fri', text: v.imorgen ? 'Fri hele dagen' : 'Fri resten av dagen' })] : []))]);
      }
      var folka = st.people.map(person), fat = h('span', { 'class': 'fat' }); var rettfoto = window.OPPSKRIFT.bilde(m); if (rettfoto) { fat = rettfoto; } else { fat.innerHTML = FAT; fat.appendChild(T.mat(m && m.name)); }
      var buss = T.busskort(0, smal ? 3 : hoy < 700 ? 1 : 2), sky = h('span', { 'class': 'ksky' }, [v0 ? T.ikon(v0.condition, 'kik') : null]), doer = Math.max(plass, trengs);
      var bredde = !fast ? 0 : Math.max(90, Math.min(rettfoto ? 320 : 210, (doer - 46 - (buss ? (hoy < 700 ? 77 : 140) : 0) - (avfall ? (window.innerWidth < 1200 ? 90 : 68) : 0) - 142) * 1.660));
      if (fast) { fat.style.width = bredde + 'px'; } if (fast && rettfoto) { rettfoto.style.height = Math.round(bredde * .62) + 'px'; rettfoto.style.maxWidth = '100%'; }
      return h('div', { 'class': 'side kjol' + (st.dark ? ' kveld' : '') }, [
        h('div', { 'class': 'frys' }, [h('div', { 'class': 'klokke', id: 'klokke' }, klokka(T, n)), window.PLAN.knapp(),
          h('div', { 'class': 'papir kdato' }, [h('b', { text: T.stor(T.DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + T.MND[n.getMonth()] }), h('span', { text: 'Uke ' + T.ukenr(n) })]),
          v0 ? window.VAERET.trykk(h('div', { 'class': 'papir kvaer' }, [sky, h('div', null, [h('b', { text: Math.round(v0.temperature) + '°' }), h('span', { text: T.stor(T.nedbor().replace(/^, /, '')) || window.VAERET.navn(v0.condition) })])])) : null, h('i', { 'class': 'haandtak', 'aria-hidden': 'true' })]),
        h('div', { 'class': 'dor', style: fast ? 'height:' + doer + 'px' : '' }, [h('i', { 'class': 'haandtak', 'aria-hidden': 'true' }),
          h('section', { 'class': 'papir ark1' }, [magnet(T, '#d63b2f'), h('div', { 'class': 'ktopp' }, [h('h2', { text: v.imorgen ? 'I morgen' : 'I dag' }), h('button', { 'class': 'kpluss', 'aria-label': 'Ny avtale', onclick: function () { T.nyAvtale(v.dag); }, text: '+' }), T.bytter()])].concat(felles.slice(0, 2).map(function (e) { return h('div', { 'class': 'kfelles' }, [linje(T, e, h('small', { text: 'Hele familien' }))]); })).concat(folka)),
          h('div', { 'class': 'kmidt' }, [h('button', { 'class': 'papir kmiddag', onclick: function () { T.velgMiddag(v.dag); } }, [magnet(T, '#1f6fb8'), fat, h('b', { text: m ? m.name + ' kl. ' + T.middagTid(v.dag) : 'Velg middag' }), h('span', { text: m && m.cook ? m.cook + ' lager' : '' }), T.startTid(v.dag) ? h('span', { 'class': 'mstart', text: T.startTid(v.dag) }) : null, mn && hoy > 720 ? h('span', { text: (v.imorgen ? 'Dagen etter: ' : 'I morgen: ') + mn.name }) : null]), buss,
            avfall ? T.beskjed(avfall, 'kavfall') : null]),
          h('div', { 'class': 'khoyre' }, [h('section', { 'class': 'papir gul' }, [magnet(T, '#2b8a4b'), T.huskeTopp(v), h('div', { 'class': 'krull' }, T.huskeRader(v).concat(husk.liste.length || klare || andre.length ? [] : [h('p', { 'class': 'besk', text: 'Ingenting ennå. Trykk + for å legge til.' })]).concat(andre.reduce(function (l, x) { return l.concat(x.forst ? [h('p', { 'class': 'gledeover', text: 'Vi gleder oss til' })] : []).concat([T.info(x)]); }, [])).concat([klare]))]),
            smal || (hoy > 690 && husk.liste.length + andre.length + (klare ? 3 : 0) < (hoy > 860 ? 8 : 6)) ? foto(T) : null])])]);
    },
    kalender: function (T) {
      var h = T.h, start = T.pluss(T.mandag(T.naa()), T.uke() * 7), idag = T.iso(T.naa()), ruter = [], i;
      for (i = 0; i < 7; i += 1) {
        (function (d, nr) {
          var dag = T.iso(d), l = T.avtaler(dag).slice().sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; });
          if (T.mobil() && dag < idag && !T.uke()) { return; }
          ruter.push(h('div', { 'class': 'papir kdag' + (dag === idag ? ' idag' : dag < idag ? ' forbi' : '') }, [magnet(T, TALL[[0, 1, 4, 3, 0, 1, 4][nr]]), h('button', { 'class': 'kdtopp', 'aria-label': 'Ny avtale ' + T.DAGER[d.getDay()], onclick: function () { T.nyAvtale(dag); } }, [h('b', { text: T.stor(T.DAGER[d.getDay()]) }), h('span', { text: d.getDate() + '.' }), h('i', { text: '+' })]), T.avfallRad(dag, 'soppel')]
            .concat(l.map(function (e) { return h('button', { 'class': 'klinje', onclick: function () { T.visAvtale(e); } }, [h('span', { 'class': 'knaar', text: e.all_day ? 'Hele' : T.kl(e.start) }), smaa(T, e), h('span', { 'class': 'ktekst', text: e.title }), T.bil(e)]); }))));
        })(T.pluss(start, i), i);
      }
      ruter.push(h('button', { 'class': 'papir gul kny', onclick: function () { T.nyAvtale(); } }, [h('span', { text: '+' }), h('b', { text: 'Ny avtale' })]));
      return h('div', { 'class': 'side kjol flate2' }, [h('div', { 'class': 'topp ktopp' }, [h('h1', { 'class': 'tittel', text: 'Uke ' + T.ukenr(start) }), T.ukevalg()]), h('div', { 'class': 'kruter' }, ruter)]);
    },
    middag: function (T) {
      var h = T.h, i, k = [];
      for (i = 0; i < 8; i += 1) {
        (function (d, nr) {
          var dag = T.iso(d), m = T.st().dinners[dag], fat = h('span', { 'class': 'fat' }); fat.innerHTML = FAT; if (m) { fat = window.OPPSKRIFT.bilde(m) || fat; if (fat.className === 'fat') { fat.appendChild(T.mat(m.name)); } }
          k.push(h('button', { 'class': 'papir kmiddag' + (m ? '' : ' tom') + (nr ? '' : ' gul'), onclick: function () { T.velgMiddag(dag); } }, [magnet(T, TALL[[0, 1, 4, 3][nr % 4]]), h('span', { 'class': 'kdagnavn', text: nr === 0 ? 'I dag' : nr === 1 ? 'I morgen' : T.stor(T.DAGER[d.getDay()]) }), fat, h('b', { text: m ? m.name : 'Velg middag' }), T.annenTid(dag) ? h('span', { 'class': 'mtid', text: T.annenTid(dag) }) : null, h('span', { text: m && m.cook ? m.cook + ' lager' : '' })]));
        })(T.pluss(T.naa(), i), i);
      }
      return h('div', { 'class': 'side kjol flate2' }, [T.middagTopp('Ukas middager'), h('div', { 'class': 'kruter' }, k)]);
    }
  };
})();
