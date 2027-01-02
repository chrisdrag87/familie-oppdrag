/* Oppskrifter: hent fra en lenke eller lim inn, vis med riktig antall porsjoner, og lag maten ett steg om gangen. Safari 12. */
window.OPPSKRIFT = (function () {
  'use strict';
  var T, h, endrer = 0, minne = {}, haket = {}, kok = null, klokke = null, lyd = null, vaken = null, sist = 0;
  var TID = /(\d+)(?:\s*(?:-|–|til|to)\s*\d+)?\s*(?:minutter|minutes|minutt|min\b|mins\b)/i, TIMER = /(\d+)(?:\s*(?:-|–|til|to)\s*\d+)?\s*(?:timers?|time\b|hours?)/i;

  function rett(id) { return T.st().dishes.filter(function (r) { return r.id === id; })[0]; }
  function fersk(id) { var r = rett(id), m = minne[id]; return !!(m && r && r.recipe && m.want === r.recipe.want && m.photo === r.recipe.photo); }
  function hentet(id, ferdig) {  // hele oppskriften hentes først når noen åpner den
    if (!fersk(id) && !endrer) { T.call('oppskrift/' + id).then(function (o) { minne[id] = o; if (!endrer) { ferdig(); } }, function (e) { T.si(e.message, true); }); }
    return minne[id] || null;
  }
  function tall(t) { return window.FOSprak.lang === 'en' ? t.replace(/(\d),(\d)/g, '$1.$2') : t; }
  function tid(m) { return m < 60 ? m + ' min' : Math.floor(m / 60) + (Math.floor(m / 60) === 1 ? ' time' : ' timer') + (m % 60 ? ' ' + m % 60 + ' min' : ''); }

  // ---------- hente ----------
  function hent(dag, id, tekst) {
    var a = { tekst: tekst || '', feil: '', venter: false };
    T.visArk(function () {
      var inp = h('textarea', { rows: 4, maxlength: 20000, placeholder: 'Lim inn lenken eller oppskriften her', 'aria-label': 'Lenke eller oppskrift' });
      inp.value = a.tekst; inp.disabled = a.venter; inp.addEventListener('input', function () { a.tekst = inp.value; });
      function send() {
        if (a.venter) { return; }
        if (!a.tekst.trim()) { a.feil = 'Lim inn en lenke eller en oppskrift først.'; T.tegn(); return; }
        a.venter = true; a.feil = ''; T.tegn();
        T.call('recipe/fetch', { text: a.tekst, id: id || null }).then(function (j) { T.ta(j); delete minne[j.added]; vis(j.added, null, dag || true); }, function (e) {
          a.venter = false; a.feil = e.message === 'Failed to fetch' || e.name === 'TypeError' ? 'Får ikke kontakt. Prøv igjen.' : e.message; T.tegn();
        });
      }
      inp.addEventListener('keydown', function (e) { if (e.key === 'Enter' && /^\s*https?:\S+\s*$/.test(inp.value)) { e.preventDefault(); send(); } });
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Hent oppskrift' }), h('p', { 'class': 'svak', text: 'Lim inn lenken fra siden der dere fant den. Får siden ikke gitt den fra seg, kan dere lime inn selve teksten.' }),
        h('div', { 'class': 'felt' }, [inp]), h('p', { 'class': 'feiltekst', role: 'alert', text: a.feil }),
        h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', disabled: a.venter, onclick: send, text: a.venter ? 'Henter …' : 'Hent' }), h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Avbryt' })])]);
    });
    if (tekst) { setTimeout(function () { var k = document.querySelector('.ark .knapp.sterk'); if (k) { k.click(); } }, 0); }
    if (!tekst) { setTimeout(function () { var i = document.querySelector('.ark textarea'); if (i) { i.focus(); } }, 0); }
  }

  // ---------- vise ----------
  var bilde = {};
  function foto(id, nr) {
    var b = h('span', { 'class': 'opfoto' }), n = id + '?v=' + nr;
    function sett(u) { if (u) { b.style.backgroundImage = 'url("' + u + '")'; } }
    if (bilde[n]) { sett(bilde[n]); } else { T.hentFil('rettbilde/' + n, function (u) { bilde[n] = u; sett(u); }); }
    return b;
  }
  function grupper(l, lag) {  // «Til sausen» står over det som hører til
    var ut = [], g = '';
    l.forEach(function (x, i) { if (x.group !== g) { g = x.group; if (g) { ut.push(h('h3', { raa: g })); } } ut.push(lag(x, i)); });
    return ut;
  }
  function antall(r, id) {
    // Trykker noen flere ganger etter hverandre, sendes bare det siste
    function sett(n) { return function () { r.recipe.want = n; clearTimeout(endrer); endrer = setTimeout(function () { T.call('recipe/portions', { id: id, want: n }).then(function (j) { endrer = 0; T.ta(j); T.tegn(); }, function (e) { endrer = 0; T.si(e.message, true); }); }, 350); T.tegn(); }; }
    var w = r.recipe.want;
    return h('div', { 'class': 'opantall' }, [h('button', { 'class': 'rund', disabled: w <= 1, 'aria-label': 'Færre', onclick: sett(w - 1), text: '−' }),
      h('b', { text: r.recipe.portions ? w + (w === 1 ? ' porsjon' : ' porsjoner') : w === 1 ? 'Hele oppskriften' : w + ' ganger oppskriften' }), h('button', { 'class': 'rund', disabled: w >= 40, 'aria-label': 'Flere', onclick: sett(w + 1), text: '+' })]);
  }
  function vis(id, dag, ny) {  // ny: nettopp hentet, gjerne for en bestemt dag
    var valg = { dager: {}, ny: !!ny, lagret: false }; if (typeof ny === 'string') { valg.dager[ny] = true; }
    haket = {};
    T.visArk(function () {
      var r = rett(id);
      if (!r || !r.recipe) { return T.bakgrunn([h('p', { text: 'Fant ikke oppskriften.' }), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Lukk' })])]); }
      var o = hentet(id, T.tegn), info = [r.recipe.minutes ? tid(r.recipe.minutes) : null].filter(Boolean), m = dag && T.st().dinners[dag], fra = !!r.mealie, laast = fra || !!(m && m.mealie), b;
      var ark = T.bakgrunn([
        h('div', { 'class': 'optopp' }, [r.recipe.photo ? foto(id, r.recipe.photo) : null, h('div', { 'class': 'ophode' }, [
          dag ? h('p', { 'class': 'svak' }, [h('span', { text: 'Middag ' + T.DAGER[T.fraIso(dag).getDay()] + ' kl. ' + T.middagTid(dag) }), m && m.cook ? h('span', { text: ', ' + m.cook + ' lager' }) : null, ' ', h('button', { 'class': 'lenke', onclick: function () { T.tidArk(dag); }, text: 'Endre tiden' }), fra && m && !m.cook ? h('button', { 'class': 'lenke', onclick: function () { T.tidArk(dag); }, text: 'Hvem lager?' }) : null]) : null, h('h2', { 'class': 'stor', raa: r.name }),
          h('p', { 'class': 'svak' }, info.concat(o && o.url ? [info.length ? ', fra ' : 'Fra ', h('a', { href: o.url, target: '_blank', rel: 'noopener noreferrer', raa: o.site })] : []).concat(fra ? [info.length ? ', ' : '', T.fikon('middag'), h('span', { text: 'Fra Mealie' })] : [])), antall(r, id)])]),
        fra ? flere(m, id, dag) : null,
        dag ? null : naar(r, valg), !o ? h('p', { 'class': 'svak', text: 'Laster …' }) : h('div', { 'class': 'opdel' }, [
          h('div', { 'class': 'oping' }, [h('h2', { text: 'Ingredienser' })].concat(grupper(o.lines, function (x, i) {
            return h('button', { 'class': 'opvare' + (haket[i] ? ' gjort' : ''), role: 'checkbox', 'aria-checked': String(!!haket[i]), onclick: function () { haket[i] = !haket[i]; T.tegn(); } }, [h('i', { 'class': 'hake', 'aria-hidden': 'true' }), h('span', { raa: tall(x.text) })]);
          }))),
          h('div', { 'class': 'opsteg' }, [h('h2', { text: 'Slik gjør dere' })].concat(o.steps.length ? [o.portions && o.want !== o.portions && o.steps.some(function (s) { return /\d\s*(g|kg|dl|l|ml|ss|ts|spsk|tsk|tbsp|tsp|cups?)\b/i.test(s.text); }) ? h('p', { 'class': 'svak', text: 'Mengdene i teksten under gjelder ' + o.portions + ' porsjoner.' }) : null].concat(nummer(o.steps)) :
            [h('p', { 'class': 'svak', text: fra ? 'Oppskriften har ingen framgangsmåte i Mealie.' : 'Siden ga ikke fra seg framgangsmåten. Trykk på lenken for å lese den der.' })]))]),
        h('div', { 'class': 'rad fast' }, [o && o.steps.length ? h('button', { 'class': 'knapp' + (dag ? ' sterk' : ''), disabled: !fersk(id), onclick: function () { start(id); }, text: 'Lag maten' }) : null,
          r.items.length ? h('button', { 'class': 'knapp', disabled: !!endrer, onclick: function () { T.gjor('shop/add', { items: r.items, 'for': r.name, fill: true }, function (j) { return j.added ? j.added + (j.added === 1 ? ' vare' : ' varer') + ' lagt på handlelista.' : 'Alt står på handlelista fra før.'; }); }, text: 'Legg varene på lista' }) : null,
          laast ? null : dag ? h('button', { 'class': 'knapp', onclick: function () { T.byttMiddag(dag); }, text: 'Bytt middag' }) : h('button', { 'class': 'knapp', onclick: function () { T.endreRett(r); }, text: 'Endre' }),
          dag && m && !laast ? h('button', { 'class': 'knapp', onclick: function () { T.fjernMiddag(dag); }, text: 'Ta bort fra ' + dagen(dag) }) : null,
          h('button', { 'class': 'knapp', onclick: function () { T.lukk(); if (valg && valg.ny && !valg.lagret) { T.si('Ikke lagt på noen dag. Retten ligger under Rettene våre.'); } }, text: 'Lukk' }), laast ? T.byttesDer(m) : null])]);
      b = ark.querySelector('.ark'); b.className += ' oppskrift';
      return ark;
    });
  }
  // Flere middager samme dag i Mealie: bytt mellom oppskriftene. De som bare er tekst, står etter
  function flere(m, id, dag) {
    var l = (m && m.parts) || [], med = l.filter(function (x) { var r = rett(x.dish); return r && r.recipe; }), uten = l.filter(function (x) { return med.indexOf(x) < 0; });
    return !l.length ? null : h('div', { 'class': 'valg opflere' }, (med.length > 1 ? med : []).map(function (x) { return h('button', { 'class': x.dish === id ? 'paa' : '', 'aria-pressed': String(x.dish === id), onclick: function () { vis(x.dish, dag); } }, [h('span', { raa: x.name })]); })
      .concat(uten.length ? [h('span', { 'class': 'svak' }, [h('span', { text: 'I tillegg:' }), ' ', h('span', { raa: uten.map(function (x) { return x.name + (x.note ? ' (' + x.note + ')' : ''); }).join(', ') })])] : []));
  }
  function dagen(dag) { var d = Math.round((T.fraIso(dag) - T.fraIso(T.iso(T.naa()))) / 864e5); return d === 0 ? 'i dag' : d === 1 ? 'i morgen' : T.DAGER[T.fraIso(dag).getDay()]; }
  // Uten dag: velg én eller flere dager, og trykk på knappen. Ingenting legges inn før det. Retten huskes uansett
  function naar(r, valg) {
    var i, d = [], st = T.st(), nye, bort, bytter, tekst;
    for (i = 0; i < 8; i += 1) { d.push(T.iso(T.pluss(T.naa(), i))); }
    function ligger(dag) { var m = st.dinners[dag]; return !!m && m.dish === r.id; }
    function laast(dag) { return !!(st.dinners[dag] && st.dinners[dag].mealie); }
    function vil(dag) { return laast(dag) || valg.dager[dag] === undefined ? ligger(dag) : valg.dager[dag]; }
    nye = d.filter(function (x) { return vil(x) && !ligger(x); }); bort = d.filter(function (x) { return !vil(x) && ligger(x); }); bytter = nye.filter(function (x) { return st.dinners[x]; });
    tekst = nye.length && bort.length ? 'Lagre dagene' : nye.length === 1 ? 'Legg den til ' + dagen(nye[0]) : nye.length ? 'Legg den til på ' + nye.length + ' dager' : bort.length === 1 ? 'Ta bort fra ' + dagen(bort[0]) : 'Ta bort fra ' + bort.length + ' dager';
    function lagre() {
      var ute = bort.concat(bytter).map(function (x) { return st.dinners[x].name; }), ny = nye.length ? r.name : '';
      var jobber = bort.map(function (x) { return { date: x, name: '' }; }).concat(nye.map(function (x) { return { date: x, name: r.name, cook: (st.dinners[x] || {}).cook || null }; })), ferdig = nye.length ? 'Lagt inn som middag.' : 'Middagen er tatt bort.';
      jobber.forEach(function (x) { if (x.name) { st.dinners[x.date] = { dish: r.id, name: r.name, cook: x.cook }; } else { delete st.dinners[x.date]; } });
      valg.dager = {}; valg.lagret = true; T.tegn();
      jobber.reduce(function (p, x) { return p.then(function () { return T.call('dinner', x); }); }, Promise.resolve()).then(function (j) { T.ta(j); T.tegn(); T.si(ferdig); T.ryddVarer(ute, ny); }, function (e) { T.si(e.message, true); });
    }
    return h('div', { 'class': 'opnaar' }, [h('h2', { text: 'Når skal dere ha den?' }), h('div', { 'class': 'valg' }, d.map(function (dag, nr) {
      var m = st.dinners[dag], paa = vil(dag);
      return h('button', { 'class': paa ? 'paa' : '', disabled: laast(dag), 'aria-pressed': String(paa), onclick: function () { valg.dager[dag] = !paa; T.tegn(); synlig(); } },
        [h('span', { text: nr === 0 ? 'I dag' : nr === 1 ? 'I morgen' : T.stor(T.DAGER[T.fraIso(dag).getDay()]) }), ligger(dag) ? h('small', { text: 'Lagt inn' }) : m ? h('small', { raa: m.name }) : null]);
    })), d.some(laast) ? h('p', { 'class': 'svak', text: 'De grå dagene har middag fra Mealie.' }) : null, nye.length || bort.length ? h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: tekst }), bytter.length ? h('span', { 'class': 'svak', text: 'Det dere hadde fra før, byttes ut.' }) : null])
      : h('p', { 'class': 'svak', text: d.some(ligger) ? 'Trykk på en dag for å legge den til eller ta den bort.' : 'Trykk på en eller flere dager. Retten ligger også under Rettene våre.' })]);
  }
  // På en telefon kan knappen som lagrer, havne bak knappene nederst. Da blas det akkurat så langt at den vises
  function synlig() {
    var ark = document.querySelector('.ark.oppskrift'), k = ark && ark.querySelector('.opnaar .sterk'), bunn = ark && ark.querySelector('.rad.fast'), over;
    if (!k || !bunn) { return; }
    over = k.getBoundingClientRect().bottom + 14 - bunn.getBoundingClientRect().top;
    if (over > 0) { ark.scrollTop += over; }
  }
  function nummer(l) { var n = 0; return grupper(l, function (s) { n += 1; return h('p', { 'class': 'optrinn' }, [h('b', { raa: String(n) }), h('span', { raa: s.text })]); }); }

  // ---------- lage maten: ett steg om gangen i stor skrift ----------
  function start(id) {
    var o = hentet(id, function () { start(id); }); if (!o || !fersk(id)) { return; }
    try { lyd = lyd || new (window.AudioContext || window.webkitAudioContext)(); lyd.resume(); } catch (e) { lyd = null; }  // må startes av et trykk
    try { navigator.wakeLock.request('screen').then(function (w) { vaken = w; }, function () {}); } catch (e) { /* eldre nettlesere */ }
    kok = { id: id, o: o, nr: 0, ing: false }; sist = Date.now(); T.lukk(); mal();
  }
  function slutt() { kok = null; if (vaken) { vaken.release(); vaken = null; } mal(); }
  function sekunder(t) { var a = TID.exec(t), b = TIMER.exec(t), s = a ? +a[1] * 60 : 0; if (b && (!a || b.index < a.index) && +b[1] <= 5) { s = +b[1] * 3600; } return s && s <= 18000 ? s : 0; }
  function igjen() { return klokke ? Math.max(0, Math.ceil((klokke.slutt - Date.now()) / 1000)) : 0; }
  function ur(s) { return (s >= 3600 ? Math.floor(s / 3600) + ':' : '') + T.to(Math.floor(s / 60) % 60) + ':' + T.to(s % 60); }
  function pip() {
    if (!lyd) { return; }
    [0, .25, .5].forEach(function (t) { var o = lyd.createOscillator(), g = lyd.createGain(); o.frequency.value = 880; g.gain.setValueAtTime(.25, lyd.currentTime + t); g.gain.exponentialRampToValueAtTime(.001, lyd.currentTime + t + .2); o.connect(g); g.connect(lyd.destination); o.start(lyd.currentTime + t); o.stop(lyd.currentTime + t + .22); });
  }
  function urknapp(s) {
    if (klokke) { return h('button', { 'class': 'kkur' + (igjen() ? '' : ' ute'), id: 'kkur', onclick: function () { klokke = null; mal(); } }, [h('b', { raa: ur(igjen()) }), h('small', { text: igjen() ? 'Stopp' : 'Tiden er ute. Trykk for å stoppe' })]); }
    return s ? h('button', { 'class': 'kkur ledig', onclick: function () { klokke = { slutt: Date.now() + s * 1000, pip: 0, id: kok.id }; mal(); }, text: 'Start klokka på ' + tid(s / 60) }) : null;
  }
  function mal() {
    var boks = document.getElementById('kokken'), pille = document.getElementById('kkpille');
    if (boks) { boks.parentNode.removeChild(boks); } if (pille) { pille.parentNode.removeChild(pille); }
    if (!kok) {
      if (klokke) { document.body.appendChild(h('button', { id: 'kkpille', 'class': igjen() ? '' : 'ute', onclick: function () { if (!igjen()) { klokke = null; } else { start(klokke.id); } mal(); } }, [h('b', { raa: ur(igjen()) }), h('small', { text: igjen() ? 'Kjøkkenklokka' : 'Tiden er ute' })])); }
      return;
    }
    var o = kok.o, s = o.steps[kok.nr], siste = kok.nr === o.steps.length - 1, lang = s.text.length;
    function til(n) { return function () { kok.nr = n; mal(); }; }
    document.body.appendChild(h('div', { id: 'kokken', role: 'dialog', 'class': kok.ing ? 'ing' : '' }, [
      h('div', { 'class': 'kktopp' }, [h('b', { raa: o.name }), h('span', { text: 'Steg ' + (kok.nr + 1) + ' av ' + o.steps.length }), h('button', { 'class': 'kkbytt', onclick: function () { kok.ing = !kok.ing; mal(); }, text: kok.ing ? 'Steget' : 'Ingredienser' }), h('button', { 'class': 'kklukk', onclick: slutt, text: 'Lukk' })]),
      h('div', { 'class': 'kkmidt' }, [h('div', { 'class': 'kksteg' }, [s.group ? h('h3', { raa: s.group }) : null, h('p', { 'class': lang > 420 ? 'mini' : lang > 220 ? 'mellomstor' : '', raa: s.text }), urknapp(sekunder(s.text))]),
        h('div', { 'class': 'kking' }, grupper(o.lines, function (x) { return h('p', { raa: tall(x.text) }); }))]),
      h('div', { 'class': 'kkbunn' }, [h('button', { disabled: !kok.nr, onclick: til(kok.nr - 1), text: 'Forrige' }), h('div', { 'class': 'kkprikker', 'aria-hidden': 'true' }, o.steps.map(function (x, i) { return h('i', { 'class': i <= kok.nr ? 'paa' : '' }); })),
        h('button', { 'class': 'neste', onclick: siste ? slutt : til(kok.nr + 1), text: siste ? 'Maten er klar' : 'Neste' })])]));
  }
  setInterval(function () {
    if (kok && Date.now() - sist > 3 * 3600000) { slutt(); return; }  // noen gikk fra den
    if (!klokke) { return; }
    var n = igjen(), e = document.querySelector('#kkur b, #kkpille b');
    if (e) { e.textContent = ur(n); }
    if (!n) { if (!klokke.pip) { mal(); } if (klokke.pip < 40 && klokke.pip % 2 === 0) { pip(); } klokke.pip += 1; if (klokke.pip > 300) { klokke = null; mal(); } }
  }, 1000);
  ['touchstart', 'mousedown', 'keydown'].forEach(function (e) { document.addEventListener(e, function () { sist = Date.now(); }, true); });

  return { start: function (t) { T = t; h = T.h; }, hent: hent, vis: vis, foto: foto, bilde: function (m) { var r = m && rett(m.dish); return r && r.recipe && r.recipe.photo ? foto(r.id, r.recipe.photo) : null; }, har: function (id) { var r = rett(id); return !!(r && r.recipe); }, aktiv: function () { return !!(kok || klokke); } };
})();
