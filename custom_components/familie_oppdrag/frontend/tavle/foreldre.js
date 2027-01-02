/* Foreldre: PIN først, så godkjenning og alt familien styrer selv. Nøkkelen fra PIN-en ligger bare i minnet og glemmes når fanen forlates. */
window.FORELDRE = (function () {
  'use strict';
  var T, h, st, nokkel = null, data = null, kode = '', feil = '', del = null, travelt = false, sist = 0, bekreft = null, hentet = null, oppdragBarn = null, onsket = null;
  var DELER = [['start', 'Kom i gang'], ['godkjenn', 'Godkjenn'], ['oppdrag', 'Oppdrag'], ['kalender', 'Kalendere'], ['ferie', 'Ferie og fri'], ['planer', 'Planer'], ['husk', 'Husk og beskjeder'], ['ute', 'Buss, post og avfall'], ['turer', 'Ut døra'], ['familien', 'Familien'], ['bilder', 'Bilder'], ['styring', 'Styring'], ['sentral', 'Hjemmesentral'], ['skjermer', 'Skjermer'], ['utseende', 'Utseende']];
  var FARGER = ['#d6452f', '#c2410c', '#7a6a00', '#1c8a55', '#0f7f8c', '#1f78d1', '#4a5fc1', '#8a4fc4', '#c0307a', '#5f6b73'];

  var LAAST_UNDERVEIS = 'Foreldre ble låst før bildet var lagt inn. Tast PIN-koden og prøv igjen.';
  function las() { nokkel = data = bekreft = hentet = rute = funn = utkast = null; steg = 0; trinn = null; apne = {}; kode = feil = ''; del = null; }
  function send(sti, body, ok, skjema) {
    sist = Date.now(); bekreft = null;
    return T.call('voksen/' + sti, body || {}, nokkel).then(function (j) {
      data = j.voksen; data.people = j.people; T.ta(j);
      var m = typeof ok === 'function' ? ok(j) : ok; T.tegn(); if (m) { T.si(m); }
      return j;
    }, function (e) {
      if (e.kode === 'pin_kreves') { las(); feil = 'Tast PIN-koden på nytt.'; T.tegn(); return null; }
      if (skjema) { T.visArk(skjema); }
      T.si(e.name === 'TypeError' ? 'Får ikke kontakt. Prøv igjen.' : e.message, true); return null;
    });
  }
  setInterval(function () { if (window.SKJERM.opptatt()) { sist = Date.now(); return; } if (nokkel && Date.now() - sist > 120000) { las(); T.tegn(); } }, 5000);
  ['touchstart', 'mousedown', 'keydown'].forEach(function (e) { document.addEventListener(e, function () { sist = Date.now(); }, true); });

  // ---------- PIN ----------
  function provKode() {
    travelt = true; T.tegn();
    T.call('pin', { pin: kode }).then(function (j) { travelt = false; kode = feil = ''; nokkel = j.token; send('state'); }, function (e) { travelt = false; kode = ''; feil = e.message; T.tegn(); });
  }
  function tast(x) {
    if (travelt) { return; }
    if (x === 'ok') { if (kode.length >= 4) { provKode(); } return; }
    feil = ''; kode = x === 'slett' ? kode.slice(0, -1) : (kode + x).slice(0, 8); T.tegn();
  }
  function pinSide() {
    var prikker = [], i;
    for (i = 0; i < Math.max(4, kode.length); i += 1) { prikker.push(h('i', { 'class': i < kode.length ? 'full' : '' })); }
    return h('div', { 'class': 'side flate2' }, [h('div', { 'class': 'pin' }, [h('h1', { 'class': 'tittel', text: 'Foreldre' }), h('p', { 'class': 'svak', text: st.pin === false ? 'Lag en PIN på 4 til 8 siffer' : 'Tast PIN-koden' }), h('div', { 'class': 'prikker' + (feil ? ' galt' : ''), role: 'status', 'aria-label': kode.length + ' siffer' }, prikker), h('p', { 'class': 'pinfeil', role: 'alert', text: feil }),
      h('div', { 'class': 'taster' }, ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'slett', '0', 'ok'].map(function (x) { return h('button', { 'class': x.length > 1 ? 'ord' + (x === 'ok' ? ' sterk' : '') : '', disabled: travelt || (x === 'ok' && kode.length < 4) || (x === 'slett' && !kode), onclick: function () { tast(x); }, text: x === 'slett' ? 'Slett' : x === 'ok' ? (st.pin === false ? 'Lagre' : 'Åpne') : x }); }))])]);
  }
  document.addEventListener('keydown', function (e) { if (T && !nokkel && document.querySelector('.pin')) { if (/^\d$/.test(e.key)) { tast(e.key); } else if (e.key === 'Backspace') { tast('slett'); } else if (e.key === 'Enter') { e.preventDefault(); tast('ok'); } } });

  // ---------- deler ----------
  function hodeFor(kid) { var k = st.kids.filter(function (x) { return x.id === kid; })[0]; return T.hode(T.barnPerson(k)); }
  /* Det dere sjelden trenger, er foldet sammen med en kort status. Navnet på boksen avgjør: null er åpen som vanlig */
  var apne = {}, helt = false;
  function navnene(l) { return l.slice(0, 3).join(', ') + (l.length > 3 ? ' …' : ''); }
  function avpaa(v) { return v ? 'På' : 'Av'; }
  var FOLD = {
    'Huset følger med': function () { return data.house.rules.length ? { raa: navnene(data.house.rules.map(function (x) { return T.t(x.name); })) } : 'Av'; },
    'Legg til en kalender': function () { return data.all_calendars.some(function (c) { return c.on; }) ? 'Google, iCloud eller bare på tavla' : null; },
    'Tavla i kalenderen på telefonen': function () { return avpaa(data.feed.on); },
    'Skole og barnehage': function () { return data.schools.length || st.free.length ? 'Hent skoleruta, eller fyll inn dagene' : null; },
    'Barnehage': function () { return data.schools.length || st.free.length ? 'Fyll inn dagene fra barnehagen' : null; },
    'Hentes av seg selv': function () { return data.schools.some(function (x) { return x.offer.length; }) ? null : { raa: navnene(data.schools.map(function (x) { return x.label; })) }; },
    'Merkedager': function () { return avpaa(data.marks); },
    'Vi gleder oss til': function () { return st.countdowns.length ? { raa: navnene(st.countdowns.map(function (x) { return x.name; })) } : 'Ingen nedtellinger'; },
    'Den som lager mat': function () { return avpaa(data.cook.on); },
    'Holdeplasser': function () { return data.stops.length ? { raa: navnene(data.stops.map(function (x) { return x.name; })) } : 'Ikke satt opp'; },
    'Posten': function () { return postDager ? null : data.mail.code || data.mail.plan ? 'På tavla' : 'Ikke satt opp'; },
    'Avfall': function () { var x = data.waste.next[0]; return x ? { raa: T.t(x.name) + ', ' + T.t(T.datoTekst(x.date)) } : 'Ikke satt opp'; },
    'Hvor tømmedagene kommer fra': function () { var a = data.waste; return a.address ? { raa: a.address.name } : a.calendars.length ? { raa: navnene(a.calendars) } : a.sensors.length ? { raa: navnene(a.sensors) } : a.plans.length ? 'Lagt inn selv' : 'Søk opp adressen, eller legg inn selv'; },
    'Slik sier tavla fra': function () { return data.drive.lead + ' min før'; },
    'Regn ut fra der telefonen er': function () { return avpaa(data.drive.locate); },
    'Når barna er her': function () { return st.people.some(function (p) { return p.stay; }) || (data.people || []).some(function (p) { return p.stay; }) ? 'Ikke hele tiden' : 'Hele tiden'; },
    'Telefoner': function () { var n = (data.people || []).filter(function (p) { return p.phone || (p.auto_phone || []).length; }).length; return n ? n + ' av ' + st.people.length + ' er valgt' : 'Ingen er valgt'; },
    'Tilbake til Velgeren': function () { return data.control.back ? 'Etter ' + data.control.back + ' min' : 'Aldri'; },
    'Hva skal Styring vise?': function () { var c = data.control, x = c.dashboards.filter(function (q) { return q.id === c.dashboard; })[0]; return !c.own ? 'Styring fra Familie-oppdrag' : x ? { raa: x.name } : 'Ikke valgt'; },
    'Grenser for varme': function () { var c = data.control, F = function (n) { return c.fahrenheit ? Math.round(n * 1.8 + 32) : n; }; return F(c.min) + '° til ' + F(c.max) + '°'; },
    'Rommene': function () { var n = data.control.areas.length; return n + ' rom'; },
    'Tilgang': function () { return data.central.pin ? 'Krever PIN' : 'Åpen uten PIN'; },
    'Velgeren': function () { return data.central.chooser === 'delt' ? 'Delt skjerm' : 'Som utseendet'; },
    'Kameraer': function () { return avpaa(data.central.camera); },
    'Forsiden og menyen': function () { return data.central.pages_off.length ? data.central.pages_off.length + ' sider er skjult' : 'Alle sidene vises'; },
    'Strøm': function () { return data.central.power === null && data.central.energy === null ? 'Fra Energi i Home Assistant' : 'Valgt selv'; },
    'Tavla på en annen skjerm': function () { return { raa: data.address || '' }; }
  };
  function maskin(k) { return k === 'vask' || k === 'tork' || k === 'oppvask'; }
  function boks(tittel, kids, knapp) {
    var status = !helt && FOLD[tittel] ? FOLD[tittel]() : null, aapen = apne[tittel];
    if (status !== null) {
      return h('section', { 'class': 'boks foldet' + (aapen ? ' aapen' : '') }, [h('button', { 'class': 'foldtopp', 'aria-expanded': String(!!aapen), onclick: function () { apne[tittel] = !aapen; T.tegn(); } }, [h('span', { 'class': 'hva1' }, [h('b', { text: tittel }), aapen ? null : h('span', typeof status === 'string' ? { text: status } : status)]), h('i', { 'aria-hidden': 'true' })])].concat(aapen ? (knapp ? [h('div', { 'class': 'rad' }, [knapp])] : []).concat(kids) : []));
    }
    return h('section', { 'class': 'boks' }, [tittel ? h('div', { 'class': 'bokstopp' }, [h('h2', { text: tittel }), knapp || null]) : null].concat(kids));
  }
  function knapp(tekst, f, sterk, av) { return h('button', { 'class': 'knapp' + (sterk ? ' sterk' : ''), disabled: !!av, onclick: f, text: tekst }); }
  function siden(ts) { var m = Math.round((T.naa() - Date.parse(ts)) / 60000); return m < 1 ? 'nå' : m < 60 ? 'for ' + m + ' min siden' : m < 1440 ? 'kl. ' + T.kl(ts) : T.DAGER[new Date(ts).getDay()]; }

  function godkjennDel() {
    var v = data.waiting;
    function ny(x) { return !x.duplicate; }
    function svar(x, ja) { return function () { send('decide', { kid: x.kid, kind: x.kind, id: x.id, yes: ja, reason: ja ? '' : 'Ikke ferdig' }, ja ? x.name + ': ' + x.title + ' er godkjent.' : 'Sendt tilbake til ' + x.name + '.'); }; }
    var ut = T.st().house_all.length ? boks('Legg ut et oppdrag', [T.husknapper()]) : null;
    return tilbud().concat([data.problems && data.problems.length ? boks('Noe svarer ikke', data.problems.map(function (x) { return h('p', { text: x }); })) : null, boks(v.length ? 'Venter på dere' : 'Alt er godkjent', v.length ? v.map(function (x) {
      return h('div', { 'class': 'vente' }, [hodeFor(x.kid), h('div', { 'class': 'hva1' }, [h('b', { text: x.title }), h('span', { text: x.name + (x.kind === 'bok' ? ', lest bok' : '') + ', ' + siden(x.ts) }), x.message ? h('q', { text: x.message }) : null, x.photo ? h('button', { 'class': 'bevisknapp', 'aria-label': 'Se bildet', onclick: function () { T.visArk(function () { return T.bakgrunn([h('img', { 'class': 'stortbilde', src: x.photo, alt: '' }), h('div', { 'class': 'rad' }, [knapp('Lukk', T.lukk, true)])]); }); } }, [h('img', { 'class': 'bevisbilde', src: x.photo, alt: '' })]) : null, x.duplicate ? h('span', { 'class': 'feiltekst', text: 'Boka er meldt før. Godkjenn bare hvis den er lest på nytt.' }) : null]),
        h('div', { 'class': 'faar' }, [x.minutes ? h('span', { text: '+' + x.minutes + ' min' }) : null, x.kr ? h('span', { text: '+' + x.kr + ' kr' }) : null]), h('div', { 'class': 'rad' }, [knapp('Ikke ferdig', svar(x, false)), knapp('Godkjenn', svar(x, true), true)])]);
    }) : [h('p', { 'class': 'svak', text: 'Når noen melder et oppdrag ferdig, kommer det her.' })], v.filter(ny).length > 1 ? knapp('Godkjenn alle (' + v.filter(ny).length + ')', function () {
      var l = v.filter(ny), n = 0; (function neste() { var x = l.shift(); if (!x) { T.si(n + ' godkjent.'); return; } send('decide', { kid: x.kid, kind: x.kind, id: x.id, yes: true }).then(function (j) { if (j) { n += 1; neste(); } }); })();
    }) : null), ut].concat(data.kids.map(function (k) {
      return boks(null, [h('div', { 'class': 'barnrad' }, [hodeFor(k.id), h('div', { 'class': 'hva1' }, [h('b', { text: k.name }), h('span', { text: (k.screen_time ? k.minutes + ' min skjermtid igjen i dag. ' : '') + k.kr_week + ' kr denne uka' })]),
        h('div', { 'class': 'rad' }, [k.screen_time ? h('span', { 'class': 'svak bonus', text: 'Gi ekstra tid' }) : null].concat(k.screen_time ? [10, 15, 30].map(function (m) { return knapp('+' + m, function () { send('bonus', { kid: k.id, minutes: m }, k.name + ' fikk ' + m + ' minutter ekstra.'); }); }) : []).concat([
          k.owed > 0 ? knapp(bekreft === k.id ? 'Trykk igjen: ' + k.owed + ' kr er betalt' : 'Betal ut ' + k.owed + ' kr', function () { if (bekreft === k.id) { send('payout', { kid: k.id }, k.owed + ' kr er merket som betalt til ' + k.name + '.'); } else { bekreft = k.id; T.tegn(); } }, bekreft === k.id) : null]))])]);
    })));
  }

  function voksenBoks() {
    var v = data.adult, inne = (data.people || []).filter(function (p) { return v.people.indexOf(p.id) >= 0; });
    return boks('Oppgaver til de voksne', [bryter({ p: v.on }, 'p', 'Vis oppgaver til de voksne', function () { send('adult/settings', { on: !v.on }); }),
      h('p', { 'class': 'svak', text: 'De voksne får sine egne kort under Oppdrag, og krysser av når noe er gjort. Uten penger, skjermtid og godkjenning.' })].concat(v.on ? [inne.length ? h('p', { 'class': 'ledetekst', text: 'Hvem skal ha kort?' }) : h('p', { 'class': 'feiltekst', text: 'Legg inn de voksne under Familien først.' }),
      h('div', { 'class': 'valg' }, inne.map(function (p) { var paa = v.off.indexOf(p.id) < 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), onclick: function () { send('adult/settings', { off: paa ? v.off.concat([p.id]) : v.off.filter(function (i) { return i !== p.id; }) }); } }, [h('span', { raa: p.name })]); })),
      bryter({ p: v.log }, 'p', 'Vis historikk over det som er gjort', function () { send('adult/settings', { log: !v.log }); })] : []));
  }
  function oppdragDel() {
    if (!data.kids.length) { return [voksenBoks()]; }
    var k = data.kids.filter(function (x) { return x.id === oppdragBarn; })[0] || data.kids[0];
    return [data.kids.length > 1 ? h('div', { 'class': 'valg luft' }, data.kids.map(function (x) { return h('button', { 'class': x === k ? 'paa' : '', onclick: function () { oppdragBarn = x.id; T.tegn(); }, text: x.name }); })) : null,
      boks('Oppdragene til ' + k.name, k.tasks.map(function (t) {
        return h('button', { 'class': 'post1' + (t.active ? '' : ' av'), onclick: function () { oppdragArk(k, t); } }, [T.gjorBilde(t.name), h('span', { 'class': 'hva1' }, [h('b', { text: t.name }), h('span', { text: (k.screen_time ? t.minutes + ' min, ' : '') + t.kr + ' kr' + (t.active ? '' : '. Skjult') }), regel(t) ? h('span', { text: (regel(t).entity || egen(regel(t).kind) ? 'Dukker opp av seg selv: ' : 'Dere legger det ut selv: ') + regel(t).name }) : null])]);
      }), knapp('Nytt oppdrag', function () { oppdragArk(k, { name: '', description: '', category: '', minutes: 10, kr: window.FOSprak.belop(), max_per_day: 1, active: true, weekdays_only: false }); }, true)), voksenBoks(), husBoks()];
  }

  // ---------- huset følger med ----------
  var HUSORD = { oppvask: 'Når oppvaskmaskinen er ferdig', vask: 'Når vaskemaskinen er ferdig', tork: 'Når tørketrommelen er ferdig', avfall: 'Når dunkene skal ut', post: 'Når posten skal hentes', annet: 'Når noe annet trenger noen' };
  function regel(t) { return t.when ? data.house.rules.filter(function (r) { return r.id === t.when; })[0] : null; }
  function husStatus(r) { return r.missing ? 'Finnes ikke i Home Assistant lenger' : r.ready ? 'Venter på noen, ' + siden(r.ready) : r.asked ? 'Dere er spurt på telefonen, ' + siden(r.asked) : !r.entity && !egen(r.kind) ? 'Dere sier fra selv' : r.running ? 'I gang nå' : r.ask ? 'Følger med, og spør dere først' : 'Følger med'; }
  function egen(k) { return k === 'avfall' || k === 'post'; }  // tavla vet selv når, uten sensor
  function kortene() { return (data.people || []).filter(function (p) { return data.adult.on && data.adult.people.indexOf(p.id) >= 0 && data.adult.off.indexOf(p.id) < 0; }); }  // de voksne som har kort på tavla
  function husBoks() {
    return boks('Huset følger med', [h('p', { 'class': 'svak', text: 'Oppdraget dukker opp når det trengs, og forsvinner når noen har tatt det.' })].concat(data.house.rules.map(function (r) {
      var hvem = data.kids.filter(function (k) { return r.kids.indexOf(k.id) >= 0; }).concat(kortene().filter(function (p) { return r.adults.indexOf(p.id) >= 0; })).map(function (k) { return k.name; });
      return h('button', { 'class': 'post1 husrad' + (r.ready ? ' klar' : ''), onclick: function () { husArk(r); } }, [h('span', { 'class': 'hva1' }, [h('b', { text: r.name }), h('span', { text: husStatus(r) }), hvem.length ? h('span', { text: hvem.join(' og ') }) : maskin(r.kind) && r.entity ? h('span', { text: 'Vises bare på Styring' }) : h('span', { 'class': 'feiltekst', text: 'Ingen har oppdraget. Trykk for å velge hvem.' })])]);
    })), knapp('Legg til', function () { husArk(null); }, !data.house.rules.length));
  }
  function husArk(r) {
    var navnet = function (k) { return data.house.kinds.filter(function (x) { return x.id === k; })[0]; }, a = { id: r ? r.id : null, kind: r ? r.kind : null, entity: r ? r.entity || (egen(r.kind) ? null : '') : null, name: r ? r.name : '', task: '', voksne: !!(r && r.adults.length), adults: r ? r.adults.slice() : [], kids: r && !r.adults.length && (r.kids.length || maskin(r.kind) && r.entity) ? r.kids.slice() : data.kids.map(function (k) { return k.id; }), sok: '', ask: !!(r && r.ask) };
    if (r) { data.kids.forEach(function (k) { k.tasks.forEach(function (t) { if (t.when === r.id) { a.task = t.name; } }); }); if (!a.task) { a.task = r.task || window.FOSprak.t(navnet(r.kind).task); } }
    function valgte() { return a.voksne ? kortene().map(function (p) { return p.id; }).filter(function (i) { return a.adults.indexOf(i) >= 0; }) : a.kids; }
    function hvem(l, id, navn) { var i = l.indexOf(id); return h('button', { 'class': i >= 0 ? 'paa' : '', 'aria-pressed': String(i >= 0), onclick: function () { if (i >= 0) { l.splice(i, 1); } else { l.push(id); } T.tegn(); } }, [navn]); }
    function enTil() { var n = 2, v, t; velg(a.kind); v = a.name; t = a.task; while (data.house.rules.some(function (x) { return x.name.toLowerCase() === (v + ' ' + n).toLowerCase(); })) { n += 1; } a.id = null; r = null; a.name = v + ' ' + n; a.task = t + ' ' + n; a.entity = ''; a.feil = ''; a.kids = data.kids.map(function (k) { return k.id; }); T.tegn(); }
    function velg(k) { var v = navnet(k); a.kind = k; a.name = window.FOSprak.t(v.name); a.task = window.FOSprak.t(v.task); a.entity = egen(k) ? null : ''; v.choices.some(function (c) { if (c.hit) { a.entity = c.id; } return c.hit; });
      if (v.task) { data.kids.some(function (x) { return x.tasks.some(function (t) { var likt = { oppvask: /tøm.*(oppvask|opvask)|empty.*dish/i, vask: /heng|hang/i, tork: /brett|fold/i, avfall: /dunk|skrald|\bbins?\b/i, post: /post|mail/i }[k].test(t.name); if (likt) { a.task = t.name; } return likt; }); }); } }
    T.visArk(function lag() {
      if (!a.kind) {
        return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Når skal oppdraget dukke opp?' }), h('div', { 'class': 'retter' }, Object.keys(HUSORD).filter(function (k) { return !egen(k) || (k === 'post' ? data.house.post : data.house.bins); }).map(function (k) { var har = k !== 'annet' && data.house.rules.filter(function (x) { return x.kind === k; })[0]; return h('button', { onclick: function () { if (har) { husArk(har); } else { velg(k); T.tegn(); } } }, [h('b', { text: HUSORD[k] }), har ? h('span', { text: 'Lagt inn. Trykk for å endre' }) : null]); })), h('div', { 'class': 'rad' }, [knapp('Avbryt', T.lukk)])]);
      }
      var v = navnet(a.kind), liste = h('div', { 'class': 'husvalg' }), sok = h('input', { type: 'text', maxlength: 60, placeholder: 'Søk', 'aria-label': 'Søk' });
      function fyll() {
        var s = a.sok.toLowerCase(), l = v.choices.filter(function (c) { return !s || (c.name + ' ' + c.id).toLowerCase().indexOf(s) >= 0; }), valgt = l.filter(function (c) { return c.id === a.entity; });
        liste.innerHTML = '';
        liste.appendChild(h('div', { 'class': 'valg' }, [h('button', { 'class': a.entity === '' ? 'paa' : '', 'aria-pressed': String(a.entity === ''), onclick: function () { a.entity = ''; fyll(); }, text: 'Uten sensor, vi sier fra selv' })].concat(valgt.concat(l.filter(function (c) { return c.id !== a.entity; })).slice(0, 12).map(function (c) { return h('button', { 'class': a.entity === c.id ? 'paa' : '', 'aria-pressed': String(a.entity === c.id), onclick: function () { a.entity = c.id; fyll(); } }, [h('span', { raa: c.name })]); }))));
        if (a.entity === '') { liste.appendChild(h('p', { 'class': 'svak', text: 'Trykk på + på tavla og velg Oppdrag når dere ser at det trengs. Det tar to trykk, og ingen PIN.' })); }
        if (!v.choices.length) { liste.appendChild(h('p', { 'class': 'svak', text: a.kind === 'annet' ? 'Fant ingen av/på-sensor i Home Assistant.' : 'Fant ingen sensor for maskinen. Med en smartplugg som måler strøm, kan tavla følge med selv.' })); }
      }
      sok.value = a.sok; sok.addEventListener('input', function () { a.sok = sok.value; fyll(); }); if (!egen(a.kind)) { fyll(); }
      return T.bakgrunn([h('h2', { 'class': 'stor', text: HUSORD[a.kind] })].concat(egen(a.kind) ? [h('p', { 'class': 'svak', text: a.kind === 'post' ? 'Oppdraget kommer klokka 15 de dagene posten blir levert.' : 'Oppdraget kommer klokka 16 dagen før tømming.' })] : [
        h('p', { 'class': 'ledetekst', text: a.kind === 'annet' ? 'Hvilken sensor? Oppdraget kommer når den slår seg på, og forsvinner når den slår seg av.' : 'Hva i Home Assistant er maskinen? Velg maskinen selv, eller strømmåleren den står i.' }), v.choices.length > 12 ? h('div', { 'class': 'felt' }, [sok]) : null, liste,
        h('p', { 'class': 'ledetekst', text: a.kind === 'annet' ? 'Hva skal det stå på tavla? For eksempel: Kattedoen' : 'Navn på tavla' }), felt(a, 'name', 'Navn', 40)]).concat([
        h('p', { 'class': 'ledetekst', text: 'Hva er oppdraget?' }), felt(a, 'task', 'For eksempel: Tømme oppvaskmaskinen'), h('p', { 'class': 'ledetekst', text: 'Hvem kan ta det? Den som er først, får det.' }),
        h('div', { 'class': 'bytt iark' }, [['Barna', false], ['De voksne', true]].map(function (v) { return h('button', { 'class': a.voksne === v[1] ? 'paa' : '', 'aria-pressed': String(a.voksne === v[1]), onclick: function () { a.voksne = v[1]; T.tegn(); }, text: v[0] }); })),
        a.voksne && !kortene().length ? h('p', { 'class': 'feiltekst', text: 'Slå på «Oppgaver til de voksne» først, og velg hvem som skal ha kort.' }) : null,
        h('div', { 'class': 'valg' }, a.voksne ? kortene().map(function (p) { return hvem(a.adults, p.id, h('span', { raa: p.name })); }) : data.kids.map(function (k) { return hvem(a.kids, k.id, h('span', { text: k.name })); })),
        maskin(a.kind) && a.entity !== '' ? h('p', { 'class': 'svak', text: valgte().length ? 'Maskinen vises også på Styring, i rommet den står i.' : 'Ingen er valgt. Da vises maskinen bare på Styring, i rommet den står i, og ingen får oppdrag.' }) : null,
        a.entity !== '' && !a.voksne && a.kids.length ? bryter(a, 'ask', 'Spør foreldrene på telefonen først', T.tegn) : null,
        a.entity !== '' && a.ask && !a.voksne && a.kids.length ? h('p', { 'class': data.house.phones ? 'svak' : 'feiltekst', text: data.house.phones ? 'Dere får et varsel med knappene «Legg ut» og «Ikke nå». Barna ser oppdraget først når en av dere har trykket Legg ut.' : 'Ingen telefoner er valgt for varsler. Velg dem i Home Assistant: Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Voksne, tilgang og varsler.' }) : null,
        r || a.voksne ? null : h('p', { 'class': 'svak', text: 'Belønningen endrer dere på oppdraget i lista til barnet.' }),
        a.feil ? h('p', { 'class': 'feiltekst', role: 'alert', text: a.feil }) : null,
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () {
          var f = !egen(a.kind) && !a.name.trim() ? 'Skriv et navn.' : !(maskin(a.kind) && a.entity !== '' && !valgte().length) && (!a.task.trim() || !valgte().length) ? 'Velg hvem som skal få oppdraget, og hva det heter.' : '';
          a.feil = f; if (f) { T.tegn(); setTimeout(function () { var e = document.querySelector('.feiltekst[role=alert]'); if (e && e.scrollIntoView) { e.scrollIntoView(false); } }, 0); return; } T.lukk(); send('house', { id: a.id, kind: a.kind, entity: a.entity, manual: a.entity === '', ask: a.ask && a.entity !== '' && !a.voksne, name: a.name, task: a.task, kids: a.voksne ? [] : a.kids, adults: a.voksne ? a.adults : [] }, a.entity === '' ? 'Oppdraget er lagret.' : 'Nå følger huset med.', lag);
        }, true), knapp('Avbryt', T.lukk),
          r ? knapp(r.ready ? 'Ikke nå' : 'Prøv', function () { T.lukk(); send(r.ready ? 'house/skip' : 'house/try', { id: r.id }, r.ready ? 'Oppdraget er tatt bort.' : r.ask && data.house.phones ? 'Varselet er sendt til telefonen.' : 'Oppdraget ligger klart nå.'); }) : null,
          r ? knapp('Slutt å følge med', function () { T.lukk(); send('house/delete', { id: r.id }, 'Slettet. Oppdrag dere hadde fra før, er vanlige oppdrag igjen.'); }) : null, r && a.kind !== 'annet' && !egen(a.kind) ? knapp('Har dere en til?', enTil) : null])]));
    });
  }
  function tallfelt(a, n, tekst, steg, maks) { var v = h('b', { text: String(a[n]) }); function sett(d) { return function () { a[n] = Math.max(0, Math.min(maks, a[n] + d)); v.textContent = a[n]; }; } return h('div', { 'class': 'teller' }, [h('span', { text: tekst }), h('button', { 'class': 'rund', 'aria-label': 'Mindre', onclick: sett(-steg), text: '−' }), v, h('button', { 'class': 'rund', 'aria-label': 'Mer', onclick: sett(steg), text: '+' })]); }
  function felt(a, n, plass, maks) { var i = h('input', { type: 'text', maxlength: maks || 80, placeholder: plass, 'aria-label': plass }); i.value = a[n] || ''; i.addEventListener('input', function () { a[n] = i.value; }); return h('div', { 'class': 'felt' }, [i]); }
  function bryter(a, n, tekst, etter) { var b = h('button', { 'class': 'bryter' + (a[n] ? ' paa' : ''), role: 'switch', 'aria-checked': String(!!a[n]), onclick: function () { a[n] = !a[n]; b.className = 'bryter' + (a[n] ? ' paa' : ''); b.setAttribute('aria-checked', String(a[n])); if (etter) { etter(); } } }, [h('span', { text: tekst }), h('i')]); return b; }
  function oppdragArk(k, t) {
    var a = {}; Object.keys(t).forEach(function (x) { a[x] = t[x]; });
    T.visArk(function lag() {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: t.id ? 'Endre oppdrag' : 'Nytt oppdrag til ' + k.name }), felt(a, 'name', 'Navn, for eksempel: Vanne plantene'), felt(a, 'description', 'Hva skal gjøres? (kan stå tomt)', 200),
        h('div', { 'class': 'tellere' }, [k.screen_time ? tallfelt(a, 'minutes', 'Minutter', 5, 120) : null, tallfelt(a, 'kr', 'Kroner', 1, 200), tallfelt(a, 'max_per_day', 'Ganger per dag', 1, 10)]), bryter(a, 'weekdays_only', 'Bare på hverdager'), bryter(a, 'active', 'Vises for ' + k.name), bryter(a, 'photo', 'Be om bilde når det er gjort', T.tegn),
        a.photo ? h('p', { 'class': 'svak', text: 'Bildet kan tas på tavla. Det vises bare for dere, og slettes når dere har svart.' }) : null,
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () { if (!a.name.trim()) { T.si('Skriv hva oppdraget heter.', true); return; } a.max_per_day = Math.max(1, a.max_per_day); T.lukk(); send('task', { kid: k.id, task: a }, 'Oppdraget er lagret.', lag); }, true), knapp('Avbryt', T.lukk),
          t.id ? knapp('Slett', function () { T.lukk(); send('task/delete', { kid: k.id, id: t.id }, 'Oppdraget er slettet.'); }) : null])]);
    });
  }

  // ---------- ferie og fri ----------
  var FYLKER = ['Agder', 'Akershus', 'Buskerud', 'Finnmark', 'Innlandet', 'Møre og Romsdal', 'Nordland', 'Oslo', 'Østfold', 'Rogaland', 'Telemark', 'Troms', 'Trøndelag', 'Vestfold', 'Vestland'];
  var STEDER = [['barnehage', 'Barnehage', '07:30', '16:00'], ['barneskole', 'Barneskole', '08:30', '14:00'], ['ungdomsskole', 'Ungdomsskole', '08:30', '14:30'], ['videregaende', 'Videregående', '08:15', '15:00']];
  var rute = null, regioner = null, bh = null, skolevalg = null, alleFri = false;
  function sted(p) { return p.school ? (p.place && p.place.kind) || 'barneskole' : null; }
  function stedNavn(k) { return STEDER.filter(function (s) { return s[0] === k; })[0][1]; }
  function periode(f) { return f.first === f.last ? T.stor(T.DAGER[T.fraIso(f.first).getDay()]) + ' ' + T.datoTekst(f.first) : T.datoTekst(f.first) + ' til ' + T.datoTekst(f.last); }
  function hvemFri(f) { return f.people.length ? T.navn(f.people) : 'Alle som går på skole'; }
  function personvalg(liste, valgte, etter) { return h('div', { 'class': 'valg' }, liste.map(function (p) { var x = valgte.indexOf(p.id); return h('button', { 'class': x >= 0 ? 'paa' : '', 'aria-pressed': String(x >= 0), onclick: function () { if (x >= 0) { valgte.splice(x, 1); } else { valgte.push(p.id); } etter(); }, text: p.name + ', ' + stedNavn(sted(p)).toLowerCase() }); })); }
  // Barnehager har ingen felles rute, så dagene fylles inn samlet
  function barnehageDel(barn) {
    if (!barn.length) { return [h('p', { style: 'margin-top:14px', text: 'Ingen er lagt inn i barnehage ennå.' }), h('p', { 'class': 'svak', text: 'Velg «Barnehage» på barnet først.' }), h('div', { 'class': 'rad' }, [knapp('Åpne Familien', function () { del = 'familien'; T.tegn(); }, true)])]; }
    if (!bh) { bh = { dager: ['', '', '', '', ''], first: '', last: '', hvem: barn.map(function (p) { return p.id; }) }; }
    bh.hvem = bh.hvem.filter(function (i) { return barn.some(function (p) { return p.id === i; }); });
    function lagre() {
      var ut = bh.dager.filter(Boolean).map(function (d) { return { name: 'Planleggingsdag', first: d, last: d }; });
      if (!bh.hvem.length) { T.si('Velg hvem det gjelder.', true); return; }
      if (bh.first || bh.last) { ut.push({ name: 'Barnehageferie', first: bh.first || bh.last, last: bh.last || bh.first }); }
      if (bh.first && bh.last && bh.last < bh.first) { T.si('Siste dag må være etter første dag.', true); return; }
      if (!ut.length) { T.si('Fyll inn minst én dag.', true); return; }
      var hvem = bh.hvem.slice();
      send('free/import', { items: ut, people: hvem }, function (j) { bh = null; T.tegn(); return j.result ? j.result + ' lagt inn for ' + T.navn(hvem) + '.' : 'Alle dagene er lagt inn fra før.'; });
    }
    return [h('p', { style: 'margin-top:14px', text: 'Fyll inn dagene dere har fått fra barnehagen. Barnehager har ingen felles rute å hente.' }),
      barn.length > 1 ? h('p', { 'class': 'ledetekst', text: 'Hvem gjelder det? Går barna i hver sin barnehage, fyller dere ut én gang for hver.' }) : null, barn.length > 1 ? personvalg(barn, bh.hvem, T.tegn) : null,
      h('p', { 'class': 'ledetekst', text: 'Planleggingsdager' }),
      h('div', { 'class': 'valg bhdager' }, bh.dager.map(function (d, n) { var i = h('input', { type: 'date', 'class': 'liten', value: d, 'aria-label': 'Planleggingsdag ' + (n + 1) }); i.addEventListener('change', function () { bh.dager[n] = i.value; }); return i; })
        .concat([h('button', { 'class': 'flere', onclick: function () { bh.dager.push(''); T.tegn(); }, text: 'Flere' })])),
      h('p', { 'class': 'ledetekst', text: 'Stengt i ferien (kan stå tomt)' }), h('div', { 'class': 'datoer' }, [datofelt(bh, 'first', 'Første dag'), datofelt(bh, 'last', 'Siste dag')]),
      h('p', { 'class': 'svak', style: 'margin-top:12px', text: 'Røde dager trenger dere ikke å legge inn.' }),
      h('div', { 'class': 'rad' }, [knapp('Legg inn dagene', lagre, true)])];
  }
  // Ny skolerute som venter på et ja
  function tilbud() {
    return data.schools.filter(function (x) { return x.offer.length; }).map(function (x) {
      return boks('Ny skolerute', [h('p', { text: 'Gjelder ' + T.navn(x.people) + '.' })].concat(x.offer.map(function (f) { return h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: f.name }), h('span', { text: periode(f) })])]); }))
        .concat([h('div', { 'class': 'rad' }, [knapp('Legg inn alle', function () { send('free/offer', { id: x.id, yes: true }, 'Skoleruta er lagt inn.'); }, true), knapp('Ikke legg inn', function () { send('free/offer', { id: x.id, yes: false }); })])]));
    });
  }
  function ferieDel() {
    var elever = st.people.filter(sted), barnehage = elever.filter(function (p) { return sted(p) === 'barnehage'; });
    var kilde = data.school, apen = kilde === 'openholidays';
    if (apen && !regioner) { regioner = []; send('free/regions').then(function (j) { regioner = j ? j.result : null; if (j) { T.tegn(); } }); }
    function av(fylke) { return elever.filter(function (p) { var s = sted(p); return apen ? s !== null && s !== 'barnehage' : fylke ? s === 'videregaende' : s === 'barneskole' || s === 'ungdomsskole'; }).map(function (p) { return p.id; }); }
    var ibhg = skolevalg === null ? barnehage.length > 0 && barnehage.length === elever.length : skolevalg === 'barnehage'; elever = elever.filter(function (p) { return barnehage.indexOf(p) < 0; });
    if (!rute) { rute = { fylke: !av(false).length && av(true).length > 0, sted: '', hvem: null }; }
    if (!rute.hvem) { rute.hvem = av(rute.fylke); }
    rute.hvem = rute.hvem.filter(function (i) { return elever.some(function (p) { return p.id === i; }); });
    function hent() { if (!rute.sted.trim() && !(apen && !regioner.length)) { T.si(apen ? 'Velg fylke eller region.' : rute.fylke ? 'Velg fylke.' : 'Skriv hvilken kommune skolen ligger i.', true); return; } if (!rute.hvem.length) { T.si('Velg hvem det gjelder.', true); return; } send(apen ? 'free/open' : 'free/fetch', { kind: rute.fylke ? 'fylke' : 'kommune', place: rute.sted }).then(function (j) { if (j) { hentet = j.result.map(function (x) { x.med = true; return x; }); T.tegn(); } }); }
    var k = h('input', { type: 'text', maxlength: 40, placeholder: 'Kommune, for eksempel Bergen', 'aria-label': 'Kommune' }); k.value = rute.sted; k.addEventListener('input', function () { rute.sted = k.value; }); k.addEventListener('keydown', function (e) { if (e.key === 'Enter') { k.blur(); hent(); } });
    function har(x) { return rute.hvem.every(function (i) { var skole = barnehage.every(function (b) { return b.id !== i; }); return st.free.some(function (f) { return f.first === x.first && f.last === x.last && (f.people.indexOf(i) >= 0 || (!f.people.length && skole)); }); }); }
    var nye = hentet ? hentet.filter(function (x) { return !har(x); }) : [], valgt = nye.filter(function (x) { return x.med; });
    function type(fylke) { return function () { var fra = ibhg; skolevalg = 'skole'; if (fra || rute.fylke !== fylke) { rute = { fylke: fylke, sted: '', hvem: null }; hentet = null; T.tegn(); } }; }
    return tilbud().concat([boks('Fridager', st.free.length ? (alleFri || st.free.length < 6 ? st.free : st.free.slice(0, 4)).map(function (f) {
      return h('button', { 'class': 'post1', onclick: function () { friArk(f); } }, [h('span', { 'class': 'hva1' }, [h('b', { text: f.name }), h('span', { text: periode(f) + '. ' + hvemFri(f) })])]);
    }).concat(st.free.length < 6 ? [] : [h('button', { 'class': 'lenke', onclick: function () { alleFri = !alleFri; T.tegn(); }, text: alleFri ? 'Vis færre' : 'Vis alle ' + st.free.length })]) : [h('p', { 'class': 'svak', text: elever.length || barnehage.length ? 'Ingen fridager ennå. Fyll inn under, eller legg inn selv.' : 'Velg først hvem som går i barnehage eller på skole, under Familien.' })], knapp('Legg til fri', function () { friArk(null); }, true)),
    !kilde && !barnehage.length ? null : boks(kilde ? 'Skole og barnehage' : 'Barnehage', [!kilde ? null : h('div', { 'class': 'valg' }, [h('button', { 'class': ibhg ? 'paa' : '', 'aria-pressed': String(ibhg), onclick: function () { skolevalg = 'barnehage'; hentet = null; T.tegn(); }, text: 'Barnehage' })].concat(apen ? [h('button', { 'class': ibhg ? '' : 'paa', onclick: type(false), text: 'Skole' })] :
      [h('button', { 'class': ibhg || rute.fylke ? '' : 'paa', onclick: type(false), text: 'Barne- og ungdomsskole' }), h('button', { 'class': !ibhg && rute.fylke ? 'paa' : '', onclick: type(true), text: 'Videregående' })]))].concat(ibhg || !kilde ? barnehageDel(barnehage) : [
      elever.length ? h('p', { 'class': 'ledetekst', text: 'Hvem gjelder det? Går barna på skole i hver sin ' + (apen ? 'region' : 'kommune') + ', henter dere én gang for hver.' }) : null, elever.length ? personvalg(elever, rute.hvem, T.tegn) : null,
      h('p', { 'class': 'ledetekst', text: apen ? (regioner && regioner.length ? 'I hvilken region ligger skolen?' : '') : rute.fylke ? 'I hvilket fylke ligger skolen?' : 'I hvilken kommune ligger skolen?' }),
      apen ? (regioner && regioner.length ? h('div', { 'class': 'valg' }, regioner.map(function (f) { return h('button', { 'class': rute.sted === f.id ? 'paa' : '', onclick: function () { rute.sted = f.id; hent(); }, text: f.name }); })) : h('div', { 'class': 'rad' }, [knapp('Hent', hent, true)])) :
      rute.fylke ? h('div', { 'class': 'valg' }, FYLKER.map(function (f) { return h('button', { 'class': rute.sted === f ? 'paa' : '', onclick: function () { rute.sted = f; hent(); }, text: f }); })) : h('div', { 'class': 'felt' }, [k, knapp('Hent', hent, true)]),
      h('p', { 'class': 'svak', text: apen ? 'Fra openholidaysapi.org. Sjekk dagene mot skolen: egne fridager varierer, og må ofte legges inn selv.' : 'Fra skoleruta.com. Sjekk dagene mot skolen: planleggingsdager varierer, og må ofte legges inn selv.' })]
      .concat(hentet && !ibhg ? (!hentet.length ? [h('p', { style: 'margin-top:12px', text: 'Fant ingen skolerute der. Sjekk skrivemåten, eller legg inn dagene selv.' })] : nye.length ? nye.map(function (x) { return h('button', { 'class': 'post1', role: 'checkbox', 'aria-checked': String(x.med), onclick: function () { x.med = !x.med; T.tegn(); } }, [h('i', { 'class': 'rute' + (x.med ? ' med' : '') }), h('span', { 'class': 'hva1' }, [h('b', { text: x.name }), h('span', { text: periode(x) })])]); })
        .concat([h('div', { 'class': 'rad' }, [knapp('Legg inn ' + valgt.length + (valgt.length === 1 ? ' periode' : ' perioder'), function () { send('free/import', { items: valgt, people: rute.hvem, all: hentet, source: { kind: apen ? 'land' : rute.fylke ? 'fylke' : 'kommune', place: rute.sted, label: apen ? (regioner || []).filter(function (x) { return x.id === rute.sted; }).map(function (x) { return x.name; })[0] || '' : T.stor(rute.sted.trim()) } }, function (j) { hentet = null; return j.result + ' lagt inn for ' + T.navn(rute.hvem) + '.'; }); }, true, !valgt.length), knapp('Avbryt', function () { hentet = null; T.tegn(); })])]) : [h('p', { style: 'margin-top:12px', text: 'Alt fra skoleruta er lagt inn fra før.' })]) : []))),
    data.schools.length ? boks('Hentes av seg selv', [h('p', { 'class': 'svak', text: 'Tavla ser etter ny skolerute én gang i uka. Dere får beskjed, og bestemmer selv om den skal legges inn.' })].concat(data.schools.map(function (x) {
      return h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { raa: x.label || T.navn(x.people) }), h('span', { raa: T.navn(x.people) })]), knapp('Slutt å hente', function () { send('free/forget', { id: x.id }); })]);
    })), knapp('Se etter nå', function () { send('free/check', {}, function (j) { return j.result ? 'Det er kommet nye dager.' : 'Ingenting nytt ennå.'; }); })) : null,
    boks('Merkedager', [bryter({ on: data.marks }, 'on', 'Vis dem i kalenderen', function () { send('marks', { on: !data.marks }); }), h('p', { 'class': 'svak', text: 'Dager som ikke er røde, for eksempel julaften, nyttårsaften, morsdag og farsdag.' })]),
gledeBoks()]);
  }
  function datofelt(a, n, tekst) { var i = h('input', { type: 'date', 'class': 'liten', value: a[n] || '', 'aria-label': tekst }); i.addEventListener('change', function () { a[n] = i.value; if (n === 'first' && a.last < a.first) { a.last = a.first; T.tegn(); } }); return h('label', { 'class': 'datof' }, [h('span', { text: tekst }), i]); }
  function friArk(f) {
    var i = T.iso(T.naa()), a = f ? { name: f.name, first: f.first, last: f.last, people: f.people.slice() } : { name: '', first: i, last: i, people: [] }, elever = st.people.filter(sted);
    T.visArk(function lag() {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: f ? 'Endre fri' : 'Legg til fri' }), h('div', { 'class': 'valg' }, ['Planleggingsdag', 'Ferie', 'Fri fra skolen'].map(function (n) { return h('button', { 'class': a.name === n ? 'paa' : '', onclick: function () { a.name = n; T.tegn(); }, text: n }); })), felt(a, 'name', 'Eller skriv noe annet'),
        h('div', { 'class': 'datoer' }, [datofelt(a, 'first', 'Første dag'), datofelt(a, 'last', 'Siste dag')]), elever.length ? h('p', { 'class': 'ledetekst', text: 'Hvem har fri?' }) : h('p', { 'class': 'ledetekst', text: 'Ingen har skoletid ennå. Den settes under Familien.' }),
        h('div', { 'class': 'valg' }, elever.length ? [h('button', { 'class': a.people.length ? '' : 'paa', onclick: function () { a.people = []; T.tegn(); }, text: 'Alle på skolen' })].concat(elever.map(function (p) { var x = a.people.indexOf(p.id); return h('button', { 'class': x >= 0 ? 'paa' : '', onclick: function () { if (x >= 0) { a.people.splice(x, 1); } else { a.people.push(p.id); } T.tegn(); }, text: p.name }); })) : []),
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () { T.lukk(); (f ? send('free/delete', { id: f.id }) : Promise.resolve(true)).then(function (j) { if (j) { send('free', a, (a.name || 'Fri') + ' er lagt inn.', lag); } }); }, true), knapp('Avbryt', T.lukk), f ? knapp('Slett', function () { T.lukk(); send('free/delete', { id: f.id }, f.name + ' er fjernet.'); }) : null])]);
    });
  }
  // Egne nedtellinger og feriene i samme liste. Bare de nærmeste vises, ellers blir det mye om ting langt fram
  var alleNed = false;
  function gledeBoks() {
    var l = st.countdowns, vis = alleNed ? l : l.slice(0, 4), c = data.count;
    return boks('Vi gleder oss til', [bryter({ on: c.auto }, 'on', 'Tell ned til feriene av seg selv', function () { send('countdown/auto', { on: !c.auto }); })].concat(vis.map(function (x) {
      return h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: x.name }), h('span', { text: T.datoTekst(x.date) + ', ' + T.omDager(x.days) })]), knapp('Fjern', function () { send('countdown/delete', { id: x.id }, x.free ? 'Nedtellingen er fjernet. Fridagene står fortsatt.' : 'Nedtellingen er fjernet.'); })]);
    }), l.length > vis.length ? h('button', { 'class': 'lenke', onclick: function () { alleNed = true; T.tegn(); }, text: 'Vis alle ' + l.length }) : null, !l.length ? h('p', { 'class': 'svak', text: 'Ingen nedtellinger.' }) : null,
      c.auto && c.hidden ? h('button', { 'class': 'lenke', onclick: function () { send('countdown/auto', {}, 'Feriene er tilbake.'); }, text: c.hidden === 1 ? 'Hent tilbake ferien dere fjernet' : 'Hent tilbake de ' + c.hidden + ' feriene dere fjernet' }) : null), knapp('Ny nedtelling', gledeArk));
  }
  function gledeArk() {
    var a = { name: '', date: '' };
    T.visArk(function lag() { return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Ny nedtelling' }), felt(a, 'name', 'For eksempel: Alex fyller år'), h('div', { 'class': 'datoer' }, [datofelt(a, 'date', 'Når?')]), h('p', { 'class': 'svak', text: 'Har dagen vært i år, teller tavla ned til neste år.' }), h('div', { 'class': 'rad' }, [knapp('Lagre', function () { if (!a.name.trim() || !a.date) { T.si('Skriv hva det er, og velg en dag.', true); return; } T.lukk(); send('countdown', a, function (j) { return a.name + ' er lagt til, ' + T.datoTekst(j.result) + '.'; }, lag); }, true), knapp('Avbryt', T.lukk)])]); });
  }

  function kokkBoks() {
    var c = data.cook;
    return boks('Den som lager mat', [bryter({ on: c.on }, 'on', 'Varsel når det er på tide å begynne', function () { send('cook', { on: !c.on, lead: c.lead }); }),
      h('p', { 'class': 'svak', text: 'Tavla regner ut når maten må i gang, fra når dere spiser og hvor lang tid retten tar. Tiden kommer fra oppskriften, og kan endres når dere trykker på middagen.' })].concat(!c.on ? [] : [h('p', { 'class': 'ledetekst', text: 'Hvor lenge før?' }),
      chips(c.lead, [[0, 'Når dere må begynne'], [5, '5 min'], [10, '10 min'], [15, '15 min'], [30, '30 min']], function (v) { send('cook', { on: true, lead: v }); }),
      h('p', { 'class': c.phones || !c.missing.length ? 'svak' : 'feiltekst', style: 'margin-top:8px', text: !c.missing.length ? 'Varselet går til den som er valgt til å lage maten.' : c.phones ? 'Varselet går til alle foreldrene, for tavla vet ikke hvilken telefon ' + c.missing.join(' og ') + ' har.' : 'Tavla vet ikke hvilken telefon ' + c.missing.join(' og ') + ' har.' }), c.missing.length ? knapp('Velg telefoner', function () { del = 'familien'; T.tegn(); }) : null]),
      c.on ? knapp('Prøv varselet', function () { send('cook/try', {}, 'Varselet er sendt til telefonen.'); }) : null);
  }
  function huskDel() {
    return [boks('Alt som skal huskes', st.remember.length ? st.people.concat([null]).map(function (p) {
      var l = st.remember.filter(function (r) { return r.person === (p ? p.id : null); });
      return l.length ? h('div', { 'class': 'post1' }, [p ? T.hode(p) : h('span', { 'class': 'hodet alle', text: '!' }), h('span', { 'class': 'hva1' }, [h('b', { text: p ? p.name : 'Alle' }), h('span', { text: l.map(function (r) { return r.text + ' (' + (r.days.length ? r.days.map(function (d) { return T.KORT[d].toLowerCase(); }).join(', ') : T.datoTekst(r.date)) + ')'; }).join(', ') })])]) : null;
    }).filter(Boolean) : [h('p', { 'class': 'svak', text: 'Ingenting ennå.' })], h('div', { 'class': 'rad' }, [knapp('Endre', T.visHuskeliste), knapp('Legg til', function () { T.nyHusk(); }, true)])),
    boks('Beskjeder', st.messages.length ? st.messages.map(function (m) { return h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: m.text }), h('span', { text: m.who || '' })]), knapp('Fjern', function () { send('message/delete', { id: m.id }); })]); }) : [h('p', { 'class': 'svak', text: 'Ingen beskjeder. Alle i familien kan også skrive en fra I dag, med plusstegnet.' })], knapp('Skriv beskjed', function () { T.nyBeskjed(); }, true)), kokkBoks()];
  }

  // ---------- familien ----------
  function folk() { return data.people || st.people; }
  function familieDel() {
    return [boks('Familien', [h('div', { 'class': 'folka' }, folk().map(function (p) { return h('button', { onclick: function () { personArk(p); } }, [T.hode(p), h('b', { text: p.name }), h('span', { text: sted(p) ? stedNavn(sted(p)) + (p.place && p.place.name ? ', ' + p.place.name : '') : '' })]); }).concat([h('button', { 'class': 'nyp', onclick: function () { personArk(null); } }, [h('i', { text: '+' }), h('b', { text: 'Ny person' })])]))]), hjemBoks(), telefonBoks()];
  }
  // Barn som bor her hele tiden, eller har to hjem
  function periodeKort(x) { return T.stor(T.DAGER[T.fraIso(x.first).getDay()]) + ' ' + T.datoTekst(x.first) + ' til ' + T.DAGER[T.fraIso(x.last).getDay()] + ' ' + T.datoTekst(x.last); }
  function barna() { return folk().filter(function (p) { return p.kid || p.school; }); }
  function hjemTekst(p) {
    var i = T.iso(T.naa()), n = p.stays && p.stays[0]; if (!p.stay) { return 'Bor her hele tiden'; }
    return !n ? 'Ikke her' : n.first <= i ? 'Er her til ' + T.DAGER[T.fraIso(n.last).getDay()] + ' ' + T.datoTekst(n.last) : 'Kommer ' + T.DAGER[T.fraIso(n.first).getDay()] + ' ' + T.datoTekst(n.first);
  }
  function hjemBoks() {
    var l = barna(); if (!l.length) { return null; }
    return boks('Når barna er her', l.map(function (p) { return h('button', { 'class': 'post1', onclick: function () { hjemArk(p.id); } }, [T.hode(p), h('span', { 'class': 'hva1' }, [h('b', { text: p.name }), h('span', { text: hjemTekst(p) })]), h('span', { 'class': 'turpil', 'aria-hidden': 'true', raa: '›' })]); }));
  }
  function hjemArk(id) {
    function hent() { return folk().filter(function (x) { return x.id === id; })[0]; }
    var p = hent(), s = p.stay || {}, pl = s.plan || {}, a = { kind: pl.kind || null, even: pl.even !== undefined ? pl.even : null, day: pl.day, until: pl.until || 6, at: pl.at || 'skole', extra: (pl.extra || []).slice() }, u = null;
    function lagre() {  // hvert valg lagres, så datoene under alltid stemmer
      if (a.kind && a.even === null) { T.tegn(); return; }
      send('stay', { id: id, kind: a.kind, even: a.even, day: a.day, until: a.until, extra: a.extra, at: a.at });
    }
    function rad(verdi, valg, f) { return h('div', { 'class': 'valg' }, valg.map(function (x) { return h('button', { 'class': verdi === x[0] ? 'paa' : '', 'aria-pressed': String(verdi === x[0]), onclick: function () { f(x[0]); lagre(); }, text: x[1] }); })); }
    function dager(l) { return l.map(function (d) { return [d, T.stor(T.DAGER[(d + 1) % 7])]; }); }
    T.visArk(function () {
      p = hent(); var bytter = (p.stay && p.stay.swaps) || [], partall = T.ukenr(T.naa()) % 2 === 0, delt = [];
      if (a.kind) {
        delt = [h('p', { 'class': 'ledetekst', text: a.kind === 'uker' ? 'Hvilke uker er ' + p.name + ' her?' : 'Hvilke helger er ' + p.name + ' her?' }), rad(a.even, [[true, 'Partallsuker'], [false, 'Oddetallsuker']], function (v) { a.even = v; }),
          h('p', { 'class': 'svak', text: 'Dette er uke ' + T.ukenr(T.naa()) + ', ' + (partall ? 'en partallsuke.' : 'en oddetallsuke.') })];
        if (a.even !== null) {
          delt = delt.concat(a.kind === 'uker' ? [h('p', { 'class': 'ledetekst', text: 'Hvilken dag bytter dere?' }), rad(a.day, dager([0, 1, 2, 3, 4, 5, 6]), function (v) { a.day = v; }), a.day >= 4 ? h('p', { 'class': 'svak', text: 'Barnet kommer ' + T.DAGER[(a.day + 1) % 7] + ' før uka begynner.' }) : null] :
            [h('p', { 'class': 'ledetekst', text: 'Dagen barnet kommer' }), rad(a.day, dager([3, 4, 5]), function (v) { a.day = v; }), h('p', { 'class': 'ledetekst', text: 'Dagen barnet drar' }), rad(a.until, [[6, 'Søndag'], [7, 'Mandag']], function (v) { a.until = v; }),
              h('p', { 'class': 'ledetekst', text: 'Er barnet også her en fast dag hver uke?' }), h('div', { 'class': 'valg' }, dager([0, 1, 2, 3]).map(function (d) { var x = a.extra.indexOf(d[0]); return h('button', { 'class': x >= 0 ? 'paa' : '', 'aria-pressed': String(x >= 0), onclick: function () { if (x >= 0) { a.extra.splice(x, 1); } else { a.extra.push(d[0]); } lagre(); }, text: d[1] }); }))]);
        }
      }
      if (a.kind && a.even !== null) {
        delt = delt.concat([h('p', { 'class': 'ledetekst', text: 'Når på dagen bytter dere?' }), h('div', { 'class': 'valg' }, [h('button', { 'class': a.at === 'skole' ? 'paa' : '', 'aria-pressed': String(a.at === 'skole'), onclick: function () { a.at = 'skole'; lagre(); }, text: 'Via skolen' }),
          h('button', { 'class': a.at !== 'skole' ? 'paa' : '', 'aria-pressed': String(a.at !== 'skole'), onclick: function () { if (a.at === 'skole') { a.at = '17:00'; } lagre(); }, text: 'Et klokkeslett' }), a.at === 'skole' ? null : klokkefelt(a.at, 'Når bytter dere?', function (v) { a.at = v; lagre(); })]),
          a.at === 'skole' ? h('p', { 'class': 'svak', text: p.name + ' kommer hit etter skolen, og drar herfra til skolen.' }) : null]);
      }
      if (p.stay && p.stays.length) { delt.push(h('div', { 'class': 'hjemneste' }, [h('b', { text: 'Da er ' + p.name + ' her' })].concat(p.stays.map(function (x) { return h('span', { text: periodeKort(x) }); })))); }
      if (p.stay && p.two_odd && a.kind) { delt.push(h('p', { 'class': 'nyrett', text: 'I år har kalenderen 53 uker. Uke 53 og uke 1 er begge oddetallsuker, så det blir to like uker etter hverandre. Har dere avtalt noe annet, legger dere inn et unntak.' })); }
      delt.push(h('p', { 'class': 'ledetekst', text: 'Unntak, for eksempel i ferien' }));
      delt = delt.concat(bytter.map(function (x) { return h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: x.here ? 'Barnet er her' : 'Barnet er ikke her' }), h('span', { text: periodeKort(x) })]), knapp('Fjern', function () { send('stay/swap/delete', { id: id, swap: x.id }); })]); }));
      if (u) {
        delt = delt.concat([h('div', { 'class': 'valg' }, [[true, 'Barnet er her'], [false, 'Barnet er ikke her']].map(function (x) { return h('button', { 'class': u.here === x[0] ? 'paa' : '', 'aria-pressed': String(u.here === x[0]), onclick: function () { u.here = x[0]; T.tegn(); }, text: x[1] }); })),
          h('div', { 'class': 'datoer' }, [datofelt(u, 'first', 'Fra og med'), datofelt(u, 'last', 'Til og med')]), h('div', { 'class': 'rad' }, [knapp('Legg inn', function () { send('stay/swap', { id: id, here: u.here, first: u.first, last: u.last }, 'Unntaket er lagt inn.').then(function (j) { if (j) { u = null; T.tegn(); } }); }, true), knapp('Avbryt', function () { u = null; T.tegn(); })])]);
      } else { delt.push(h('button', { 'class': 'lenke', onclick: function () { var i = T.iso(T.naa()); u = { here: true, first: i, last: i }; T.tegn(); var e = document.querySelector('.ark'); if (e) { e.scrollTop = 99999; } }, text: 'Legg inn et unntak' })); }
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Når er ' + p.name + ' her?' }), rad(a.kind, [[null, 'Hele tiden'], ['uker', 'Annenhver uke'], ['helger', 'Annenhver helg']], function (v) { if (v !== a.kind) { a.kind = v; a.day = v === 'helger' ? 4 : 6; } })].concat(delt).concat([
        a.kind ? h('p', { 'class': 'svak', text: 'Når ' + p.name + ' ikke er her, viser ikke tavla skole, faste ting å huske eller når dere må gå på faste treninger. Oppdragene i huset går til de andre barna. Forestillinger, avslutninger og andre avtaler står på tavla uansett.' }) : null, h('div', { 'class': 'rad fast' }, [knapp('Lukk', T.lukk, true)])]));
    });
  }
  // Én linje for hver person, så det er lett å se hvem som mangler
  function telefonBoks() {
    if (!data.phone_list.length) { return boks('Telefoner', [h('p', { 'class': 'svak', text: 'Installer appen Home Assistant på telefonen, og logg inn der. Da kan dere velge den her.' })]); }
    return boks('Telefoner', [h('p', { 'class': 'svak', text: 'Hvem har hvilken telefon? Da går varslene til rett person.' })].concat(folk().map(function (p) {
      var selv = (p.auto_phone || []).join(', '), s = h('select', { 'class': 'velg', 'aria-label': 'Telefonen til ' + p.name }, [selv ? h('option', { value: '', raa: selv }) : h('option', { value: '', text: 'Ikke valgt' })].concat(data.phone_list.filter(function (x) { return x.name !== selv; }).map(function (x) { return h('option', { value: x.id, raa: x.name }); })));
      s.value = p.phone || ''; if (s.selectedIndex < 0) { s.value = ''; }
      s.addEventListener('change', function () { send('person/phone', { id: p.id, phone: s.value || null }, 'Lagret.'); });
      return h('div', { 'class': 'valglinje' }, [T.hode(p), h('span', { 'class': 'hva1' }, [h('b', { text: p.name }), selv && !p.phone ? h('span', { text: 'Funnet av seg selv' }) : null]), s]);
    })));
  }
  function personArk(p) {
    var brukt = st.people.map(function (x) { return x.avatar; }), bruktF = st.people.map(function (x) { return x.color; }), a = p ? { id: p.id, name: p.name, avatar: p.avatar, color: p.color, photo: p.photo, calendars: (p.calendars || []).slice(), tracker: p.tracker || '' } : { name: '', avatar: T.DYR.filter(function (d) { return brukt.indexOf(d) < 0; })[0] || 'rev', color: FARGER.filter(function (f) { return bruktF.indexOf(f) < 0; })[0] || FARGER[0] };
    var skole = [], i, slett = false, rort = !!(p && p.school); a.sted = p ? sted(p) : null; a.stedsnavn = (p && p.place && p.place.name) || ''; a.sfo = !!(p && p.school && Object.keys(p.school).some(function (d) { return p.school[d].length > 2; }));
    for (i = 0; i < 5; i += 1) { var t = p && p.school && p.school[i]; skole.push({ med: p && p.school ? !!t : true, fra: t ? t[0] : '08:30', til: t ? t[1] : '14:00', sfo: (t && t[2]) || '16:30', harSfo: !a.sfo || !t || t.length > 2 }); }
    a.calendars = a.calendars || []; a.tracker = a.tracker || '';
    T.visArk(function lag() {
      var vis = h('div', { 'class': 'portrett' }, [T.hode(a)]), tider = h('div');
      function klokke(d, n, tekst) { var x = h('input', { type: 'time', 'class': 'liten', value: d[n], 'aria-label': tekst }); x.addEventListener('change', function () { if (x.value) { d[n] = x.value; rort = true; } }); return x; }
      function malTider() {
        tider.innerHTML = ''; if (!a.sted) { return; } var hva = a.sted === 'barnehage' ? 'Ikke barnehage' : 'Ikke skole', medSfo = a.sted === 'barneskole' && a.sfo;
        skole.forEach(function (d, nr) { var navn = T.stor(T.DAGER[nr + 1]); tider.appendChild(h('div', { 'class': 'skoledag' }, [h('button', { 'class': 'dagknapp' + (d.med ? ' paa' : ''), 'aria-pressed': String(d.med), onclick: function () { d.med = !d.med; malTider(); }, text: navn })].concat(d.med ? [klokke(d, 'fra', navn + ' fra'), h('span', { text: 'til' }), klokke(d, 'til', navn + ' til')] : [h('span', { 'class': 'svak', text: hva })])));
          if (d.med && medSfo) { tider.appendChild(h('div', { 'class': 'skoledag' }, [h('button', { 'class': 'dagknapp' + (d.harSfo ? ' paa' : ''), 'aria-pressed': String(d.harSfo), 'aria-label': navn + ', SFO', onclick: function () { d.harSfo = !d.harSfo; malTider(); }, text: 'SFO' })].concat(d.harSfo ? [h('span', { text: 'til' }), klokke(d, 'sfo', navn + ' SFO til')] : []))); } });
      }
      // Er ingen dager valgt når bryteren trykkes, begynner den med alle
      function byttSfo() { if (!skole.some(function (d) { return d.med && d.harSfo; })) { skole.forEach(function (d) { d.harSfo = true; }); } malTider(); }
      malTider();
      return T.bakgrunn([h('h2', { 'class': 'stor', text: p ? p.name : 'Ny person' }), h('div', { 'class': 'personrad' }, [vis, h('div', null, [p && p.kid ? h('p', { 'class': 'svak', text: 'Navnet endres i innstillingene til Familie-oppdrag.' }) : felt(a, 'name', 'Navn', 24), h('div', { 'class': 'valg' }, [T.filknapp('bildefil', ' sterk', 'Velg bilde', { accept: 'image/*' }, function (l) { if (!nokkel || !T.arkOppe()) { T.si(LAAST_UNDERVEIS, true); return; } bildeArk(l[0], a, lag); }), a.photo || a.nyttBilde ? knapp('Bruk dyr i stedet', function () { a.photo = a.nyttBilde = null; a.vekk = true; T.tegn(); }) : null])])]),
        h('p', { 'class': 'ledetekst', text: a.photo || a.nyttBilde ? 'Farge' : 'Velg et dyr og en farge' }), a.photo || a.nyttBilde ? null : h('div', { 'class': 'dyrene' }, T.DYR.map(function (d) { return h('button', { 'class': a.avatar === d ? 'paa' : '', 'aria-label': d, 'aria-pressed': String(a.avatar === d), onclick: function () { a.avatar = d; T.tegn(); } }, [T.hode({ avatar: d, color: a.color })]); })),
        h('div', { 'class': 'fargene1' }, FARGER.map(function (f) { return h('button', { 'class': a.color === f ? 'paa' : '', style: 'background:' + f, 'aria-label': 'Farge ' + f, 'aria-pressed': String(a.color === f), onclick: function () { a.color = f; T.tegn(); } }); })),
        data.calendars && data.calendars.length ? h('p', { 'class': 'ledetekst', text: 'Hvilken kalender er personens egen? Felles kalendere lar du stå.' }) : null, data.calendars && data.calendars.length ? h('div', { 'class': 'valg' }, data.calendars.map(function (c) { var x = a.calendars.indexOf(c.id); return h('button', { 'class': x >= 0 ? 'paa' : '', 'aria-pressed': String(x >= 0), onclick: function () { if (x >= 0) { a.calendars.splice(x, 1); } else { a.calendars.push(c.id); } T.tegn(); }, text: c.name }); })) : null,
        data.trackers && data.trackers.length ? h('p', { 'class': 'ledetekst', text: 'Hvem i Home Assistant viser om personen er hjemme?' }) : null, data.trackers && data.trackers.length ? h('div', { 'class': 'valg' }, [{ id: '', name: 'Samme navn' }].concat(data.trackers).map(function (c) { return h('button', { 'class': a.tracker === c.id ? 'paa' : '', onclick: function () { a.tracker = c.id; T.tegn(); }, text: c.name }); })) : null,
        h('p', { 'class': 'ledetekst', text: 'Barnehage eller skole?' }), h('div', { 'class': 'valg' }, [[null, 'Nei']].concat(STEDER).map(function (s) { return h('button', { 'class': a.sted === s[0] ? 'paa' : '', 'aria-pressed': String(a.sted === s[0]), onclick: function () { a.sted = s[0]; if (s[0] && !rort) { skole.forEach(function (d) { d.fra = s[2]; d.til = s[3]; }); } T.tegn(); }, text: s[1] }); })),
        a.sted ? felt(a, 'stedsnavn', a.sted === 'barnehage' ? 'Navn på barnehagen (kan stå tomt)' : 'Navn på skolen (kan stå tomt)', 40) : null, a.sted === 'barneskole' ? bryter(a, 'sfo', 'Går på SFO etter skolen', byttSfo) : null, tider,
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () {
          if (!a.name.trim()) { T.si('Skriv et navn.', true); return; }
          var s = {}; if (a.sted) { skole.forEach(function (d, nr) { if (d.med) { s[nr] = [d.fra, d.til].concat(a.sted === 'barneskole' && a.sfo && d.harSfo ? [d.sfo] : []); } }); }
          T.lukk(); send('person', { id: a.id, name: a.name, avatar: a.avatar, color: a.color, calendars: a.calendars, tracker: a.tracker, school: s, place: { kind: a.sted, name: a.stedsnavn }, photo: a.nyttBilde || (a.vekk ? '' : null) }, a.name + ' er lagret.', lag);
        }, true), knapp('Avbryt', T.lukk), p && !p.kid ? knapp(slett ? 'Trykk igjen for å fjerne' : 'Fjern', function () { if (!slett) { slett = true; T.tegn(); return; } T.lukk(); send('person/delete', { id: p.id }, p.name + ' er fjernet fra tavla.'); }) : null])]);
    });
  }
  // Bildet flyttes med fingeren, og skjæres rundt her. Bare det ferdige, lille bildet sendes til Home Assistant.
  function bildeArk(fil, a, tilbake) {
    var img = new Image(), url = URL.createObjectURL(fil), N = 280, c = h('canvas', { width: N, height: N, 'class': 'skjaer' }), g = c.getContext('2d'), b = { x: 0, y: 0, z: 1, r: 0 }, dra = null;
    function tegnTil(ctx, S) { var k = S / N, s = N / Math.min(img.width, img.height) * b.z; ctx.setTransform(1, 0, 0, 1, 0, 0); ctx.clearRect(0, 0, S, S); ctx.save(); ctx.beginPath(); ctx.arc(S / 2, S / 2, S / 2, 0, 7); ctx.clip(); ctx.translate(S / 2 + b.x * k, S / 2 + b.y * k); ctx.rotate(b.r * Math.PI / 2); ctx.scale(s * k, s * k); ctx.drawImage(img, -img.width / 2, -img.height / 2); ctx.restore(); }
    function tegn() { var s = N / Math.min(img.width, img.height) * b.z, bw = (b.r % 2 ? img.height : img.width) * s, bh = (b.r % 2 ? img.width : img.height) * s, mx = (bw - N) / 2, my = (bh - N) / 2; b.x = Math.max(-mx, Math.min(mx, b.x)); b.y = Math.max(-my, Math.min(my, b.y)); tegnTil(g, N); }
    function pkt(e) { var t = e.touches ? e.touches[0] : e; return [t.clientX, t.clientY]; }
    function ned(e) { dra = pkt(e); e.preventDefault(); } function flytt(e) { if (!dra) { return; } var p = pkt(e); b.x += p[0] - dra[0]; b.y += p[1] - dra[1]; dra = p; tegn(); e.preventDefault(); } function opp() { dra = null; }
    c.addEventListener('mousedown', ned); c.addEventListener('mousemove', flytt); c.addEventListener('mouseup', opp); c.addEventListener('mouseleave', opp); c.addEventListener('touchstart', ned, { passive: false }); c.addEventListener('touchmove', flytt, { passive: false }); c.addEventListener('touchend', opp);
    img.onerror = function () { URL.revokeObjectURL(url); T.visArk(tilbake); T.si('Klarte ikke å åpne bildet. Prøv et annet.', true); };
    img.onload = function () {
      tegn();
      T.visArk(function () {
        var z = h('input', { type: 'range', min: 100, max: 300, value: b.z * 100, 'aria-label': 'Nærmere' }); z.addEventListener('input', function () { b.z = z.value / 100; tegn(); });
        return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Plasser bildet' }), h('p', { 'class': 'svak', text: 'Dra i bildet for å flytte det.' }), c, z, h('div', { 'class': 'rad' }, [knapp('Bruk bildet', function () { var u = document.createElement('canvas'); u.width = u.height = 240; tegnTil(u.getContext('2d'), 240); a.nyttBilde = u.toDataURL('image/png'); a.vekk = false; URL.revokeObjectURL(url); T.visArk(tilbake); }, true), knapp('Snu', function () { b.r = (b.r + 1) % 4; tegn(); }), knapp('Avbryt', function () { T.visArk(tilbake); })])]);
      });
    };
    img.src = url;
  }

  // ---------- buss og avfall ----------
  var UKER = [[1, 'Hver uke'], [2, 'Annenhver uke'], [3, 'Hver 3. uke'], [4, 'Hver 4. uke'], [6, 'Hver 6. uke'], [8, 'Hver 8. uke']], DUNKFARGER = ['#454d55', '#6b4a2f', '#5a9a34', '#2f7a48', '#2f7fd1', '#1f8a8a', '#8a4fc4', '#c0307a', '#c62f2f', '#e08a1e', '#d9b400', '#8b949b'];
  function sokefelt(plass, hent) { var i = h('input', { type: 'search', maxlength: 60, placeholder: plass, 'aria-label': plass }); function gaa() { if (i.value.trim().length > 1) { i.blur(); hent(i.value.trim()); } } i.addEventListener('keydown', function (e) { if (e.key === 'Enter') { gaa(); } }); return h('div', { 'class': 'felt' }, [i, knapp('Søk', gaa, true)]); }
  function uteDel() {
    var a = data.waste;
    return [boks('Holdeplasser', data.stops.length ? data.stops.map(function (s) { return h('button', { 'class': 'post1', onclick: function () { stoppArk(s); } }, [h('span', { 'class': 'hodet stoppikon' }, [T.kjoretoy('buss')]), h('span', { 'class': 'hva1' }, [h('b', { text: s.name }), h('span', { text: (s.routes.length ? s.routes.length + (s.routes.length === 1 ? ' linje' : ' linjer') : 'Alle linjer') + (s.walk ? ', ' + s.walk + ' min å gå' : '') })])]); }) : [h('p', { 'class': 'svak', text: 'Legg til holdeplassen dere bruker, så ser alle når de må gå.' })], data.stops.length < 4 ? knapp('Legg til holdeplass', finnStopp, true) : null),
      postBoks(),
      boks('Avfall', a.next.length ? a.next.map(function (x) { var d = T.fraIso(x.date), n = Math.round((d - T.fraIso(T.iso(T.naa()))) / 864e5); return h('button', { 'class': 'post1', 'aria-label': 'Farge på dunken: ' + x.name, onclick: function () { fargeArk(x); } }, [T.dunk(x), h('span', { 'class': 'hva1' }, [h('b', { text: x.name }), h('span', { text: n === 0 ? 'Hentes i dag' : n === 1 ? 'Hentes i morgen' : T.stor(T.DAGER[d.getDay()]) + ' ' + T.datoTekst(x.date) + ', om ' + n + ' dager' })])]); }).concat([h('p', { 'class': 'svak', text: 'Trykk på en dunk for å gi den samme farge som hos dere.' }), bryter({ p: a.remind.on }, 'p', 'Varsel på telefonen kvelden før', function () { send('remind', kopi(a.remind, 'on', !a.remind.on)); }), a.remind.on ? chips(a.remind.time, ['17:00', '18:00', '19:00', '20:00', '21:00'].map(function (x) { return [x, 'Kl. ' + x]; }), function (v) { send('remind', kopi(a.remind, 'time', v)); }) : null, a.remind.on ? h('div', { 'class': 'rad' }, [a.phones ? knapp('Send et prøvevarsel', function () { send('remind/test', {}, 'Prøvevarselet er sendt.'); }) : h('p', { 'class': 'feiltekst', text: 'Ingen telefoner er valgt. Velg dem i Home Assistant: Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Voksne, tilgang og varsler.' })]) : null]) : [h('p', { 'class': 'svak', text: 'Ingen tømmedager ennå. Velg en av måtene under.' })]),
      boks('Hvor tømmedagene kommer fra', [a.calendars.length ? h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: 'Kalender i Home Assistant' }), h('span', { text: a.calendars.join(', ') })])]) : null,
        a.sensors.length ? h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: 'Sensorer i Home Assistant' }), h('span', { text: a.sensors.join(', ') })])]) : null,
        a.address ? h('div', { 'class': 'post1' }, [h('span', { 'class': 'hva1' }, [h('b', { text: a.address.name }), h('span', { text: 'Fra ' + (a.address.from || 'Trondheim Renholdsverk') + ', oppdateres av seg selv' })]), knapp('Fjern', function () { send('waste/address', { id: null }); })]) : null].concat(a.plans.map(function (p) { return h('button', { 'class': 'post1', onclick: function () { planArk(p); } }, [T.dunk({ kind: p.kind, color: dunkfarge(p.kind) }), h('span', { 'class': 'hva1' }, [h('b', { text: p.name }), h('span', { text: ukeTekst(p) })])]); })).concat([
        h('div', { 'class': 'rad' }, [knapp('Legg inn selv', function () { planArk(null); }, true), a.lookup && !a.address ? knapp('Søk opp adressen', finnAdresse) : null]),
        a.calendars.length || a.sensors.length ? null : h('p', { 'class': 'svak', text: 'Oppslaget dekker Trondheim, Molde, Hustadvika, Aukra, Gjemnes og Rauma. Bor dere et annet sted? Installer Waste Collection Schedule fra Marketplace og legg inn adressen der. Den dekker mange kommuner i Norge og andre land, og dagene kommer hit av seg selv.' }),
        a.sensors.length ? null : h('p', { 'class': 'svak', text: 'Har dere sensorer med tømmedagene? Velg dem i Home Assistant: Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Familietavla.' })]))];
  }
  // Posten: skriv postnummeret der det finnes et oppslag, ellers velges dagene
  var postDager = null;
  function postBoks() {
    var p = data.mail, satt = !!(p.code || p.plan);
    function naar(d) { var x = T.fraIso(d), n = Math.round((x - T.fraIso(T.iso(T.naa()))) / 864e5); return n === 0 ? 'I dag' : n === 1 ? 'I morgen' : T.stor(T.DAGER[x.getDay()]) + ' ' + x.getDate() + '. ' + T.MND[x.getMonth()]; }
    if (postDager || !satt && !p.lookup) {
      var a = postDager = postDager || { uker: p.plan ? p.plan.map(function (w) { return w.slice(); }) : [[0, 1, 2, 3, 4]] };
      return boks('Posten', a.uker.map(function (uke, nr) {
        return h('div', null, [h('p', { 'class': 'ledetekst', text: a.uker.length === 1 ? 'Hvilke dager kommer posten?' : nr ? 'Neste uke' : 'Denne uka' }), h('div', { 'class': 'valg' }, T.KORT.map(function (k, i) {
          var paa = uke.indexOf(i) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), 'aria-label': T.DAGER[(i + 1) % 7], onclick: function () { if (paa) { uke.splice(uke.indexOf(i), 1); } else { uke.push(i); } T.tegn(); }, text: k }); }))]);
      }).concat([bryter({ p: a.uker.length === 2 }, 'p', 'Annenhver uke er ulik', function () { a.uker = a.uker.length === 2 ? [a.uker[0]] : a.uker[0].slice().sort().join() === '0,1,2,3,4' ? [[0, 2, 4], [1, 3]] : [a.uker[0], [0, 1, 2, 3, 4].filter(function (d) { return a.uker[0].indexOf(d) < 0; })]; T.tegn(); }),
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () { send('mail/plan', { weeks: a.uker }, function () { postDager = null; return 'Lagret.'; }); }, true), satt || p.lookup ? knapp('Avbryt', function () { postDager = null; T.tegn(); }) : null])]));
    }
    if (satt) {
      return boks('Posten', [h('div', { 'class': 'post1' }, [h('span', { 'class': 'postbilde' }, [T.brev()]), h('span', { 'class': 'hva1' }, [h('b', { text: p.next.length ? naar(p.next[0]) : 'Ingen dager ennå' }), p.next.length > 1 ? h('span', { text: 'Deretter ' + p.next.slice(1).map(naar).map(T.liten).join(' og ') }) : null,
        p.code ? h('span', { text: 'Fra ' + p.from + ', postnummer ' + p.code }) : null]), p.plan ? knapp('Endre', function () { postDager = { uker: p.plan.map(function (w) { return w.slice(); }) }; T.tegn(); }) : null, knapp('Fjern', function () { send('mail/off', {}, 'Posten er fjernet fra tavla.'); })])]);
    }
    var inp = h('input', { type: 'text', inputmode: 'numeric', maxlength: 6, placeholder: 'Postnummer', 'aria-label': 'Postnummer' });
    function hent() { if (inp.value.trim()) { send('mail/code', { code: inp.value }, 'Posten er på tavla.'); } }
    inp.addEventListener('keydown', function (e) { if (e.key === 'Enter') { hent(); } });
    return boks('Posten', [h('p', { 'class': 'svak', text: 'Skriv postnummeret, så viser tavla hvilke dager posten kommer.' }), h('div', { 'class': 'felt' }, [inp, knapp('Hent', hent, true)]), h('button', { 'class': 'lenke', onclick: function () { postDager = { uker: [[0, 1, 2, 3, 4]] }; T.tegn(); }, text: 'Velg dagene selv' })]);
  }
  function dunkfarge(kind) { return data.waste.kinds.filter(function (k) { return k.id === kind; })[0].color; }
  function ukeTekst(p) { if (p.weeks > 2) { return T.t('Hver ' + p.weeks + '. uke') + ', ' + T.t(T.DAGER[T.fraIso(p.first).getDay()]); } return (UKER.filter(function (u) { return u[0] === p.weeks; })[0] || [0, 'Hver ' + p.weeks + '. uke'])[1] + ', ' + T.DAGER[T.fraIso(p.first).getDay()]; }
  function finnStopp() {
    var treff = null, tekst = '';
    T.visArk(function lag() {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Finn holdeplassen' }), sokefelt('Navnet på holdeplassen', function (q) { tekst = 'Søker …'; treff = []; T.tegn(); send('stop/search', { text: q }).then(function (j) { treff = j ? j.result : []; tekst = treff.length ? '' : 'Fant ingen. Prøv bare det første ordet i navnet.'; T.tegn(); }); }), tekst ? h('p', { 'class': 'svak luft1', text: tekst }) : null]
        .concat((treff || []).map(function (x) { return h('button', { 'class': 'post1', onclick: function () { stoppArk({ stop: x.id, name: x.name, walk: 5, routes: [] }); } }, [h('span', { 'class': 'hodet stoppikon' }, [T.kjoretoy(x.modes[0])]), h('span', { 'class': 'hva1' }, [h('b', { text: x.name }), h('span', { text: x.place })])]); })).concat([h('div', { 'class': 'rad' }, [knapp('Avbryt', T.lukk)])]));
    });
  }
  function stoppArk(s) {
    var a = { id: s.id, stop: s.stop, name: s.name, walk: s.walk, routes: s.routes.slice() }, linjer = null;
    T.visArk(function lag() {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: s.name }), h('div', { 'class': 'tellere' }, [tallfelt(a, 'walk', 'Minutter å gå dit', 1, 60)]), h('p', { 'class': 'ledetekst', text: 'Hvilke bruker dere? Velger dere ingen, vises alle.' }),
        linjer ? linjer.length ? h('div', { 'class': 'linjevalg' }, linjer.map(function (r) { var i = a.routes.indexOf(r.route); return h('button', { 'class': 'post1', role: 'checkbox', 'aria-checked': String(i >= 0), onclick: function () { if (i >= 0) { a.routes.splice(i, 1); } else { a.routes.push(r.route); } T.tegn(); } }, [h('i', { 'class': 'rute' + (i >= 0 ? ' med' : '') }), h('span', { 'class': 'linje1' }, [T.kjoretoy(r.mode), h('b', { text: r.line })]), h('span', { 'class': 'hva1' }, [h('span', { text: r.to.join(', ') })])]); })) : h('p', { text: 'Ingen avganger det neste døgnet. Prøv igjen en annen dag.' }) : h('p', { 'class': 'svak', text: 'Henter linjene …' }),
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () { T.lukk(); send('stop', a, a.name + ' er lagret.', lag); }, true), knapp('Avbryt', T.lukk), s.id ? knapp('Fjern', function () { T.lukk(); send('stop/delete', { id: s.id }, s.name + ' er fjernet.'); }) : null])]);
    });
    send('stop/routes', { stop: s.stop }).then(function (j) {
      linjer = j ? j.result : [];
      a.routes.forEach(function (r) { if (!linjer.some(function (x) { return x.route === r; })) { linjer.push({ route: r, line: r.split('|')[0].replace(/^.*[:_]/, ''), mode: 'buss', to: ['Går ikke det neste døgnet'] }); } });  // valget skal ikke forsvinne på en helligdag
      if (document.querySelector('.ark')) { T.tegn(); }
    });
  }
  function finnAdresse() {
    var treff = null, tekst = '';
    T.visArk(function lag() {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Finn adressen' }), sokefelt('Adresse, for eksempel Storgata 1', function (q) { tekst = 'Søker …'; treff = []; T.tegn(); send('waste/search', { text: q }).then(function (j) { treff = j ? j.result : []; tekst = treff.length ? '' : 'Fant ikke adressen. Oppslaget dekker Trondheim, Molde, Hustadvika, Aukra, Gjemnes og Rauma.'; T.tegn(); }); }), tekst ? h('p', { 'class': 'svak luft1', text: tekst }) : null]
        .concat((treff || []).map(function (x) { return h('button', { 'class': 'post1', onclick: function () { T.lukk(); send('waste/address', x, 'Tømmedagene for ' + x.name + ' er hentet.'); } }, [h('span', { 'class': 'hva1' }, [h('b', { raa: x.name }), x.from ? h('span', { raa: x.from }) : null])]); })).concat([h('div', { 'class': 'rad' }, [knapp('Avbryt', T.lukk)])]));
    });
  }
  function planArk(p) {
    var a = p ? { id: p.id, kind: p.kind, first: p.first, weeks: p.weeks } : { kind: 'rest', first: T.iso(T.naa()), weeks: 2 };
    T.visArk(function lag() {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: p ? 'Endre tømmedag' : 'Hva hentes?' }), h('div', { 'class': 'dunkvalg' }, data.waste.kinds.map(function (k) { return h('button', { 'class': a.kind === k.id ? 'paa' : '', 'aria-pressed': String(a.kind === k.id), onclick: function () { a.kind = k.id; T.tegn(); } }, [T.dunk({ kind: k.id, color: k.color }), h('span', { text: k.name })]); })),
        h('div', { 'class': 'datoer' }, [datofelt(a, 'first', 'En dag det hentes')]), h('p', { 'class': 'ledetekst', text: 'Hvor ofte?' }), h('div', { 'class': 'valg' }, UKER.map(function (u) { return h('button', { 'class': a.weeks === u[0] ? 'paa' : '', onclick: function () { a.weeks = u[0]; T.tegn(); }, text: u[1] }); })),
        h('div', { 'class': 'rad' }, [knapp('Lagre', function () { T.lukk(); send('waste/plan', a, 'Tømmedagen er lagret.', lag); }, true), knapp('Avbryt', T.lukk), p ? knapp('Slett', function () { T.lukk(); send('waste/plan/delete', { id: p.id }, p.name + ' er fjernet.'); }) : null])]);
    });
  }
  function fargeArk(x) { T.visArk(function () { return T.bakgrunn([h('h2', { 'class': 'stor', text: x.name }), h('p', { 'class': 'ledetekst', text: 'Hvilken farge har dunken hos dere?' }), h('div', { 'class': 'dunkvalg' }, DUNKFARGER.map(function (f) { return h('button', { 'class': f === x.color ? 'paa' : '', 'aria-label': 'Farge ' + f, onclick: function () { T.lukk(); send('waste/color', { kind: x.kind, color: f }); } }, [T.dunk({ kind: x.kind, color: f })]); })), h('div', { 'class': 'rad' }, [knapp('Avbryt', T.lukk)])]); }); }

  // ---------- bilder ----------
  function chips(v, l, f) { return h('div', { 'class': 'valg' }, l.map(function (x) { var b = h('button', { 'class': v === x[0] ? 'paa' : '', 'aria-pressed': String(v === x[0]), onclick: function () { f(x[0]); } }); if (x[2]) { b.textContent = x[1]; } else { b.textContent = T.t(x[1]); } return b; })); }
  function klokkefelt(v, tekst, f) { var x = h('input', { type: 'time', 'class': 'liten', value: v, 'aria-label': tekst }); x.addEventListener('change', function () { if (x.value) { f(x.value); } }); return x; }
  function kopi(o, n, v) { var a = {}; Object.keys(o).forEach(function (k) { a[k] = o[k]; }); a[n] = v; return a; }
  var visFlere = 24;
  function visFil(i, sti) { T.hentFil(sti, function (u, egen) { if (u) { i.onload = function () { if (egen) { URL.revokeObjectURL(u); } }; i.src = u; } }); }
  function bilderDel() {
    var s = st.show, l = data.pictures;
    function sett(n) { return function (v) { send('show', kopi(s, n, v)); }; }
    function leggInn(f) { var alle = f.length, n = 0, gikk = 0, stopp = false; if (!nokkel) { T.si(LAAST_UNDERVEIS, true); return; } (function neste() {
      var x = f.shift(); if (!x) { window.SKJERM.hold(15000); if (alle === 1 && !gikk) { if (!stopp) { T.si('Klarte ikke å åpne bildet. Prøv et annet.', true); } } else { T.si(gikk === alle ? gikk + (gikk === 1 ? ' bilde er lagt inn.' : ' bilder er lagt inn.') : gikk + ' av ' + alle + (stopp ? ' bilder ble lagt inn. Prøv igjen med resten.' : ' bilder ble lagt inn. Resten kunne ikke åpnes.'), gikk < alle); } return; }
      window.SKJERM.hold(300000, true);  // Foreldre låses ikke mens bildene sendes
      n += 1; T.si('Legger inn ' + n + ' av ' + alle + ' …'); window.SKJERM.krymp(x, 1920, .85, function (d) { if (!d) { neste(); return; } send('picture', { data: d }).then(function (j) { if (j) { gikk += 1; } else { stopp = true; } if (nokkel) { neste(); } else { window.SKJERM.hold(15000); T.si(LAAST_UNDERVEIS, true); } }); });
    })(); }
    return [boks('Når ingen bruker tavla', [bryter({ p: s.on }, 'p', 'Vis bilder og klokke', function () { send('show', kopi(s, 'on', !s.on)); }), !s.on ? null : h('p', { 'class': 'ledetekst', text: 'Begynn etter' }), !s.on ? null : chips(s.after, [[2, '2 min'], [5, '5 min'], [10, '10 min'], [30, '30 min']], sett('after')), !s.on ? null : h('p', { 'class': 'ledetekst', text: 'Nytt bilde' }), !s.on ? null : chips(s.every, [[10, 'Hvert 10. sekund'], [20, 'Hvert 20. sekund'], [60, 'Hvert minutt'], [600, 'Hvert 10. minutt']], sett('every')),
      bryter({ p: s.night }, 'p', 'Mørk skjerm om natta', function () { send('show', kopi(s, 'night', !s.night)); }), s.night ? h('div', { 'class': 'skoledag' }, [h('span', { text: 'Fra' }), klokkefelt(s.from, 'Mørk fra', sett('from')), h('span', { text: 'til' }), klokkefelt(s.to, 'Mørk til', sett('to'))]) : null,
      h('p', { 'class': 'svak', text: 'Trykk på skjermen for å komme tilbake. Gjelder ikke på telefoner.' }), l.length ? h('div', { 'class': 'rad' }, [knapp('Vis nå', function () { T.hvil(true); })]) : null]),
    boks('Bildene' + (l.length ? ' (' + l.length + ')' : ''), [h('div', { 'class': 'rad' }, [T.filknapp('visfiler', ' sterk', 'Legg til bilder', { accept: 'image/*', multiple: '' }, leggInn)]), h('div', { 'class': 'album' }, l.slice(0, visFlere).map(function (b) {
      var i = h('img', { alt: '' }); visFil(i, 'liten/' + b.id);
      return h('button', { 'aria-label': b.own ? 'Fjern bildet' : 'Bilde fra Media', onclick: function () { bildeValg(b); } }, [i]);
    })), l.length > visFlere ? knapp('Vis flere', function () { visFlere += 48; T.tegn(); }) : null, h('p', { 'class': 'svak', text: 'Dere kan også legge bilder i mappen «familietavla» under Media i Home Assistant. Bildene blir hjemme hos dere, og vises bare på tavla.' })])];
  }
  function bildeValg(b) { T.visArk(function () { var i = h('img', { 'class': 'stortbilde', alt: '' }); visFil(i, 'vis/' + b.id); return T.bakgrunn([i, b.own ? null : h('p', { 'class': 'svak', text: 'Bildet ligger i Media i Home Assistant, og slettes der.' }), h('div', { 'class': 'rad' }, [knapp('Lukk', T.lukk, true), b.own ? knapp('Slett bildet', function () { T.lukk(); send('picture/delete', { id: b.id }, 'Bildet er slettet.'); }) : null])]); }); }
  // ---------- skjermer som ikke kan logge inn ----------
  var nySkjerm = { kode: '', navn: '' }, slettSkjerm = null;
  function skjermDel() {
    var l = data.tablets;
    function barnet(t) { var k = data.kids.filter(function (x) { return x.id === t.kid; })[0]; return t.scope === 'tavle' ? 'Hele tavla' : k ? 'Bare barnesiden til ' + k.name : 'Bare barnesidene'; }
    return [boks('Koble til en skjerm', [h('p', { text: 'Et nettbrett som ikke kan logge inn i Home Assistant, får sin egen nøkkel. Åpne adressen på nettbrettet, og skriv inn koden det viser.' }),
      data.address ? h('p', { 'class': 'adressen', text: data.address }) : null,
      felt(nySkjerm, 'kode', 'Koden på skjermen', 12), felt(nySkjerm, 'navn', 'Navn, for eksempel: Kjøkkenet', 40),
      h('div', { 'class': 'rad' }, [knapp('Koble til', function () {
        if (!nySkjerm.kode.trim()) { T.si('Skriv inn koden som står på skjermen.', true); return; }
        send('skjerm/ny', { kode: nySkjerm.kode, navn: nySkjerm.navn }, 'Koblet til. Skjermen åpner tavla om noen sekunder.').then(function (j) { if (j) { nySkjerm = { kode: '', navn: '' }; T.tegn(); } });
      }, true)]), h('p', { 'class': 'svak', text: 'Bare en administrator i Home Assistant kan koble til skjermer. Skjermen må være på nettverket hjemme.' })]),
      boks('Skjermene', l.length ? l.map(function (t) {
        return h('div', { 'class': 'vente' }, [h('div', { 'class': 'hva1' }, [h('b', { raa: t.name }), h('span', { text: barnet(t) }), h('span', { text: t.seen ? 'Sist brukt ' + T.datoTekst(t.seen) : 'Koblet til ' + T.datoTekst(t.added) })]),
          h('div', { 'class': 'rad' }, [knapp(slettSkjerm === t.id ? 'Trykk igjen for å fjerne' : 'Fjern', function () { if (slettSkjerm === t.id) { slettSkjerm = null; send('skjerm/slett', { id: t.id }, 'Fjernet. Skjermen slipper ikke inn lenger.'); } else { slettSkjerm = t.id; T.tegn(); } }, slettSkjerm === t.id)])]);
      }) : [h('p', { 'class': 'svak', text: 'Ingen er koblet til. Skjermer som er logget inn i Home Assistant, trenger ikke dette.' })])];
  }

  // ---------- Velgeren og Styring ----------
  function styringDel() {
    var c = data.control, F = function (n) { return c.fahrenheit ? Math.round(n * 1.8 + 32) : n; };
    function lagre(n, v, ok) { return send('control', kopi({ on: c.on, back: c.back, hidden: c.hidden, join: c.join, switches: c.switches, min: c.min, max: c.max, own: c.own, dashboard: c.dashboard }, n, v), ok); }
    function skjult(a) { return c.hidden.indexOf(a.id) >= 0; }
    function grense(n, navn, fra, til) { return h('div', { 'class': 'teller' }, [h('span', { text: navn }), h('button', { 'class': 'rund', 'aria-label': 'Lavere', disabled: c[n] <= fra, onclick: function () { lagre(n, c[n] - 1); }, text: '–' }), h('b', { text: F(c[n]) + '°' }), h('button', { 'class': 'rund', 'aria-label': 'Høyere', disabled: c[n] >= til, onclick: function () { lagre(n, c[n] + 1); }, text: '+' })]); }
    return [boks('Velgeren og Styring', [bryter({ p: c.on }, 'p', 'Vis Styring', function () { lagre('on', !c.on); }),
      h('p', { 'class': 'svak', text: c.own ? '«Bytt» nederst til høyre går til Velgeren, der dere velger mellom Familien og Styring.' : 'Styring lages av områdene i Home Assistant: rom, lys, varme, musikk og dører. «Bytt» nederst til høyre går til Velgeren, der dere velger mellom Familien og Styring.' }),
      c.own ? null : h('p', { 'class': 'svak', text: 'Alle som bruker en skjerm med tavla på, kan styre lys, varme og musikk herfra. Å låse opp en dør eller åpne en port krever alltid PIN.' })])].concat(!c.on ? [] : [
      boks('Hva skal Styring vise?', egetValg(c, lagre)),
      boks('Tilbake til Velgeren', [chips(c.back, [[0, 'Aldri'], [2, '2 min'], [5, '5 min'], [10, '10 min'], [30, '30 min']], function (v) { lagre('back', v); }), h('p', { 'class': 'svak', text: 'Når ingen har brukt skjermen så lenge, og når bildene har vært framme. Rører noen skjermen da, åpnes det som passer best etter ti sekunder. Gjelder ikke på telefoner.' })]),
      c.own ? null : boks('Grenser for varme', [h('div', { 'class': 'tellere' }, [grense('min', 'Kaldest', 5, c.max - 1), grense('max', 'Varmest', c.min + 1, 35)]), h('p', { 'class': 'svak', text: 'Så langt kan varmen stilles fra tavla.' })]),
      c.own ? null : boks('Rommene', [h('p', { 'class': 'svak', text: 'Trykk på et rom for å skjule det, slå det sammen med et annet eller ta med brytere. Det som er skjult i Home Assistant, vises aldri.' })].concat(c.areas.map(function (a) {
        var med = c.join[a.id] && c.areas.filter(function (x) { return x.id === c.join[a.id]; })[0], n = a.all.filter(function (s) { return c.switches.indexOf(s.id) >= 0; }).length;
        return h('button', { 'class': 'post1' + (skjult(a) ? ' av' : ''), onclick: function () { romArk(a.id, lagre); } }, [h('span', { 'class': 'hva1' }, [h('b', { raa: a.name }), h('span', { text: skjult(a) ? 'Skjult' : med ? 'Sammen med ' + med.name : n ? n + (n === 1 ? ' bryter er med' : ' brytere er med') : a.floor || 'Ingen etasje' })])]);
      })).concat([h('p', { 'class': 'svak', text: 'Har alle rommene en etasje i Home Assistant, tegnes huset etasje for etasje.' })]))]);
  }
  function dashbordBorte() { var c = data.control; return c.on && c.own && c.ready && !!c.dashboard && !c.dashboards.some(function (x) { return x.id === c.dashboard; }); }
  function egetValg(c, lagre) {
    var valgt = c.dashboards.filter(function (x) { return x.id === c.dashboard; })[0], skjul = window.STYRING.meny();
    return [chips(c.own, [[false, 'Styring fra Familie-oppdrag'], [true, 'Vårt eget dashbord']], function (v) { lagre('own', v); })].concat(!c.own ? [] : [
      dashbordBorte() ? h('p', { 'class': 'borte', role: 'alert' }, [h('span', { text: 'Dashbordet ' + c.dashboard_name + ' finnes ikke lenger. Tavla viser vanlig Styring til dere velger et annet.' })]) : null,
      h('p', { 'class': 'ledetekst', text: 'Dashbord fra Home Assistant' }),
      c.dashboards.length ? chips(c.dashboard, c.dashboards.map(function (x) { return [x.id, x.name, true]; }), function (v) { lagre('dashboard', v); }) : h('p', { text: 'Fant ingen dashbord i Home Assistant.' }),
      c.dashboard || !c.dashboards.length ? null : h('p', { 'class': 'svak', text: 'Velg et dashbord. Til da viser tavla vanlig Styring.' }),
      valgt && valgt.admin ? h('p', { text: 'Dette dashbordet vises bare for administratorer i Home Assistant.' }) : null,
      h('p', { 'class': 'svak', text: 'Dashbordet vises som det er i Home Assistant. Skjermer som er koblet til med kode, må logge inn én gang.' }),
      h('p', { 'class': 'svak', text: 'PIN-koden til tavla beskytter ikke dører og porter her. Alt den innloggede brukeren har lov til i Home Assistant, kan alle som bruker skjermen gjøre.' })
    ]).concat(!c.own && !skjul ? [] : [
      bryter({ p: skjul }, 'p', 'Skjul menyen til Home Assistant på denne skjermen', function () { window.STYRING.meny(!skjul); T.tegn(); }),
      h('p', { 'class': 'svak', text: 'Gjelder hele Home Assistant i denne nettleseren, ikke bare tavla. Slår dere det av, kommer menyen tilbake slik den var.' })
    ]);
  }
  function romArk(id, lagre) {
    T.visArk(function lag() {
      var c = data.control, a = c.areas.filter(function (x) { return x.id === id; })[0], av = c.hidden.indexOf(id) >= 0;
      function gjor(n, v) { lagre(n, v).then(function () { T.visArk(lag); }); }
      function sammen(v) { var j = kopi(c.join, id, v); if (!v) { delete j[id]; } gjor('join', j); }
      return T.bakgrunn([h('h2', { 'class': 'stor' }, [h('span', { raa: a.name })]), bryter({ p: !av }, 'p', 'Vis rommet', function () { gjor('hidden', av ? c.hidden.filter(function (x) { return x !== id; }) : c.hidden.concat([id])); })].concat(av ? [] : [
        h('p', { 'class': 'ledetekst', text: 'Slå sammen med' }), chips(c.join[id] || '', [['', 'Eget rom']].concat(c.areas.filter(function (x) { return x.id !== id && c.hidden.indexOf(x.id) < 0 && !c.join[x.id]; }).map(function (x) { return [x.id, x.name]; })), sammen),
        a.all.length ? h('p', { 'class': 'ledetekst', text: 'Brytere som skal være med' }) : null]).concat(av ? [] : a.all.map(function (s) { var paa = c.switches.indexOf(s.id) >= 0; return bryter({ p: paa }, 'p', s.name, function () { gjor('switches', paa ? c.switches.filter(function (x) { return x !== s.id; }) : c.switches.concat([s.id])); }); })).concat([h('div', { 'class': 'rad' }, [knapp('Lukk', T.lukk, true)])]));
    });
  }

  // ---------- hjemmesentral ----------
  var funn = null, steg = 0, utkast = null, leter = false;
  var SLAG = { lys: 'Lys', varme: 'Varme', musikk: 'Musikk', dorer: 'Dører, låser og gardiner', maaling: 'Målinger', bevegelse: 'Bevegelse', varsler: 'Varslere', bryter: 'Brytere' };
  var SIDENE = [['sikkerhet', 'Sikkerhet'], ['vaer', 'Vær'], ['strom', 'Strøm'], ['musikk', 'Musikk'], ['kalender', 'Kalender']];
  function finnTing() { if (leter) { return; } leter = true; send('central/find').then(function (j) { leter = false; if (j) { funn = j.result; T.tegn(); } }); }
  function lagreSentral(ny, ok) { var c = data.central, b = {}; ['on', 'mode', 'pin', 'camera', 'chooser', 'corner', 'hidden', 'shown', 'rooms_off', 'order', 'pages_off', 'power', 'energy'].forEach(function (k) { b[k] = ny[k] === undefined ? c[k] : ny[k]; }); return send('central', b, ok); }
  function uten(l, id) { return l.filter(function (x) { return x !== id; }); }
  // Det som bare er uten kontakt akkurat nå, blir med når kontakten er tilbake
  function selv(x) { return x.take || (x.why === 'Uten kontakt nå' && x.kind !== 'maaling'); }
  function med(x) { var c = data.central; return utkast ? !!utkast[x.id] : c.shown.indexOf(x.id) >= 0 || (c.mode === 'auto' && selv(x) && c.hidden.indexOf(x.id) < 0); }
  function sett(liste, paa) {
    if (utkast) { liste.forEach(function (x) { utkast[x.id] = paa; }); return Promise.resolve(); }
    var c = data.central, s = c.shown.slice(), g = c.hidden.slice();
    liste.forEach(function (x) { s = uten(s, x.id); g = uten(g, x.id); if (paa && (c.mode === 'egen' || !selv(x))) { s.push(x.id); } if (!paa && c.mode === 'auto' && selv(x)) { g.push(x.id); } });
    return lagreSentral({ shown: s, hidden: g });
  }
  function velgting(x, etter) { var paa = med(x); return h('button', { 'class': 'bryter' + (paa ? ' paa' : ''), role: 'switch', 'aria-checked': String(paa), onclick: function () { sett([x], !paa).then(etter); } }, [h('span', null, [h('span', { raa: x.name }), x.why ? h('small', { 'class': 'hvorfor', text: x.why }) : null]), h('i')]); }
  function rekke() { var o = data.central.order, l = funn.areas.slice(); return l.map(function (a, i) { return [a, o.indexOf(a.id) < 0 ? 1000 + i : o.indexOf(a.id)]; }).sort(function (a, b) { return a[1] - b[1]; }).map(function (x) { return x[0]; }); }
  function sentralRom(id) {
    T.visArk(function lag() {
      var a = funn.areas.filter(function (x) { return x.id === id; })[0], c = data.central, av = c.rooms_off.indexOf(id) >= 0, igjen = function () { T.visArk(lag); }, ut = [], l = rekke().map(function (x) { return x.id; }), p = l.indexOf(id);
      function flytt(n) { l.splice(p, 1); l.splice(p + n, 0, id); lagreSentral({ order: l }).then(igjen); }
      Object.keys(SLAG).forEach(function (k) { var t = a.things.filter(function (x) { return x.kind === k; }); if (t.length) { ut.push(h('p', { 'class': 'ledetekst', text: SLAG[k] })); t.forEach(function (x) { ut.push(velgting(x, igjen)); }); } });
      return T.bakgrunn([h('h2', { 'class': 'stor', raa: a.name }), utkast ? null : bryter({ p: !av }, 'p', 'Vis rommet', function () { lagreSentral({ rooms_off: av ? uten(c.rooms_off, id) : c.rooms_off.concat([id]) }).then(igjen); }),
        utkast || av ? null : h('div', { 'class': 'rad' }, [knapp('Flytt opp', function () { flytt(-1); }, false, p === 0), knapp('Flytt ned', function () { flytt(1); }, false, p === l.length - 1)])].concat(av && !utkast ? [] : ut.length ? [h('div', { 'class': 'rad' }, [knapp('Velg alle', function () { sett(a.things, true).then(igjen); }), knapp('Velg ingen', function () { sett(a.things, false).then(igjen); })])].concat(ut) : [h('p', { 'class': 'svak', text: 'Her ligger det ingenting i Home Assistant ennå.' })]).concat([h('div', { 'class': 'rad' }, [knapp('Lukk', T.lukk, true)])]));
    });
  }
  function romliste() {
    var c = data.central;
    return rekke().filter(function (a) { return a.things.length; }).map(function (a) {
      var n = a.things.filter(med).length, av = !utkast && c.rooms_off.indexOf(a.id) >= 0;
      return h('button', { 'class': 'post1' + (av || !n ? ' av' : ''), onclick: function () { sentralRom(a.id); } }, [h('span', { 'class': 'hva1' }, [h('b', { raa: a.name }), h('span', { text: av ? 'Skjult' : n + ' med, ' + (a.things.length - n) + ' utelatt' })])]);
    });
  }
  function losgjengere(alltid) {
    var l = funn.loose;
    if (!l.length) { return alltid ? [h('p', { 'class': 'greit', text: 'Alt som kan være med, ligger i et område. Se over at det er riktig område.' })] : []; }
    return [h('p', { 'class': 'feiltekst', text: l.length === 1 ? '1 ting mangler område, og kan derfor ikke være med:' : l.length + ' ting mangler område, og kan derfor ikke være med:' }), h('ul', { 'class': 'losliste' }, l.slice(0, 12).map(function (x) { return h('li', null, [h('b', { raa: x.name }), h('span', { text: SLAG[x.kind] })]); })), l.length > 12 ? h('p', { 'class': 'svak', text: 'og ' + (l.length - 12) + ' til' }) : null];
  }
  function oppsett() {
    var c = data.central, alt = [];
    if (steg === 0) { return [boks('Hjemmesentral', [h('p', { text: 'Et dashbord for de voksne: klokke, vær, strøm, musikk, dører og alle rommene på én skjerm. Det står i Velgeren ved siden av Familien.' }), h('div', { 'class': 'rad' }, [knapp('Sett opp', function () { steg = 1; funn = null; T.tegn(); }, true)])])]; }
    if (!funn) { finnTing(); return [boks('Hjemmesentral', [h('p', { 'class': 'svak', text: 'Ser etter rom og ting …' })])]; }
    funn.areas.forEach(function (a) { alt = alt.concat(a.things); });
    if (steg === 1) {
      return [boks('1. Er alt i riktig rom?', [h('p', { text: 'Hjemmesentral bygger på områdene i Home Assistant. Ligger en lampe i feil område, havner den i feil rom her også. Gå derfor gjennom områdene først.' }), h('ol', { 'class': 'steg' }, ['Åpne Home Assistant, og gå til Innstillinger, Områder, etiketter og soner.', 'Åpne hvert rom, og se at enhetene som ligger der, hører hjemme der.', 'Skjul det dere ikke vil se noe sted. Det som er skjult i Home Assistant, blir aldri med.', 'Kom tilbake hit, og trykk «Se på nytt».'].map(function (x) { return h('li', { text: x }); }))]),
        boks('Dette fant tavla', funn.areas.map(function (a) { var n = a.things.length; return h('div', { 'class': 'post1' + (n ? '' : ' av') }, [h('span', { 'class': 'hva1' }, [h('b', { raa: a.name }), h('span', n ? { raa: a.things.slice(0, 5).map(function (x) { return x.name; }).join(', ') + (n > 5 ? ' …' : '') } : { text: 'Tomt' })])]); }).concat(funn.areas.length ? [] : [h('p', { 'class': 'svak', text: 'Fant ingen områder i Home Assistant.' })]).concat(losgjengere(true)).concat([h('div', { 'class': 'rad' }, [knapp('Rommene stemmer', function () { steg = 2; T.tegn(); }, true, !alt.length), knapp('Se på nytt', function () { funn = null; T.tegn(); }), knapp('Avbryt', function () { steg = 0; T.tegn(); })])]))];
    }
    function start(mate) { utkast = {}; alt.forEach(function (x) { utkast[x.id] = mate === 'auto' && x.take; }); steg = mate; T.tegn(); }
    if (steg === 2) {
      return [boks('2. Hvordan vil dere fylle den?', [h('button', { 'class': 'post1 storvalg', onclick: function () { start('auto'); } }, [h('span', { 'class': 'hva1' }, [h('b', { text: 'Fyll ut for oss' }), h('span', { text: 'Tavla tar med lys, varme, musikk, dører og målinger som hører til rommene. Brytere, signallys og det som finnes dobbelt, blir utelatt. Dere ser over lista før noe vises. Nye ting i Home Assistant kommer med av seg selv.' })])]),
        h('button', { 'class': 'post1 storvalg', onclick: function () { start('egen'); } }, [h('span', { 'class': 'hva1' }, [h('b', { text: 'Vi velger alt selv' }), h('span', { text: 'Dere starter med tomme rom, og slår på det dere vil ha. Ingenting kommer med uten at dere velger det.' })])]), h('div', { 'class': 'rad' }, [knapp('Tilbake', function () { steg = 1; T.tegn(); })])])];
    }
    var valgt = alt.filter(function (x) { return utkast[x.id]; });
    function ferdig() {
      var u = utkast, m = steg; utkast = null; steg = 0;
      lagreSentral({ on: true, mode: m, shown: alt.filter(function (x) { return u[x.id] && (m === 'egen' || !x.take); }).map(function (x) { return x.id; }), hidden: m === 'egen' ? [] : alt.filter(function (x) { return !u[x.id] && selv(x); }).map(function (x) { return x.id; }) }, 'Hjemmesentral er klar. Trykk «Bytt» for å åpne den.');
    }
    return [boks('3. Se over rommene', [h('p', { text: steg === 'auto' ? 'Dette er med. Trykk på et rom for å se hva som er utelatt og hvorfor, og for å endre det.' : 'Trykk på et rom, og slå på det dere vil ha med.' })].concat(romliste()).concat([h('p', { 'class': 'svak', text: valgt.length + ' ting blir med. Alt kan endres senere.' }), h('div', { 'class': 'rad' }, [knapp('Ta i bruk', ferdig, true, !valgt.length), knapp('Tilbake', function () { utkast = null; steg = 2; T.tegn(); })])]))];
  }
  function maalerArk(k, tittel) {
    T.visArk(function () { var c = data.central; function valg1(v, navn, raa) { return h('button', { 'class': 'post1' + (c[k] === v ? ' paa' : ''), onclick: function () { var n = {}; n[k] = v; T.lukk(); lagreSentral(n); } }, [h('span', { 'class': 'hva1' }, [h('b', raa ? { raa: navn } : { text: navn })])]); }
      return T.bakgrunn([h('h2', { 'class': 'stor', text: tittel }), valg1(null, 'Fra Energi i Home Assistant'), valg1('', 'Ikke vis')].concat(c.meters[k].map(function (m) { return valg1(m.id, m.name, true); })).concat([h('div', { 'class': 'rad' }, [knapp('Lukk', T.lukk, true)])])); });
  }
  function maaler(k, tittel) { var c = data.central, m = c.meters[k].filter(function (x) { return x.id === c[k]; })[0]; return h('button', { 'class': 'post1', onclick: function () { maalerArk(k, tittel); } }, [h('span', { 'class': 'hva1' }, [h('b', { text: tittel }), h('span', m ? { raa: m.name } : { text: c[k] === null ? 'Fra Energi i Home Assistant' : 'Ikke vis' })])]); }
  function sentralDel() {
    var c = data.central, skjerm = window.STYRING.skjerm();
    if (!c.mode || steg) { return oppsett(); }
    if (!funn) { finnTing(); }
    function ny(k, v) { var n = {}; n[k] = v; return lagreSentral(n); }
    return [boks('Hjemmesentral', [bryter({ p: c.on }, 'p', 'Vis Hjemmesentral', function () { ny('on', !c.on); }), c.on ? bryter({ p: skjerm }, 'p', 'Vis på denne skjermen', function () { window.STYRING.skjerm(!skjerm); T.tegn(); }) : null, h('p', { 'class': 'svak', text: 'Dashbordet for de voksne. «Bytt» nederst til høyre går til Velgeren.' })])].concat(!c.on ? [] : [
      boks('Tilgang', [bryter({ p: c.pin }, 'p', 'Krev PIN for å åpne', function () { ny('pin', !c.pin); }), h('p', { 'class': 'svak', text: 'Å låse opp en dør eller åpne en port krever alltid PIN, også når dette er av.' })]),
      boks('Velgeren', [chips(c.chooser, [['delt', 'Delt skjerm'], ['eget', 'Som utseendet']], function (v) { ny('chooser', v); }), h('p', { 'class': 'svak', text: 'Delt skjerm viser dashbordene side om side, med klokka i midten. Er både Familien, Styring og Hjemmesentral på, brukes alltid delt skjerm.' })]),
      boks('Rommene', !funn ? [h('p', { 'class': 'svak', text: 'Ser etter rom og ting …' })] : [h('p', { 'class': 'svak', text: c.mode === 'auto' ? 'Trykk på et rom for å velge hva som vises. Nye ting i Home Assistant kommer med av seg selv.' : 'Trykk på et rom for å velge hva som vises. Nye ting i Home Assistant må dere slå på selv.' })].concat(romliste()).concat(losgjengere()).concat([h('div', { 'class': 'rad' }, [knapp('Se på nytt', function () { funn = null; T.tegn(); }), knapp('Sett opp på nytt', function () { steg = 1; funn = null; T.tegn(); })])])),
      boks('Kameraer', [bryter({ p: c.camera }, 'p', 'Vis kameraer', function () { ny('camera', !c.camera); }), h('p', { 'class': 'svak', text: 'Bildene vises bare på skjermer som er logget inn i Home Assistant, aldri på en skjerm som bare er koblet til.' })].concat(!c.camera || !funn ? [] : funn.cameras.length ? funn.cameras.map(function (x) { var y = { id: x.id, name: x.name, take: true, kind: 'kamera', why: '' }; return velgting(y, function () { T.tegn(); }); }) : [h('p', { text: 'Fant ingen kameraer i Home Assistant.' })])),
      boks('Forsiden og menyen', [h('p', { 'class': 'ledetekst', text: 'Nederst til høyre på forsiden' }), chips(c.corner, [['avtaler', 'Avtaler'], ['kamera', 'Kamera']], function (v) { ny('corner', v); }), h('p', { 'class': 'ledetekst', text: 'Sider i menyen' })].concat(SIDENE.map(function (s) { var paa = c.pages_off.indexOf(s[0]) < 0; return bryter({ p: paa }, 'p', s[1], function () { ny('pages_off', paa ? c.pages_off.concat([s[0]]) : uten(c.pages_off, s[0])); }); })).concat([h('p', { 'class': 'svak', text: 'En side vises bare når den har noe å vise.' })])),
      boks('Strøm', [maaler('power', 'Forbruk nå'), maaler('energy', 'Forbruk i dag'), h('p', { 'class': 'svak', text: 'Har dere satt opp Energi i Home Assistant, finner tavla målerne selv.' })])]);
  }

  // ---------- kalendere ----------
  var LES = 'https://github.com/chrisdrag87/familie-oppdrag/blob/main/docs/', abo = null;
  function veiledning(nb, en) { return LES + (/^(nb|da)$/.test(window.FOSprak.lang) ? nb : 'en/' + en); }
  function lenke(tekst, url) { return h('a', { 'class': 'knapp', href: url, target: '_blank', rel: 'noopener noreferrer', text: tekst }); }
  function synk(c) {
    if (c.from === 'google') { return c.add && c.change ? 'Google. Synker begge veier med telefonene.' : 'Google, men bare til å lese. Gi Home Assistant tilgang til å lese og skrive, i innstillingene til Google Kalender.'; }
    if (c.from === 'caldav') { return c.add ? 'iCloud eller CalDAV. Nye avtaler går begge veier. Endringer gjøres på telefonen.' : 'iCloud eller CalDAV, bare til å lese.'; }
    if (c.from === 'local_calendar') { return 'Finnes på tavla og i Home Assistant, ikke i kalenderen på telefonen.'; }
    if (c.from === 'remote_calendar') { return 'Abonnement. Kan bare leses.'; }
    return c.add && c.change ? 'Kan endres fra tavla.' : c.add ? 'Kan legges til fra tavla, men ikke endres.' : 'Kan bare leses.';
  }
  function velgKal(endre) { var on = [], pr = []; data.all_calendars.forEach(function (c) { var x = endre(c) || c; if (x.on) { on.push(c.id); if (x.private) { pr.push(c.id); } } }); return send('calendars', { calendars: on, private: pr }); }
  var HJELP = {
    google: ['Google Kalender', 'Best hvis dere vil kunne legge til, endre og slette både på tavla og på telefonene. Virker på iPhone og Android.', ['Lag en kalender som heter «Familien» i Google Kalender på en PC, og del den med de andre i familien.', 'Åpne Home Assistant på en PC. Gå til Innstillinger, Enheter og tjenester, Legg til integrasjon, og velg Google Kalender.', 'Google krever en egen nøkkel første gang. Veiledningen viser hvert trykk, og det tar rundt et kvarter.', 'Kom tilbake hit, og slå på kalenderen i lista.'], 'KALENDERE.md#google-kalender', 'CALENDARS.md#google-calendar'],
    icloud: ['iCloud', 'Enklest hvis alle har iPhone. Det dere legger til, går begge veier. Endringer og sletting gjøres på telefonen.', ['Lag en kalender som heter «Familien» i Kalender på iPhone, og del den med de andre.', 'Logg inn på account.apple.com, og lag et appspesifikt passord.', 'Åpne Home Assistant. Gå til Innstillinger, Enheter og tjenester, Legg til integrasjon, og velg CalDAV.', 'Adressen er https://caldav.icloud.com/. Bruk Apple-kontoen og det nye passordet.', 'Kom tilbake hit, og slå på kalenderen i lista.'], 'KALENDERE.md#icloud', 'CALENDARS.md#icloud']
  };
  function hjelpArk(n) { var x = HJELP[n]; T.visArk(function () { return T.bakgrunn([h('h2', { 'class': 'stor', text: x[0] }), h('p', { style: 'margin-top:8px', text: x[1] }), h('ol', { 'class': 'steg' }, x[2].map(function (y) { return h('li', { text: y }); })), h('div', { 'class': 'rad' }, [lenke('Åpne veiledningen', veiledning(x[3], x[4])), knapp('Lukk', T.lukk)])]); }); }
  function nyKalArk() { var a = { name: T.stor(window.FOSprak.t('Familien')) }; T.visArk(function lag() { return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Ny kalender på tavla' }), h('p', { style: 'margin-top:8px', text: 'Klar med en gang, uten konto. Avtalene vises på tavla og i Home Assistant, men ikke i kalenderen på telefonen.' }), felt(a, 'name', 'Navn', 40), h('div', { 'class': 'rad' }, [knapp('Lag kalenderen', function () { T.lukk(); send('calendar/new', a, 'Kalenderen er klar.', lag); }, true), knapp('Avbryt', T.lukk)])]); }); }
  function kortvalg(tittel, tekst, f) { return h('button', { 'class': 'kortvalg', onclick: f }, [h('b', { text: tittel }), h('span', { text: tekst })]); }
  function nyeKalendere() { return h('div', { 'class': 'kortene' }, [kortvalg('Google Kalender', 'Synker alt, begge veier', function () { hjelpArk('google'); }), kortvalg('iCloud', 'Nye avtaler, begge veier', function () { hjelpArk('icloud'); }), kortvalg('Bare på tavla', 'Klar med ett trykk', nyKalArk)]); }
  function kalenderDel() {
    var alle = data.all_calendars, f = data.feed, url = f.away || f.home;
    function del_(id, tekst) { var paa = f.parts.indexOf(id) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), onclick: function () { send('feed', { on: f.on, parts: paa ? f.parts.filter(function (x) { return x !== id; }) : f.parts.concat([id]) }); }, text: tekst }); }
    function kopier() { var i = document.querySelector('.abolenke input'), ok = false; i.focus(); i.setSelectionRange(0, 9999); try { ok = document.execCommand('copy'); } catch (e) { ok = false; } T.si(ok ? 'Lenken er kopiert.' : 'Hold på lenken og velg Kopier.', !ok); }
    var felt1 = null; if (url) { felt1 = h('input', { type: 'text', readonly: true, 'aria-label': 'Lenke' }); felt1.value = url; }
    return [boks('Velg kalendere', (alle.length ? alle.map(function (c) {
      return h('div', { 'class': 'kalvalg' }, [bryter({ on: c.on }, 'on', c.name, function () { velgKal(function (x) { return x === c ? { on: !c.on, private: c.private } : null; }); }), h('p', { 'class': 'svak', text: synk(c) }),
        c.on ? h('div', { 'class': 'hvamye' }, [h('span', { text: 'På tavla vises' }), chips(!!c.private, [[false, 'Alt om avtalene'], [true, 'Bare «Opptatt»']], function (v) { if (v !== !!c.private) { velgKal(function (x) { return x === c ? { on: true, private: v } : null; }); } })]) : null,
        c.on && c.private ? h('p', { 'class': 'svak', text: 'Tavla viser når, men ikke hva eller hvor.' }) : null]);
    }) : [h('p', { 'class': 'svak', text: 'Dere har ingen kalender ennå. Velg en av måtene under.' })]).concat([
      h('p', { 'class': 'svak', style: 'margin-top:14px', text: 'Ligger skole, ferier eller røde dager alt i kalenderen? Det gjør ingenting. Tavla viser dem bare én gang.' }),
      data.hidden.length ? h('p', { 'class': 'svak', text: 'Skjult nå, fordi tavla viser det selv: ' + data.hidden.join(', ') + '.' }) : null])),
    boks('Legg til en kalender', [nyeKalendere(), h('p', { 'class': 'svak', style: 'margin-top:12px', text: 'Har fotballaget eller skolen en kalender dere kan abonnere på? Legg til «Ekstern kalender» i Home Assistant, og slå den på her.' })]),
    boks('Tavla i kalenderen på telefonen', [h('p', { text: 'Få skoletider, fridager, middager og tømmedager i kalenderen på telefonen. De kan bare leses der.' }), bryter({ on: f.on }, 'on', 'Slå på abonnement', function () { if (f.on) { abo = null; } send('feed', { on: !f.on, parts: f.parts }); }),
      h('p', { 'class': 'ledetekst', text: 'Hva skal være med?' }), h('div', { 'class': 'valg' }, [del_('skole', 'Skoletider'), del_('fri', 'Ferier og røde dager'), del_('middag', 'Middag'), del_('avfall', 'Tømmedager')])].concat(!url ? [] : [
      h('h3', { text: 'iPhone' }), h('p', { text: 'Åpne tavla på telefonen, og trykk på knappen.' + (f.away ? '' : ' Den oppdateres bare når telefonen er hjemme.') }), h('div', { 'class': 'rad' }, [h('a', { 'class': 'knapp sterk', href: url.replace(/^https?:/, 'webcal:'), text: 'Abonner på iPhone' })]),
      h('p', { 'class': 'svak', text: 'Skjer det ingenting? Kopier lenken. Åpne Kalender, trykk Kalendere, Legg til kalender og Legg til kalenderabonnement, og lim den inn.' }),
      h('h3', { text: 'Android og Google' })].concat(f.away ? [h('p', { text: 'Åpne calendar.google.com på en PC. Trykk + ved Andre kalendere, velg Fra nettadresse, og lim inn lenken. Google bruker ofte et døgn på å vise endringer.' })] : [h('p', { text: 'Google må kunne nå Home Assistant fra internett, med en adresse som begynner på https. Det har dere ikke satt opp.' }), h('div', { 'class': 'rad' }, [lenke('Åpne veiledningen', veiledning('KALENDERE.md#tavla-i-kalenderen-på-telefonen', 'CALENDARS.md#the-board-in-your-phones-calendar'))])]).concat([
      h('div', { 'class': 'felt abolenke' }, [felt1, knapp('Kopier', kopier)]),
      h('p', { 'class': 'svak', text: 'Alle som har lenken, kan se dette, også barnas navn og skoletider. Del den bare med familien. Har den kommet på avveie, lager dere en ny.' }),
      h('div', { 'class': 'rad' }, [knapp(abo === 'ny' ? 'Trykk igjen: den gamle slutter å virke' : 'Lag ny lenke', function () { if (abo === 'ny') { abo = null; send('feed', { on: true, parts: f.parts, 'new': true }, 'Den gamle lenken virker ikke lenger.'); } else { abo = 'ny'; T.tegn(); } })])])))];
  }

  // ---------- kom i gang: fire spørsmål, ett om gangen ----------
  // Resten er valgfritt, og står i oversikten med «Ikke satt opp» til noen vil ha det
  var trinn = null;
  function stegene() {
    var barn = st.people.filter(function (p) { return p.kid; }), smaa = barn.length ? barn : st.people;
    return [
      ['familien', 'Hvem bor her?', 'Legg inn de voksne, og gi alle et dyr og en farge.', st.people.length > barn.length, function () { return familieDel()[0]; }],
      ['skole', 'Barnehage eller skole?', 'Trykk på hvert barn, velg barnehage eller skole, og sett tidene.', st.people.some(function (p) { return p.school; }), function () {
        return boks(null, smaa.map(function (p) { return h('button', { 'class': 'post1', onclick: function () { personArk(p); } }, [T.hode(p), h('span', { 'class': 'hva1' }, [h('b', { raa: p.name }), h('span', { text: sted(p) ? stedNavn(sted(p)) : 'Ikke valgt' })]), h('span', { 'class': 'turpil', 'aria-hidden': 'true', raa: '›' })]); })); }],
      ['kalender', 'Hvilken kalender bruker dere?', 'Google synker alt med telefonene. iCloud passer hvis alle har iPhone. Eller lag en ny på tavla med ett trykk.', data.all_calendars.some(function (c) { return c.on; }), function () { var l = kalenderDel(); return data.all_calendars.length ? h('div', null, [l[0], l[1]]) : l[1]; }],
      ['utseende', 'Hvordan skal tavla se ut?', 'Dere kan bytte når som helst.', st.theme !== 'linja', function () { return utseendeDel()[0]; }]];
  }
  function gjenstaar() { return stegene().filter(function (x) { return !x[3] && data.guide.skipped.indexOf(x[0]) < 0; }); }
  function startDel() {
    var l = stegene(), n, x;
    if (trinn === null) { n = gjenstaar()[0]; trinn = n ? l.map(function (y) { return y[0]; }).indexOf(n[0]) : 0; }
    x = l[trinn];
    function ferdig(tekst) { trinn = null; del = 'oversikt'; send('guide', { hidden: true }, tekst); }
    function videre() { if (trinn === l.length - 1) { ferdig('Tavla er klar til bruk.'); return; } trinn += 1; if (!x[3]) { send('guide', { skip: x[0] }); } else { T.tegn(); } }
    helt = true; var midt = x[4](); helt = false;
    return [h('div', { 'class': 'veiviser' }, [h('div', { 'class': 'framdrift' }, l.map(function (y, i) { return h('i', { 'class': i <= trinn ? 'full' : '' }); })), h('p', { 'class': 'svak', text: 'Steg ' + (trinn + 1) + ' av ' + l.length }), h('h2', { 'class': 'stor', text: x[1] }), h('p', { 'class': 'ledetekst', text: x[2] })]), midt,
      h('div', { 'class': 'rad vvrad' }, [knapp(trinn === l.length - 1 ? 'Ferdig, vis tavla' : x[3] ? 'Neste' : 'Hopp over', videre, x[3] || trinn === l.length - 1), trinn ? knapp('Tilbake', function () { trinn -= 1; T.tegn(); }) : null, h('button', { 'class': 'lenke', onclick: function () { ferdig(''); }, text: 'Gå til oversikten' })])];
  }

  // ---------- oversikten ----------
  var FIK = {
    skjermer: '<path d="M3 5h18v11H3zM9 20h6M12 16v4"/>',
    godkjenn: '<path d="M4 12.500l5.500 5.500L20 6.500"/>', oppdrag: '<path d="M12 3l2.700 5.800 6.300.700-4.700 4.300 1.300 6.200L12 16.900 6.400 20l1.300-6.200L3 9.500l6.300-.700z"/>', planer: '<path d="M5.500 3h9l4.500 4.500V21h-13.500zM14 3v5h5M9 12.500h6.500M9 16.500h6.500"/>', husk: '<path d="M4 5h16v11H10l-5 4v-4H4z"/>',
    familien: '<circle cx="8.500" cy="8" r="3.500"/><path d="M2.500 20c0-4 2.700-6 6-6s6 2 6 6M15 5a3.500 3.500 0 0 1 0 6.500M17 14.300c2.700.600 4.500 2.500 4.500 5.700"/>', kalender: '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>', ferie: '<path d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.500 1.500M17.500 17.500L19 19M19 5l-1.500 1.500M6.500 17.500L5 19"/>',
    ute: '<path d="M5 4h14v13H5zM5 11h14M8 17v3M16 17v3M8 14h.010M16 14h.010"/>', turer: '<path d="M6 21V4h12v17M3 21h18M14.500 12v1"/>', utseende: '<path d="M4 20l1-4L16 5l3 3L8 19zM13.500 7.500l3 3"/>', bilder: '<path d="M3 5h18v14H3zM3 16l5-5 4 4 3-3 6 5M15.500 9h.010"/>', styring: '<path d="M9 17c0-3-3-4-3-8a6 6 0 0 1 12 0c0 4-3 5-3 8zM9.500 20.500h5"/>', sentral: '<path d="M3 11l9-7 9 7v9H3zM9 20v-6h6v6"/>'
  };
  var GRUPPER = [['Hver dag', ['godkjenn', 'oppdrag', 'husk', 'planer']], ['Familien og dagene', ['familien', 'kalender', 'ferie', 'ute', 'turer']], ['Skjermen og huset', ['utseende', 'bilder', 'styring', 'sentral', 'skjermer']]];
  function delnavn(id) { return DELER.filter(function (d) { return d[0] === id; })[0][1]; }
  function status(id) {
    var IKKE = 'Ikke satt opp', n, l;
    if (id === 'godkjenn') { n = data.waiting.length; return n ? n + ' venter på dere' : 'Ingenting venter'; }
    if (id === 'oppdrag') { return data.kids.length ? { raa: navnene(data.kids.map(function (k) { return k.name; })) } : IKKE; }
    if (id === 'husk') { n = st.messages.length; return n ? n + (n === 1 ? ' beskjed' : ' beskjeder') : 'Ingen beskjeder'; }
    if (id === 'planer') { n = (st.plans || []).length; return n ? n + (n === 1 ? ' plan' : ' planer') : 'Ingen plan ennå'; }
    if (id === 'familien') { return { raa: navnene(st.people.map(function (p) { return p.name; })) }; }
    if (id === 'kalender') { l = data.all_calendars.filter(function (c) { return c.on; }); return l.length ? { raa: navnene(l.map(function (c) { return c.name; })) } : IKKE; }
    if (id === 'ferie') { return st.free.length ? { raa: T.t(st.free[0].name) } : IKKE; }
    if (id === 'ute') { l = [data.stops.length ? 'Buss' : '', data.mail.code || data.mail.plan ? 'post' : '', data.waste.next.length ? 'avfall' : ''].filter(Boolean).map(function (x) { return T.t(x); }); return l.length ? { raa: T.stor(l.join(', ')) } : IKKE; }
    if (id === 'turer') { n = window.TURER.alle().filter(function (x) { return x.satt; }).length; return n ? n + (n === 1 ? ' tur' : ' turer') : 'Ingen turer'; }
    if (id === 'utseende') { return DRAKTER.filter(function (d) { return d[0] === st.theme; })[0][1]; }
    if (id === 'bilder') { return st.show.on ? 'Etter ' + st.show.after + ' min' : 'Av'; }
    if (id === 'skjermer') { n = data.tablets.length; return n ? n + (n === 1 ? ' skjerm er koblet til' : ' skjermer er koblet til') : 'Ingen er koblet til'; }
    if (id === 'styring') { return avpaa(data.control.on); }
    return data.central.mode ? avpaa(data.central.on) : IKKE;
  }
  function apneDel(id) { return function () { del = id; bekreft = null; apne = {}; sist = Date.now(); T.tegn(); }; }
  function oversiktDel() {
    return [data.waiting.length ? h('div', { 'class': 'forst' }, [h('b', { text: data.waiting.length === 1 ? '1 oppdrag venter på dere' : data.waiting.length + ' oppdrag venter på dere' }), knapp('Se og godkjenn', apneDel('godkjenn'), true)]) : null, dashbordBorte() ? h('div', { 'class': 'forst' }, [h('b', { text: 'Dashbordet ' + data.control.dashboard_name + ' finnes ikke lenger' }), knapp('Velg et annet', function () { apneDel('styring')(); apne = { 'Hva skal Styring vise?': true }; T.tegn(); }, true)]) : null, h('nav', null, GRUPPER.map(function (g) {
      return h('section', null, [h('h2', { text: g[0] }), h('div', { 'class': 'kortene1' + (g[1].length > 4 ? ' fem' : '') }, g[1].map(function (id) {
        var x = status(id), i = h('i', { 'aria-hidden': 'true' }), varsel = id === 'godkjenn' ? data.waiting.length : id === 'ferie' ? data.schools.filter(function (y) { return y.offer.length; }).length : 0;
        i.innerHTML = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">' + FIK[id] + '</svg>';
        return h('button', { 'class': 'fkort' + (x === 'Ikke satt opp' ? ' tomt1' : ''), onclick: apneDel(id) }, [i, h('span', null, [h('b', { text: delnavn(id) }), h('small', typeof x === 'string' ? { text: x } : x)]), varsel ? h('span', { 'class': 'antall', text: String(varsel) }) : null]);
      }))]);
    })), h('div', { 'class': 'rad overbunn' }, [lenke('Les veiledningen', veiledning('TAVLA.md', 'BOARD.md')), h('button', { 'class': 'lenke', onclick: function () { trinn = 0; del = 'start'; T.tegn(); }, text: 'Kom i gang på nytt' })])];
  }

  // ---------- hvem kjører, og ut døra ----------
  // Først turene, som alle kan endres rett fra lista. Så hvordan tavla sier fra, med ett valg på hver linje
  var velgTur = false;
  function turerDel() {
    var d = data.drive, l = window.TURER.alle(), satt = l.filter(function (x) { return x.satt; }), andre = l.filter(function (x) { return !x.satt; }).map(function (x, i) { x.nr = i + (x.e.school ? 0 : x.e.people.some(function (p) { p = T.person(p); return p && (p.kid || p.school); }) ? 100 : 200); return x; }).sort(function (a, b) { return a.nr - b.nr; }), tider = ['18:00', '19:00', '20:00', '21:00'], leder = [5, 10, 15, 20, 30, 45, 60];
    function lagre(n, v) { send('drive', kopi(d, n, v)); }
    if (tider.indexOf(d.time) < 0) { tider.push(d.time); tider.sort(); } if (leder.indexOf(d.lead) < 0) { leder.push(d.lead); leder.sort(function (a, b) { return a - b; }); }
    function linje(tekst, under, verdi, valg, f) {
      var s = h('select', { 'class': 'velg', 'aria-label': tekst }, valg.map(function (x) { var o = {}; o.value = String(x[0]); o[x[2] ? 'raa' : 'text'] = x[1]; return h('option', o); })); s.value = String(verdi);
      s.addEventListener('change', function () { f(s.value); });
      return h('div', { 'class': 'valglinje' }, [h('span', { 'class': 'hva1' }, [h('b', { text: tekst }), under ? h('span', { text: under }) : null]), s]);
    }
    function ting(liste) { return liste.map(function (x) { return [x.id, x.name, true]; }); }
    function tur(x) {
      var e = x.e, t = e.trip || { bring: [] }, deler = [];
      if (x.satt) {
        if (t.leave) { deler.push(h('span', { 'class': 'tbrikke gaa', text: x.flere && x.nar === 'Hverdager' ? 'Gå ' + t.walk + ' min før' : 'Gå kl. ' + T.kl(t.leave) })); }
        if (t.who === 'self') { deler.push(h('span', { 'class': 'tbrikke', text: 'Går selv' })); } else if (t.who && t.who !== 'none') { deler.push(h('span', { 'class': 'tbrikke', text: t.name + ' kjører' })); } else if (t.need) { deler.push(h('span', { 'class': 'tbrikke mangler', text: 'Ingen kjører ennå' })); }
        if (t.bring.length) { deler.push(h('span', { 'class': 'tbrikke', text: 'Med: ' + t.bring.map(function (b) { return b.text; }).join(', ') })); }
      }
      return h('button', { 'class': 'post1 turrad', onclick: function () { velgTur = false; window.TURER.settOpp(e, x.nar); } }, [h('span', { 'class': 'turhoder' + (e.people.length > 1 ? ' flere' : '') }, e.people.slice(0, 3).map(function (i) { var p = T.person(i); return p ? T.hode(p) : null; })),
        h('span', { 'class': 'hva1' }, [h('b', { text: e.title }), h('span', { text: x.nar }), deler.length ? h('span', { 'class': 'tbrikker' }, deler) : null]), h('span', { 'class': 'turpil', 'aria-hidden': 'true', raa: x.satt ? '›' : '+' })]);
    }
    // Reisetiden fra der den enkelte er, og et eget varsel med veibeskrivelse
    function fraTelefonen() {
      var kan = d.can_locate || [], uten = st.people.filter(function (p) { return d.locate_who.indexOf(p.id) >= 0 && kan.indexOf(p.id) < 0; });
      return boks('Regn ut fra der telefonen er', [h('p', { text: 'Før en avtale med adresse ser Home Assistant hvor telefonen er, og sier når det er på tide å dra. Varselet har en knapp som åpner veibeskrivelsen.' }),
        linje('Når skal det sjekkes?', null, d.locate || '', [['', 'Av'], [30, '30 min før'], [60, '1 time før'], [90, '1 time og 30 min før'], [120, '2 timer før']], function (v) {
          var n = kopi(d, 'locate', +v || null); if (v && !n.locate_who.length) { n.locate_who = st.people.filter(function (p) { return !p.kid && !p.school && kan.indexOf(p.id) >= 0; }).map(function (p) { return p.id; }); } send('drive', n); })].concat(!d.locate ? [] : [
        h('p', { 'class': 'ledetekst', text: 'Hvem gjelder det?' }), h('div', { 'class': 'valg' }, st.people.map(function (p) { var paa = d.locate_who.indexOf(p.id) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), disabled: !paa && kan.indexOf(p.id) < 0, onclick: function () { lagre('locate_who', paa ? d.locate_who.filter(function (i) { return i !== p.id; }) : d.locate_who.concat([p.id])); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), h('span', { raa: p.name })]); })),
        uten.length || kan.length < st.people.length ? h('p', { 'class': 'svak', text: 'De som er grå, mangler telefon under Familien, eller appen deler ikke posisjonen.' }) : null,
        linje('Kart i varselet', null, d.maps, [['egen', 'Telefonens eget'], ['google', 'Google Maps'], ['waze', 'Waze']], function (v) { lagre('maps', v); }),
        h('p', { 'class': 'svak', text: 'Si fra til dem det gjelder. Posisjonen vises ikke på tavla og lagres ikke.' }),
        d.locate_who.length ? h('div', { 'class': 'rad' }, [knapp('Prøv med neste avtale', function () { send('drive/locate', {}, 'Varselet er sendt.'); })]) : null]));
    }
    var apen = velgTur || !satt.length;
    return [boks('Turene deres', [satt.length ? null : h('p', { text: andre.length ? 'Hva skal tavla hjelpe dere med å rekke? Velg skolen eller en avtale.' : 'Legg inn skoletiden under Familien, eller en avtale i kalenderen. Så kan dere sette opp turen her.' })].concat(satt.map(tur)),
      satt.length && andre.length ? knapp(velgTur ? 'Lukk' : 'Ny tur', function () { velgTur = !velgTur; T.tegn(); }) : null),
      apen && andre.length ? boks(satt.length ? 'Velg skolen eller en avtale' : '', andre.slice(0, 12).map(tur)) : null,
      boks('Slik sier tavla fra', [linje('Nedtelling på tavla', null, d.lead, leder.map(function (x) { return [x, x + ' min før']; }), function (v) { lagre('lead', +v); }),
        linje('Et lys blinker', d.light ? 'Fem minutter før, og når dere må gå' : null, d.light || '', [['', 'Av']].concat(ting(d.lights)), function (v) { lagre('light', v || null); }),
        linje('En høyttaler sier fra', d.speaker ? 'Fem minutter før, og når dere må gå' : null, d.speaker || '', [['', 'Av']].concat(ting(d.speakers)), function (v) { lagre('speaker', v || null); }),
        d.speaker && !d.voice ? h('p', { 'class': 'feiltekst', text: 'Home Assistant har ingen stemme ennå. Legg til en med tekst til tale, for eksempel Google Translate eller Piper.' }) : null,
        linje('Varsel på telefonen', d.phone ? 'Til dem turen gjelder, og den som kjører' : null, d.phone || '', [['', 'Av'], ['snart', 'Når nedtellingen begynner'], ['naa', 'Når dere må gå'], ['begge', 'Begge deler']], function (v) { lagre('phone', v || null); }),
        linje('Varsel når ingen kjører', d.remind && !d.phones ? null : 'På telefonen kvelden før', d.remind ? d.time : '', [['', 'Av']].concat(tider.map(function (x) { return [x, 'Kl. ' + x]; })), function (v) { var n = kopi(d, 'remind', !!v); if (v) { n.time = v; } send('drive', n); }),
        d.remind && !d.phones ? h('p', { 'class': 'feiltekst', text: 'Ingen telefoner er valgt. Velg dem i Home Assistant: Innstillinger → Enheter og tjenester → Familie-oppdrag → tannhjulet → Voksne, tilgang og varsler.' }) : null,
        linje('Adresseforslag og reisetid', d.places ? 'Fra Entur, Transitous og OpenStreetMap' : null, d.places ? '1' : '', [['', 'Av'], ['1', 'På']], function (v) { lagre('places', !!v); }),
        d.places ? linje('Hvordan kommer dere dere fram?', null, d.mode, [['bil', 'Bil'], ['buss', 'Buss, bane og tog'], ['sykkel', 'Sykkel'], ['gange', 'Til fots']], function (v) { lagre('mode', v); }) : null,
        linje('Spør hvem som kjører barna', d.auto ? 'Når avtalen har en adresse og bare er for barna' : null, d.auto ? '1' : '', [['', 'Av'], ['1', 'På']], function (v) { lagre('auto', !!v); }),
        d.light || d.speaker ? h('div', { 'class': 'rad' }, [knapp('Prøv det nå', function () { send('drive/test', {}, 'Nå skal dere se eller høre det.'); })]) : null]),
      d.places ? fraTelefonen() : null].filter(Boolean);
  }

  // ---------- utseende ----------
  var DRAKTER = [['huset', 'Huset', 'Familien i det røde huset'], ['kjoleskapet', 'Kjøleskapet', 'Lapper, bilder og bokstavmagneter'], ['fargene', 'Fargene', 'En farge til hver, lett å lese på avstand'], ['dognet', 'Døgnet', 'Mørkt og rolig, dagen som en klokke'], ['linja', 'Tidslinja', 'Alle på samme tidslinje']];
  function utseendeDel() {
    return [boks('Velg utseende', [T.laast ? h('p', { 'class': 'svak', text: 'Denne skjermen er låst til ett utseende i adressen. Valget gjelder de andre skjermene.' }) : null, h('div', { 'class': 'drakter' }, DRAKTER.map(function (d) {
      return h('button', { 'class': st.theme === d[0] ? 'paa' : '', 'aria-pressed': String(st.theme === d[0]), onclick: function () { send('theme', { theme: d[0] }); } }, [h('img', { src: 'tavle/vis-' + d[0] + '.jpg', alt: '', width: 320, height: 240 }), h('b', { text: d[1] }), h('span', { text: d[2] })]);
    }))]), data.address ? boks('Tavla på en annen skjerm', [h('p', { text: 'Skriv denne adressen i nettleseren på nettbrettet:' }), h('p', { 'class': 'adressen', text: data.address }), h('p', { 'class': 'svak', text: 'Første gang viser skjermen en kode. Skriv den inn under Foreldre, Skjermer.' })]) : null, null];
  }

  function side(t) {
    T = t; h = T.h; st = T.st();
    if (!nokkel || !data) { return pinSide(); }
    if (onsket) { del = onsket; onsket = null; apne = { Rommene: true }; }
    if (del === null) { del = data.guide.hidden || !gjenstaar().length ? 'oversikt' : 'start'; }
    var inn = { oversikt: oversiktDel, start: startDel, kalender: kalenderDel, godkjenn: godkjennDel, oppdrag: oppdragDel, ferie: ferieDel, husk: huskDel, planer: function () { return window.PLAN.del(send, boks); }, ute: uteDel, turer: turerDel, familien: familieDel, bilder: bilderDel, styring: styringDel, sentral: sentralDel, skjermer: skjermDel, utseende: utseendeDel }[del](), over = del === 'oversikt' || del === 'start';
    return h('div', { 'class': 'side flate2 foreldre' }, [h('div', { 'class': 'ftopp' }, [over ? null : h('button', { 'class': 'ftilb', onclick: apneDel('oversikt') }, [h('i', { 'aria-hidden': 'true', raa: '‹' }), h('span', { text: 'Foreldre' })]), h('h1', { text: over ? 'Foreldre' : delnavn(del) }), h('button', { 'class': 'laas', onclick: function () { las(); T.tegn(); }, text: 'Lås' })]), h('div', { 'class': 'innhold d-' + del, 'data-del': del }, inn)]);
  }
  return { side: side, las: las, vis: function (n) { onsket = n; } };
})();
