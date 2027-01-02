/* Oppgavene til de voksne: kortet under «Hvem er du?» og siden bak det. Ingen penger, ingen skjermtid og ingen godkjenning. ES5 for Safari 12. */
(function () {
  'use strict';
  var T, FARGER = ['#d6432f', '#1f78d1', '#1d8a54', '#8b4fc4', '#b0541a', '#0d7f86'];
  function E(s) { return T.esc(s); }
  function t(s) { return E(T.t(s)); }
  function mine(p) { return T.st().adult.tasks.filter(function (x) { return x.who ? x.who.indexOf(p.id) >= 0 : x.person === p.id || x.person === null; }); }  // who: fra Huset følger med, bare for dem som er valgt
  function delt(p) { var l = mine(p); return { dag: l.filter(function (x) { return x.day === 0; }), uke: l.filter(function (x) { return x.day > 0; }).sort(function (a, b) { return a.day - b.day; }) }; }
  function dagnavn(n) { return n === 0 ? 'I dag' : n === 1 ? 'I morgen' : T.stor(T.DAGER[T.pluss(T.naa(), n).getDay()]); }
  function under(x, uten) { return [uten || !x.day ? '' : t(dagnavn(x.day)), x.late ? t('Skulle vært gjort ' + T.DAGER[T.fraIso(x.late).getDay()]) : '', x.done && x.person === null && T.person(x.by) ? t('Gjort av ' + T.person(x.by).name) : x.person === null ? t('Den som får tid') : '', x.weekly ? t('Hver uke') : ''].filter(Boolean).map(function (s, i) { return i ? s.charAt(0).toLowerCase() + s.slice(1) : s; }).join(', '); }
  function hake(x) { return '<i class="vhake' + (x.done ? ' paa' : '') + '" aria-hidden="true"></i>'; }
  function rad(x, uten) { var u = under(x, uten); return '<button class="voppg' + (x.done ? ' gjort' : '') + '" role="checkbox" aria-checked="' + !!x.done + '" data-oppg="' + E(x.id) + '"><span><b>' + E(x.text) + '</b>' + (u ? '<small>' + u + '</small>' : '') + '</span>' + hake(x) + '</button>'; }
  function hodet(p, k) { return '<span class="hodet ' + (k || '') + '" style="background:' + E(p.color) + '"><svg viewBox="' + (p.photo ? '0 0 100 100' : '-10 -10 120 120') + '">' + T.dyr(p) + '</svg></span>'; }
  function status(d) { var n = d.dag.filter(function (x) { return !x.done; }).length; return !d.dag.length ? 'Ingenting i dag' : n ? n + ' igjen i dag' : 'Alt er gjort i dag'; }
  function tilbake(k) { return '<button class="tilb ' + (k || '') + '" data-tilbake="1" aria-label="' + t('Tilbake') + '"><svg viewBox="0 0 24 24" width="30" height="30"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/></svg></button>'; }
  function ny(k) { return '<button class="knapp ' + (k || 'sterk') + ' vny" data-ny="1">' + t('Ny oppgave') + '</button>'; }
  function topp(p, d) { return '<div class="topp vtopp">' + tilbake() + hodet(p, 'vhode') + '<div class="vnavn1"><h1>' + E(p.name) + '</h1><span>' + t(status(d)) + '</span></div>' + ny() + '</div>'; }
  function tomt(s) { return '<p class="vtomt">' + t(s) + '</p>'; }
  function mag(f) { return '<i class="mag" style="background-color:' + f + '" aria-hidden="true"></i>'; }
  function ring(d, p, s) {  // én bit av ringen for hver oppgave i dag
    var n = Math.max(1, d.dag.length), r = 44, o = 2 * Math.PI * r, bit = o / n, luft = n > 1 ? 7 : 0;
    return '<div class="vring" style="width:' + s + 'px;height:' + s + 'px"><svg width="' + s + '" height="' + s + '" viewBox="0 0 100 100"><g transform="rotate(-90 50 50)" fill="none" stroke-width="7" stroke-linecap="round">' + (d.dag.length ? d.dag : [{}]).map(function (x, i) { return '<circle cx="50" cy="50" r="' + r + '" stroke="' + (x.done ? '#ffc857' : '#3b3f74') + '" stroke-dasharray="' + (bit - luft - (n > 1 ? 7 : 0)).toFixed(2) + ' ' + o.toFixed(2) + '" stroke-dashoffset="' + (-i * bit - (n > 1 ? 7 : 0)).toFixed(2) + '"/>'; }).join('') + '</g></svg><div class="vimidt">' + hodet(p) + '<h1>' + E(p.name) + '</h1><span>' + t(status(d)) + '</span></div></div>';
  }
  var UT = {
    huset: function (p, d) { return topp(p, d) + '<div class="vto"><section class="vlapp"><h2>' + t('I dag') + '</h2>' + (d.dag.map(function (x) { return rad(x); }).join('') || tomt('Ingenting i dag')) + '</section><section class="vlapp"><h2>' + t('Resten av uka') + '</h2>' + (d.uke.map(function (x) { return rad(x); }).join('') || tomt('Ingenting mer denne uka')) + '</section></div>'; },
    kjoleskapet: function (p, d) {
      return '<div class="frys vfrys"><button class="papir ktil" data-tilbake="1" aria-label="' + t('Tilbake') + '"><svg viewBox="0 0 24 24" width="34" height="34"><path d="M15 5l-7 7 7 7" fill="none" stroke="currentColor" stroke-width="2.500" stroke-linecap="round" stroke-linejoin="round"/></svg></button>' + hodet(p, 'magnet vhode') + '<h1 class="vkst" style="font-size:' + Math.min(innerWidth < 761 ? 50 : 88, Math.floor((innerWidth - (innerWidth < 761 ? 204 : 330)) / (Math.max(p.name.length, 4) * .62))) + 'px" aria-label="' + E(p.name) + '">' + p.name.split('').map(function (c, i) { var a = 'rotate(' + [-6, 4, -3, 5][i % 4] + 'deg)'; return '<span style="color:' + ['#d63b2f', '#1f6fb8', '#2b8a4b', '#c25a00'][i % 4] + ';-webkit-transform:' + a + ';transform:' + a + '">' + (c === ' ' ? '&nbsp;' : E(c)) + '</span>'; }).join('') + '</h1><i class="haandtak"></i></div><div class="dor vdor"><i class="haandtak"></i><section class="papir ark1 vark">' + mag('#d63b2f') + '<h2>' + t('I dag') + '</h2>' + (d.dag.map(function (x) { return rad(x); }).join('') || tomt('Ingenting i dag')) + '</section><div class="vside"><section class="papir gul">' + mag('#2b8a4b') + '<h2>' + t('Resten av uka') + '</h2>' + (d.uke.map(function (x) { return rad(x); }).join('') || tomt('Ingenting mer denne uka')) + '</section><button class="papir vnylapp" data-ny="1">' + mag('#1f6fb8') + t('Ny oppgave') + '</button></div></div>';
    },
    fargene: function (p, d) {
      var m = innerWidth < 761, n = m ? Math.min(2, d.dag.length) : Math.min(4, d.dag.length);
      function skrift(s) { var l = Math.max.apply(null, s.split(/[\s-]+/).map(function (o) { return o.length; })); return Math.max(17, Math.min(m ? 27 : 38, Math.floor((innerWidth / Math.max(1, n) - (m ? 34 : 50)) / (l * .45)))); }  // hele ord, aldri delt
      return topp(p, d) + '<div class="vfarger">' + (d.dag.length ? '' : '<div class="vfelt vingen"><b>' + t('Ingenting i dag') + '</b></div>') + d.dag.map(function (x, i) { var u = under(x); return '<button class="vfelt' + (x.done ? ' gjort' : '') + '" role="checkbox" aria-checked="' + !!x.done + '" data-oppg="' + E(x.id) + '" style="background:' + (x.done ? '#2d2a25' : FARGER[i % 6]) + '"><b style="font-size:' + skrift(x.text) + 'px">' + E(x.text) + '</b><small>' + u + '</small>' + hake(x) + '</button>'; }).join('') + '</div><section class="vresten"><h2>' + t('Resten av uka') + '</h2><div class="vspalter">' + (d.uke.map(function (x) { return rad(x); }).join('') || tomt('Ingenting mer denne uka')) + '</div></section>';
    },
    dognet: function (p, d) {
      var m = innerWidth < 761, s = Math.round(m ? Math.min(270, innerWidth - 90) : Math.min(430, innerWidth * .42, innerHeight - 160));
      return '<div class="vdogn"><div class="vring1">' + ring(d, p, s) + '</div><div class="vliste"><div class="vdt">' + tilbake() + ny('lys1') + '</div><section><h2>' + t('I dag') + '</h2>' + (d.dag.map(function (x) { return rad(x); }).join('') || tomt('Ingenting i dag')) + '</section><section><h2>' + t('Resten av uka') + '</h2>' + (d.uke.map(function (x) { return rad(x); }).join('') || tomt('Ingenting mer denne uka')) + '</section></div></div>';
    },
    linja: function (p, d) {
      var i, dager = '';
      for (i = 0; i < 7; i += 1) { dager += '<b' + (i ? '' : ' class="paa"') + '>' + t(T.KORT[(T.pluss(T.naa(), i).getDay() + 6) % 7]).slice(0, innerWidth < 761 ? 1 : 9) + '</b>'; }
      return topp(p, d) + '<div class="vlinjer"><div class="vlrad vldager"><span></span><div class="vldag">' + dager + '</div><i></i></div>' + (d.dag.length ? '' : '<div class="vlrad">' + tomt('Ingenting i dag') + '</div>') + d.dag.concat(d.uke).map(function (x) { var u = under(x, true); return '<button class="vlrad voppg' + (x.done ? ' gjort' : '') + '" role="checkbox" aria-checked="' + !!x.done + '" data-oppg="' + E(x.id) + '"><span><b>' + E(x.text) + '</b>' + (u ? '<small>' + u + '</small>' : '') + '</span><div class="vlstrek"><s></s><u style="left:' + ((x.day + .5) / 7 * 100).toFixed(2) + '%;background:' + (x.done ? '#1d8a54' : E(p.color)) + '"></u></div>' + hake(x) + '</button>'; }).join('') + '</div>';
    }
  };
  // ---------- ny oppgave, og alle oppgavene ----------
  function ark(p, x) {
    var h = T.h, a = { id: x ? x.id : null, text: x ? x.text : '', person: x ? x.person : p.id, hver: !!(x && x.days.length), dager: x ? x.days.slice() : [], dag: x && x.date && x.date > T.iso(T.naa()) ? x.date : T.iso(T.naa()), feil: '' };
    T.visArk(function lag() {
      var felt = h('div'), inn = h('input', { type: 'text', maxlength: 80, placeholder: 'For eksempel: Vaske bilen', 'aria-label': 'Hva skal gjøres?' });
      inn.value = a.text; inn.addEventListener('input', function () { a.text = inn.value; });
      function valg(paa, f, tekst, raa) { return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(!!paa), onclick: f }, [raa ? h('span', { raa: tekst }) : h('span', { text: tekst })]); }
      var mal = T.stille(function () {
        felt.innerHTML = '';
        felt.appendChild(h('p', { 'class': 'ledetekst', text: 'Hvem skal gjøre det?' }));
        felt.appendChild(h('div', { 'class': 'valg' }, T.st().adult.who.map(function (i) { return valg(a.person === i, function () { a.person = i; mal(); }, T.person(i).name, true); }).concat([valg(a.person === null, function () { a.person = null; mal(); }, 'Den som får tid')])));
        felt.appendChild(h('div', { 'class': 'bytt iark' }, [['Én dag', false], ['Hver uke', true]].map(function (v) { return h('button', { 'class': a.hver === v[1] ? 'paa' : '', onclick: function () { a.hver = v[1]; if (a.hver && !a.dager.length) { a.dager = [(T.fraIso(a.dag).getDay() + 6) % 7]; } mal(); }, text: v[0] }); })));
        if (!a.hver) { felt.appendChild(T.dagvelger(a, mal)); return; }
        felt.appendChild(h('div', { 'class': 'valg' }, T.KORT.map(function (k, i) { var paa = a.dager.indexOf(i) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), 'aria-label': T.DAGER[(i + 1) % 7], onclick: function () { if (paa) { a.dager.splice(a.dager.indexOf(i), 1); } else { a.dager.push(i); } mal(); }, text: k }); })));
      });
      function lagre() {
        if (!a.text.trim()) { a.feil = 'Skriv hva som skal gjøres.'; T.tegn(); return; }
        if (a.hver && !a.dager.length) { a.feil = 'Velg minst én dag.'; T.tegn(); return; }
        T.lukk(); T.gjor('adult', { id: a.id, text: a.text, person: a.person, days: a.hver ? a.dager : [], date: a.dag }, 'Lagret: ' + T.stor(a.text.trim()) + '.');
      }
      inn.addEventListener('keydown', function (e) { if (e.key === 'Enter') { lagre(); } });
      mal();
      return T.bakgrunn([h('h2', { 'class': 'stor', text: a.id ? 'Endre oppgaven' : 'Ny oppgave' }), h('div', { 'class': 'felt' }, [inn]), a.feil ? h('p', { 'class': 'feiltekst', role: 'alert', text: a.feil }) : null, felt,
        h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: lagre, text: 'Lagre' }), h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Avbryt' }),
          a.id ? h('button', { 'class': 'knapp', onclick: function () { T.lukk(); T.gjor('adult/delete', { id: a.id }, 'Fjernet.'); }, text: 'Slett' }) : T.st().adult.all.length ? h('button', { 'class': 'knapp', onclick: function () { alle(p); }, text: 'Se alt' }) : null])]);
    });
  }
  function alle(p) {
    var h = T.h;
    T.visArk(function () {
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Oppgavene til de voksne' }), h('div', { 'class': 'retter' }, T.st().adult.all.map(function (x) {
        return h('button', { onclick: function () { ark(p, x); } }, [h('b', { raa: x.text }), h('span', { text: (x.person && T.person(x.person) ? T.person(x.person).name : 'Den som får tid') + ', ' + T.naarHusk(x) })]);
      })), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { ark(p, null); }, text: 'Ny oppgave' }), h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Lukk' })])]);
    });
  }
  // ---------- det som er gjort ----------
  function historikk() {
    var h = T.h, antall = 100, svar = null, feil = '', venter = false;
    function hent() {
      venter = true;
      T.call('historikk?antall=' + antall).then(function (j) { svar = j; feil = ''; venter = false; T.tegn(); }, function (e) { feil = e.message === 'Failed to fetch' || e.name === 'TypeError' ? 'Får ikke kontakt. Prøv igjen.' : e.message; venter = false; T.tegn(); });
    }
    function dag(d) { return d === T.iso(T.naa()) ? 'I dag' : d === T.iso(T.pluss(T.naa(), -1)) ? 'I går' : T.stor(T.DAGER[T.fraIso(d).getDay()]) + ' ' + T.datoTekst(d); }
    T.visArk(function () {
      var forrige = '', liste = [];
      (svar ? svar.done : []).forEach(function (x) {
        var d = x.ts.slice(0, 10), p = x.by && T.person(x.by);
        if (d !== forrige) { liste.push(h('h3', { 'class': 'vgdag', text: dag(d) })); forrige = d; }
        liste.push(h('div', { 'class': 'vgjort' }, [h('span', null, [h('b', { raa: x.text }), p ? h('small', { raa: p.name }) : null]), h('time', { text: x.ts.slice(11, 16) })]));
      });
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Gjort av de voksne' })].concat(liste, [
        svar && !liste.length ? h('p', { 'class': 'svak', text: 'Ingenting ennå. Det dere krysser av, kommer her.' }) : !svar && !feil ? h('p', { 'class': 'svak', text: 'Henter …' }) : null, feil ? h('p', { 'class': 'feiltekst', role: 'alert', text: feil }) : null,
        h('div', { 'class': 'rad' }, [feil || svar && svar.more ? h('button', { 'class': 'knapp', onclick: function () { if (venter) { return; } if (!feil) { antall += 100; } hent(); }, text: feil ? 'Prøv igjen' : 'Vis eldre' }) : null, h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Lukk' })])]));
    });
    hent();
  }
  window.VOKSEN = {
    // Om de voksne har oppgaver på tavla, og om en bestemt voksen er med
    med: function (st, id) { return !!st.adult && (!id || st.adult.who.indexOf(id) >= 0); },
    // Kortene står etter barna. Tallet er det som er igjen i dag
    kort: function (T_, apne) {
      T = T_; if (!T.st().adult) { return []; }
      return T.st().adult.who.map(T.person).filter(Boolean).map(function (p) {
        var d = delt(p);
        return T.h('button', { 'class': 'barnkort voksenkort', onclick: function () { apne(p.id); } }, [T.hode(p), T.h('b', { raa: p.name }), T.h('span', { 'class': 'linja1', text: status(d) }),
          T.h('span', { 'class': 'vprikker p' + d.dag.length, 'aria-hidden': 'true' }, d.dag.slice(0, 7).map(function (x) { return T.h('i', { 'class': x.done ? 'paa' : '' }); }))]);
      });
    },
    side: function (T_, id, tilbake_) {
      T = T_; var p = T.person(id), e = T.h('div', { 'class': 'side vside1 ' + ({ huset: 'huset', kjoleskapet: 'kjol', dognet: 'dhus' }[T.drakt] || '') });
      e.innerHTML = UT[T.drakt](p, delt(p));
      if (T.st().adult.log) { (e.querySelector('.vliste') || e).insertAdjacentHTML('beforeend', '<button class="knapp vhist" data-historikk="1">' + t('Historikk') + '</button>'); }
      e.addEventListener('click', function (v) {
        var b = v.target, x; while (b && b !== e && !(b.getAttribute && (b.getAttribute('data-oppg') || b.getAttribute('data-tilbake') || b.getAttribute('data-ny') || b.getAttribute('data-historikk')))) { b = b.parentNode; }
        if (!b || b === e) { return; }
        if (b.getAttribute('data-tilbake')) { tilbake_(); return; }
        if (b.getAttribute('data-ny')) { ark(p, null); return; }
        if (b.getAttribute('data-historikk')) { historikk(); return; }
        x = T.st().adult.tasks.filter(function (y) { return y.id === b.getAttribute('data-oppg'); })[0]; if (!x) { return; }
        x.done = !x.done; x.by = x.done ? p.id : null; T.tegn(); T.gjor(x.who ? 'house/done' : 'adult/done', { id: x.id, done: x.done, by: p.id });
      });
      return e;
    }
  };
})();
