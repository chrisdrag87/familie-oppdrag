/* Hvem kjører, og når må dere gå? Sjåfør på avtalene, og en nedtelling med det som skal være med. Safari 12. */
window.TURER = (function () {
  'use strict';
  var T, h, sist = '', lukket = {}, apnet = {}, etter = 10;
  var BIL = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5.200 5.500A2.500 2.500 0 0 1 7.500 4h9a2.500 2.500 0 0 1 2.300 1.500L20.500 10a2.500 2.500 0 0 1 1.500 2.300V18a1 1 0 0 1-1 1h-1.500a1 1 0 0 1-1-1v-1h-13v1a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1v-5.700A2.500 2.500 0 0 1 3.500 10zM7 6.500L5.800 10h12.400L17 6.500zM6 12a1.400 1.400 0 1 0 0 2.800A1.400 1.400 0 0 0 6 12zm12 0a1.400 1.400 0 1 0 0 2.800 1.400 1.400 0 0 0 0-2.800z" fill="currentColor"/></svg>';
  function voksne() { return T.st().people.filter(function (p) { return !p.kid && !p.school; }); }
  function min(t) { return Math.ceil((Date.parse(t) - T.naa().getTime()) / 60000); }
  function id(e) { return { title: e.title, people: e.alle ? [] : e.people, start: e.start }; }
  function med(a, b) { Object.keys(b).forEach(function (k) { a[k] = b[k]; }); return a; }
  function tur(e) { return e.trip || { need: false, who: null, name: null, usual: false, walk: null, bring: [] }; }

  /* Et lite merke på avtalen: bilen og den som kjører, eller et spørsmålstegn */
  function merke(e) {
    var t = e.trip, p;
    if (!t || e.all_day || !(t.need || t.who) || t.who === 'self' || t.who === 'none' || Date.parse(e.start) < T.naa().getTime()) { return null; }
    p = t.who && T.person(t.who);
    var s = h('span', { 'class': 'bil' + (!t.who ? ' mangler' : t.clash ? ' krasj' : ''), title: !t.who ? 'Ingen kjører ennå' : t.name + ' kjører' });
    s.innerHTML = BIL; s.appendChild(p ? T.hode(p) : h('i', { raa: t.who ? t.name.charAt(0).toUpperCase() : '?' })); return s;
  }

  // ---------- på avtalen ----------
  function sett(e, valg) {  // skjermen viser valget med en gang
    var t = e.trip = tur(e), p = T.person(valg.who);
    t.who = valg.who; t.name = p ? p.name : valg.name || null; t.usual = !!valg.always && !!valg.who; delete t.clash;
    T.tegn(); T.gjor('trip/driver', med(id(e), valg));
  }
  var annen = null;
  function kjorer(e) {
    var t = tur(e), skriv = annen === e.id, fast = !!t.always && t.always.who === t.who && (t.who !== 'other' || t.always.name === t.name);
    function knapp(who, tekst, prikk) {
      return h('button', { 'class': t.who === who ? 'paa' : '', 'aria-pressed': String(t.who === who), onclick: function () { annen = null; sett(e, { who: t.who === who ? null : who }); } }, prikk ? [h('span', { 'class': 'prikk', style: 'background:' + prikk }), tekst] : [tekst]);
    }
    var inp = h('input', { type: 'text', maxlength: 40, placeholder: 'For eksempel: Bestemor', 'aria-label': 'Hvem kjører?' });
    function lagre() { var n = inp.value.trim(); if (n) { annen = null; sett(e, { who: 'other', name: n }); } }
    inp.addEventListener('keydown', function (x) { if (x.key === 'Enter') { lagre(); } });
    return [h('b', { text: 'Hvem kjører?' }), h('div', { 'class': 'valg' }, voksne().map(function (p) { return knapp(p.id, p.name, p.color); }).concat([
      h('button', { 'class': t.who === 'other' || skriv ? 'paa' : '', onclick: function () { annen = skriv ? null : e.id; T.tegn(); var i = document.querySelector('.ark input'); if (i) { i.focus(); } } }, [t.who === 'other' ? t.name : 'Noen andre']),
      knapp('self', 'Går selv'), knapp('none', 'Trengs ikke')])),
      skriv ? h('div', { 'class': 'felt' }, [inp, h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' })]) : null,
      t.clash ? h('p', { 'class': 'feiltekst', text: t.name + ' skal også på ' + t.clash[0] + '.' }) : null,
      !t.who ? null : h('button', { 'class': 'bryter' + (fast ? ' paa' : ''), role: 'switch', 'aria-checked': String(fast), onclick: function () { if (fast) { var w = t.who, n = t.name; t.always = null; sett(e, { who: null, always: true }); sett(e, { who: w, name: n }); } else { t.always = { who: t.who, name: t.name }; sett(e, { who: t.who, name: t.name, always: true }); } } }, [h('span', { text: 'Det samme hver gang' }), h('i')])];
  }
  function avreise(e) {
    var t = tur(e), l = t.bring.map(function (x) { return x.text; });
    return [t.leave ? h('b', { text: 'Dere må gå kl. ' + T.kl(t.leave) }) : h('b', { text: 'Når må dere gå?' }), l.length ? h('span', { text: 'Med: ' + l.join(', ') }) : null,
      h('button', { 'class': 'lenke', onclick: function () { settOpp(e); }, text: t.leave || l.length ? 'Endre turen' : 'Sett opp turen' })];
  }
  /* Alt om turen på ett sted: når dere må gå, hvem som kjører til vanlig, og hva som skal med */
  function settOpp(e, nar) {
    var t = tur(e), fast = t.always, fersk = !satt(e), a = { walk: fersk ? 15 : t.walk, bring: t.bring.filter(function (x) { return !e.school || !husket(x.id); }).map(function (x) { return x.text; }), who: fast ? fast.who : null, mate: T.st().travel_mode, reise: null, feil: '', navn: fast && fast.name || '', ny: '' };
    function husket(i) { return T.st().remember.some(function (r) { return r.id === i; }); }
    function klokka(n) { return T.kl(new Date(Date.parse(e.start) - n * 60000)); }
    function lagre(tom) {
      var kjorer = a.who === 'other' ? { who: 'other', name: a.navn.trim() } : a.who ? { who: a.who } : null;
      if (!tom && a.who === 'other' && !a.navn.trim()) { T.si('Skriv et navn.', true); return; }
      T.lukk(); T.gjor('trip', med(id(e), tom ? { walk: null, bring: [], usual: null, need: null } : { walk: a.walk, bring: a.bring, usual: kjorer }), tom ? 'Turen er fjernet.' : 'Lagret for hver gang.');
    }
    // Reisetiden foreslår når dere må gå. Den som alt har valgt en tid, må trykke selv
    function regn(mate, bruk) {
      var r = T.reise(e.place, mate, e.start); a.mate = mate; a.feil = '';
      function ferdig(x) { a.reise = x; a.regner = false; if (bruk) { a.walk = x.leave ? x.walk : Math.min(240, Math.ceil((x.min + 5) / 5) * 5); } }
      if (r) { ferdig(r); return; }
      a.reise = null; a.regner = true;
      T.regnReise(e.place, mate, function (x) { if (a.mate === mate) { ferdig(x); vis(); } }, function (m) { if (a.mate === mate) { a.regner = false; a.feil = m; vis(); } }, e.start);
    }
    function vis() { if (document.querySelector('.ark .turtid')) { T.tegn(); } }
    var medReise = T.st().places_on && !!e.place; if (medReise) { regn(a.mate, fersk); }
    T.visArk(function () {
      var inp = h('input', { type: 'text', maxlength: 60, placeholder: 'For eksempel: Vannflaske', 'aria-label': 'Hva skal være med på turen?', value: a.ny }), navn = h('input', { type: 'text', maxlength: 40, placeholder: 'For eksempel: Bestemor', 'aria-label': 'Hvem kjører?', value: a.navn }), tider = [0, 5, 10, 15, 20, 30, 45, 60, 90];
      if (a.walk !== null && tider.indexOf(a.walk) < 0) { tider.push(a.walk); tider.sort(function (x, y) { return x - y; }); }
      inp.addEventListener('input', function () { a.ny = inp.value; }); navn.addEventListener('input', function () { a.navn = navn.value; });
      function legg() { a.ny.split(',').forEach(function (x) { x = x.trim(); if (x && a.bring.indexOf(x) < 0 && a.bring.length < 12) { a.bring.push(x); } }); a.ny = ''; }
      inp.addEventListener('keydown', function (x) { if (x.key === 'Enter') { legg(); T.tegn(); var i = document.querySelector('.ark .turting input'); if (i) { i.focus(); } } });
      function valgt(who, tekst, farge) { return h('button', { 'class': a.who === who ? 'paa' : '', 'aria-pressed': String(a.who === who), onclick: function () { a.who = who; T.tegn(); if (who === 'other') { var i = document.querySelector('.ark .turnavn input'); if (i) { i.focus(); } } } }, farge ? [h('span', { 'class': 'prikk', style: 'background:' + farge }), tekst] : [tekst]); }
      return T.bakgrunn([h('h2', { 'class': 'stor', text: e.title }), h('p', { 'class': 'svak', text: nar || T.stor(T.DAGER[new Date(e.start).getDay()]) + ' kl. ' + T.kl(e.start) }),
        !medReise ? null : h('div', { 'class': 'reise' }, [h('div', { 'class': 'valg' }, [['bil', 'Bil'], ['buss', 'Buss'], ['sykkel', 'Sykkel'], ['gange', 'Til fots']].map(function (m) { return h('button', { 'class': a.mate === m[0] ? 'paa' : '', 'aria-pressed': String(a.mate === m[0]), onclick: function () { regn(m[0], true); T.tegn(); }, text: m[1] }); })),
          a.regner ? h('p', { 'class': 'svak', text: 'Regner ut …' }) : a.feil ? h('p', { 'class': 'feiltekst', text: a.feil }) : a.reise ? h('p', null, [a.reise.legs ? h('b', { raa: T.reiseTekst(a.reise, a.mate) }) : h('b', { text: T.reiseTekst(a.reise, a.mate) }), h('span', { 'class': 'svak', text: ' til ' + a.reise.name })]) : null,
          a.reise && a.reise.legs ? h('p', { 'class': 'svak', text: 'Hjemmefra, og framme minst fem minutter før. Gå kl. ' + T.kl(a.reise.leave) + ' for å rekke det.' }) : a.reise ? h('p', { 'class': 'svak', text: 'Hjemmefra og uten kø. Forslaget under har med fem minutter ekstra. Kart: © OpenStreetMap, FOSSGIS.' }) : null]),
        h('p', { 'class': 'ledetekst', text: 'Når må dere gå?' }), h('div', { 'class': 'valg turtid' }, tider.map(function (n) {
          return h('button', { 'class': 'tknapp' + (a.walk === n ? ' paa' : ''), 'aria-pressed': String(a.walk === n), onclick: function () { a.walk = n; T.tegn(); } }, [h('b', { raa: klokka(n) }), h('small', { text: n ? n + ' min før' : 'Ved start' })]); }).concat([
          h('button', { 'class': 'tknapp' + (a.walk === null ? ' paa' : ''), 'aria-pressed': String(a.walk === null), onclick: function () { a.walk = null; T.tegn(); } }, [h('b', { text: 'Av' }), h('small', { text: 'Ikke tell ned' })])])),
        e.school ? null : h('p', { 'class': 'ledetekst', text: 'Hvem kjører til vanlig?' }), e.school ? null : h('div', { 'class': 'valg' }, [valgt(null, 'Varierer')].concat(voksne().map(function (p) { return valgt(p.id, p.name, p.color); }), [valgt('other', 'Noen andre'), valgt('self', 'Går selv')])),
        !e.school && a.who === 'other' ? h('div', { 'class': 'felt turnavn' }, [navn]) : null,
        h('p', { 'class': 'ledetekst', text: 'Hva skal være med på turen?' }), a.bring.length ? h('div', { 'class': 'valg' }, a.bring.map(function (x, i) { return h('button', { 'aria-label': 'Fjern ' + x, onclick: function () { a.bring.splice(i, 1); T.tegn(); } }, [h('span', { raa: x }), h('span', { 'class': 'kryss', raa: '×' })]); })) : null,
        h('div', { 'class': 'felt turting' }, [inp, h('button', { 'class': 'knapp', onclick: function () { legg(); T.tegn(); }, text: 'Legg til' })]), e.school ? h('p', { 'class': 'svak', style: 'margin-top:8px', text: 'Det som står på huskelista for dagen, kommer med av seg selv.' }) : null,
        h('div', { 'class': 'rad fast' }, [h('button', { 'class': 'knapp sterk', onclick: function () { legg(); lagre(false); }, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Avbryt' }), fersk ? null : h('button', { 'class': 'knapp', onclick: function () { lagre(true); }, text: 'Fjern turen' })])]);
    });
  }
  function satt(e) { var t = e.trip; return !!t && !!(t.leave || t.always || t.who || t.need || t.bring.length && !e.school); }
  /* Aktivitetene de neste to ukene, én gang hver: den neste avtalen står for alle */
  function alle() {
    var n = T.naa().getTime(), sett = {}, ut = [];
    T.st().events.slice().sort(function (a, b) { return Date.parse(a.start) - Date.parse(b.start); }).forEach(function (e) {
      if (e.all_day || e.free || e.private || Date.parse(e.start) < n || e.id.indexOf('sfo-') === 0) { return; }
      var k = e.title.trim().toLowerCase() + '|' + e.people.slice().sort().join(), x = sett[k];
      if (!x) { x = sett[k] = { e: e, dager: [], tider: [], flere: !!(e.school || e.repeats) }; ut.push(x); }
      var d = (new Date(e.start).getDay() + 6) % 7, kl = T.kl(e.start); if (x.dager.indexOf(d) < 0) { x.dager.push(d); } if (x.tider.indexOf(kl) < 0) { x.tider.push(kl); }
    });
    ut.forEach(function (x) {
      var d = x.dager.sort(function (a, b) { return a - b; }), en = x.tider.length === 1 ? ' kl. ' + x.tider[0] : '';
      x.satt = satt(x.e);
      x.nar = !x.flere ? T.stor(T.DAGER[new Date(x.e.start).getDay()]) + ' ' + new Date(x.e.start).getDate() + '. ' + T.MND[new Date(x.e.start).getMonth()] + ' kl. ' + T.kl(x.e.start) : (d.join() === '0,1,2,3,4' ? 'Hverdager' : d.length === 1 ? 'Hver ' + T.DAGER[(d[0] + 1) % 7] : T.stor(d.map(function (i) { return T.DAGER[(i + 1) % 7]; }).join(', '))) + en;
    });
    return ut;
  }
  /* Radene kjernen setter inn når en avtale åpnes */
  function rader(e, rad) {
    if (e.all_day || e.free || e.private || Date.parse(e.end) < T.naa().getTime()) { return []; }
    var barn = e.people.some(function (i) { var p = T.person(i); return p && (p.kid || p.school); });  // en voksen trenger ikke noen til å kjøre seg
    return [e.school || !barn && !tur(e).who ? null : rad('M5 11l1.800-5h10.400L19 11M3 17v-3.500A2.500 2.500 0 0 1 5.500 11h13a2.500 2.500 0 0 1 2.500 2.500V17zM5 17v2M19 17v2M7 14h.01M17 14h.01', kjorer(e)), rad('M13 4h5v16h-5M10 12H3m0 0l3-3m-3 3l3 3', avreise(e))];
  }

  // ---------- ut døra ----------
  function aktive() {
    var lead = T.st().lead || 20;
    return T.st().events.filter(function (e) { var t = e.trip, m = t && t.leave ? min(t.leave) : null; return m !== null && !t.gone && m <= lead && m > -etter; }).sort(function (a, b) { return a.trip.leave < b.trip.leave ? -1 : 1; });
  }
  function hoder(l) { var sett = {}, ut = []; l.forEach(function (e) { e.people.forEach(function (i) { var p = T.person(i); if (p && !sett[i]) { sett[i] = 1; ut.push(T.hode(p)); } }); }); return h('span', { 'class': 'uthoder' }, ut); }
  function tekst(m) { return m > 1 ? 'Dere må gå om ' + m + ' min' : m === 1 ? 'Dere må gå om 1 min' : 'Nå må dere gå!'; }
  function gatt(l) { l.forEach(function (e) { e.trip.gone = true; T.gjor('trip/gone', id(e)); }); mal(); }
  function mal() {
    var boks = document.getElementById('utdora'), l = T && T.st() ? aktive() : [], nr, stor, m;
    // Bare det som haster like mye, telles ned sammen
    l = l.filter(function (e) { return min(e.trip.leave) <= min(l[0].trip.leave) + 5; });
    if (!l.length) { if (boks) { boks.parentNode.removeChild(boks); } sist = ''; return; }
    m = min(l[0].trip.leave); nr = l.map(function (e) { return e.id + e.start; }).join('|');
    if (T.hviler()) { T.vekk(); }
    if (m <= 10 && !lukket[nr] && !apnet[nr] && !T.mobil() && T.ledig()) { apnet[nr] = true; }
    stor = !!apnet[nr];
    if (!stor && T.fane() === 'foreldre') { if (boks) { boks.parentNode.removeChild(boks); } sist = ''; return; }  // der trengs plassen
    var alt = JSON.stringify([m, nr, stor, l.map(function (e) { return e.trip; })]);
    if (alt === sist && boks) { return; }
    sist = alt;
    var ny = h('div', { id: 'utdora', 'class': (stor ? 'utstor' : 'utliten') + (m <= 0 ? ' naa1' : m <= 5 ? ' fem' : ''), role: 'status' }, stor ? storside(l, m, nr) : [
      h('button', { 'class': 'utknapp', onclick: function () { apnet[nr] = true; lukket[nr] = false; mal(); } }, [hoder(l), h('span', null, [h('b', { text: tekst(m) }), h('small', { text: l.map(function (e) { return e.title; }).join(' og ') })])]),
      h('button', { 'class': 'utgatt', onclick: function () { gatt(l); }, text: 'Vi har gått' })]);
    if (boks) { boks.parentNode.replaceChild(ny, boks); } else { document.body.appendChild(ny); }
  }
  function storside(l, m, nr) {
    var ting = [], vaat = l.some(function (e) { return e.trip.wet; });
    l.forEach(function (e) { e.trip.bring.forEach(function (b) { ting.push([e, b]); }); });
    return [h('div', { 'class': 'utvenstre' }, [hoder(l), h('div', { 'class': 'uthva' }, l.map(function (e) { return h('div', { text: e.title + ' kl. ' + T.kl(e.start) }); })),
      m > 0 ? h('div', { 'class': 'uttall' }, [h('span', { text: 'Dere må gå om' }), h('b', { raa: String(m) }), h('span', { text: m === 1 ? 'minutt' : 'minutter' })]) : h('div', { 'class': 'uttall' }, [h('strong', { text: 'Nå må dere gå!' })]),
      h('div', { 'class': 'utrad' }, [h('button', { 'class': 'utja', onclick: function () { gatt(l); }, text: 'Vi har gått' }), h('button', { 'class': 'utnei', onclick: function () { apnet[nr] = false; lukket[nr] = true; mal(); }, text: 'Skjul' })])]),
    !ting.length && !vaat && !l.some(function (e) { return e.trip.need; }) ? null : h('div', { 'class': 'uthoyre' }, [ting.length ? h('h2', { text: 'Har dere med alt?' }) : null].concat(ting.map(function (x) {
      return h('button', { 'class': 'utting' + (x[1].done ? ' gjort' : ''), role: 'checkbox', 'aria-checked': String(x[1].done), onclick: function () { x[1].done = !x[1].done; mal(); T.gjor('remember/done', { date: T.iso(new Date(x[0].start)), id: x[1].id, done: x[1].done }); } }, [h('i', { 'class': 'hake', 'aria-hidden': 'true' }), h('span', { text: x[1].text }), l.length > 1 ? hoder([x[0]]) : null]);
    })).concat([vaat ? h('p', { 'class': 'utinfo' }, [T.ikon('rainy', 'utik'), h('span', { text: 'Det er meldt nedbør. Kle dere etter det.' })]) : null]).concat(l.map(function (e) {
      var t = e.trip, p = t.who && T.person(t.who), n = t.need ? (t.who ? t.name + ' kjører' : 'Ingen kjører ennå') : null;
      if (!n) { return null; }
      return h('p', { 'class': 'utinfo' }, [p ? T.hode(p) : bilIkon(), h('span', { text: n }), l.length > 1 ? hoder([e]) : null]);
    })))];
  }
  function bilIkon() { var s = h('span', { 'class': 'utbil' }); s.innerHTML = BIL; return s; }

  return { start: function (t) { T = t; h = T.h; setInterval(mal, 1000); }, mal: function () { if (T) { mal(); } }, aktiv: function () { return !!(T && T.st() && aktive().length); }, merke: merke, rader: rader, alle: alle, settOpp: settOpp, BIL: BIL };
})();
