/* Planen for uka eller måneden, fra skolen eller barnehagen: en voksen legger inn PDF eller bilde, og barnet åpner den med ett trykk. PDF-en gjøres om til bilder når den legges inn, så eldre nettbrett også kan vise den. */
window.PLAN = (function () {
  'use strict';
  var T, h, aapen = null, rort = 0, STR = [0, 1, 1.5, 2.2];
  var IKON = '<svg class="fik" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5.500 3h9l4.500 4.500V21h-13.500zM14 3v5h5M9 12.500h6.500M9 16.500h6.500"/></svg>';
  function ikon() { var s = h('span', { 'class': 'planik' }); s.innerHTML = IKON; return s; }
  function mandag(n) { return T.iso(T.pluss(T.mandag(T.naa()), n * 7)); }
  function til(id) { return (T.st().plans || []).filter(function (p) { return !id || p.person === id; }); }
  function maaned(n) { var d = T.naa(); return T.iso(new Date(d.getFullYear(), d.getMonth() + n, 1, 12)).slice(0, 7); }
  function mndnavn(m) { return T.stor(T.MND[+m.slice(5) - 1]); }
  function navnet(p) { return p.month ? mndnavn(p.month) : !p.week ? 'Hver uke' : p.week === mandag(0) ? 'Denne uka' : p.week === mandag(1) ? 'Neste uke' : 'Uke ' + T.ukenr(T.fraIso(p.week)); }
  function folk() { return T.st().people.filter(function (p) { return til(p.id).length; }); }
  // Fra fredag ettermiddag er det neste uke som teller
  function best(id) {
    var l = til(id), n = T.naa(), d = n.getDay(), helg = d === 6 || d === 0 || (d === 5 && n.getHours() >= 15);
    function uke(i) { return l.filter(function (p) { return p.week === mandag(i); })[0]; }
    var m = helg ? mandag(1).slice(0, 7) : maaned(0);
    function mnd(x) { return l.filter(function (p) { return p.month === x; })[0]; }
    return (helg && uke(1)) || (helg && m !== maaned(0) && mnd(m)) || uke(0) || mnd(maaned(0)) || l.filter(function (p) { return !p.week && !p.month; })[0] || l[0];
  }

  /* Knappen på forsiden og i kalenderen. Finnes ikke før en voksen har lagt inn en plan */
  function knapp(id, liten) {
    var f = folk(), l = til(id), m = l.filter(function (p) { return p.month; }).length, en = id || f.length === 1; if (!l.length) { return null; }
    return h('button', { 'class': 'planknapp' + (liten ? ' smal' : ''), 'aria-label': 'Plan', onclick: function () { vis(id); } }, [ikon(), liten ? null : h('b', { text: !m ? (en ? 'Ukeplan' : 'Ukeplaner') : m === l.length ? (en ? 'Månedsplan' : 'Månedsplaner') : 'Planer' })]);
  }

  // ---------- stor visning ----------
  function vis(id) { var p = best(id || (folk()[0] || {}).id); if (!p) { return; } aapen = { plan: p, str: 1 }; rort = Date.now(); mal(); }
  function lukk() { var e = document.getElementById('planen'); aapen = null; if (e) { e.parentNode.removeChild(e); } }
  function bredde(ark) { [].forEach.call(ark.querySelectorAll('img'), function (i) { var s = STR[aapen.str]; if (s) { i.style.width = s * 100 + '%'; i.style.maxHeight = 'none'; } else { i.style.width = 'auto'; i.style.maxHeight = ark.clientHeight - 24 + 'px'; } }); }
  function mal() {
    var gammel = document.getElementById('planen'), p = aapen.plan, f = folk(), mine = til(p.person), ark = h('div', { 'class': 'plark', onclick: function (e) { if (e.target === ark) { lukk(); } } }), n;
    function storre(d) { return h('button', { 'class': 'plstr', disabled: !STR[aapen.str + d] && STR[aapen.str + d] !== 0, 'aria-label': d > 0 ? 'Større' : 'Mindre', onclick: function () { aapen.str += d; mal(); }, text: d > 0 ? '+' : '−' }); }
    if (gammel) { gammel.parentNode.removeChild(gammel); }
    document.body.appendChild(h('div', { id: 'planen', role: 'dialog', 'aria-label': 'Plan' }, [
      h('div', { 'class': 'pltopp' }, [
        h('div', { 'class': 'plhvem' }, f.map(function (x) { return h('button', { 'class': x.id === p.person ? 'paa' : '', 'aria-pressed': String(x.id === p.person), onclick: function () { vis(x.id); } }, [T.hode(x), h('b', { raa: x.name })]); })),
        h('div', { 'class': 'pluker' }, [h('span', { 'class': 'pluke', text: p.month ? mndnavn(p.month) : p.week ? 'Uke ' + T.ukenr(T.fraIso(p.week)) : 'Timeplan' })].concat(mine.length > 1 ? mine.map(function (x) { return h('button', { 'class': x.id === p.id ? 'paa' : '', onclick: function () { aapen.plan = x; mal(); }, text: navnet(x) }); }) : [])),
        h('div', { 'class': 'plhoyre' }, [storre(-1), storre(1), h('button', { 'class': 'pllukk', onclick: lukk, text: 'Lukk' })])]), ark]));
    for (n = 0; n < p.pages; n += 1) { side(ark, p, n); }
    bredde(ark);
  }
  function side(ark, p, n) {
    var i = h('img', { alt: '' }); ark.appendChild(i);
    i.onerror = function () { if (i.parentNode) { i.parentNode.replaceChild(h('p', { 'class': 'plfeil', text: 'Får ikke hentet planen. Prøv igjen om litt.' }), i); } };
    T.hentFil('plan/' + p.id + '/' + n, function (u, egen) { i.onload = function () { if (egen) { URL.revokeObjectURL(u); } }; if (u) { i.src = u; } else { i.onerror(); } });
  }
  ['touchstart', 'mousedown', 'keydown'].forEach(function (e) { document.addEventListener(e, function () { rort = Date.now(); }, true); });
  setInterval(function () { if (aapen && Date.now() - rort > 5 * 60000) { lukk(); } }, 5000);
  document.addEventListener('keydown', function (e) { if (aapen && e.key === 'Escape') { lukk(); } });

  // ---------- fil til bilder ----------
  function tegnet(c) { var d = c.toDataURL('image/jpeg', .85); return d.length > 3500000 ? c.toDataURL('image/jpeg', .6) : d; }
  function avBilde(fil) {
    return new Promise(function (ok, nei) {
      var img = new Image(), url = URL.createObjectURL(fil);
      img.onerror = function () { URL.revokeObjectURL(url); nei(new Error('Klarte ikke å åpne filen. Bruk en PDF eller et bilde.')); };
      img.onload = function () { var k = Math.min(1, 2200 / Math.max(img.width, img.height)), c = document.createElement('canvas'); c.width = Math.round(img.width * k); c.height = Math.round(img.height * k); c.getContext('2d').drawImage(img, 0, 0, c.width, c.height); URL.revokeObjectURL(url); ok([tegnet(c)]); };
      img.src = url;
    });
  }
  // Leseren hentes bare når noen legger inn en PDF. import() står i en tekst, for eldre nettlesere stopper på selve ordet
  function leser() {
    var mappe = location.href.replace(/[?#].*$/, '').replace(/[^/]*$/, '') + 'tavle/pdf/', v = window.UTGAVE || '';
    return new Promise(function (ok) { ok(new Function('u', 'return import(u)')(mappe + 'pdf.js' + v)); }).then(function (m) { m.GlobalWorkerOptions.workerSrc = mappe + 'worker.js' + v; return m; }, function () { throw new Error('Denne nettleseren kan ikke lese PDF. Legg inn planen fra telefonen, eller ta et bilde av den.'); });
  }
  function avPdf(fil, plass) {
    return leser().then(function (pdf) {
      return new Promise(function (ok, nei) { var r = new FileReader(); r.onload = function () { ok(r.result); }; r.onerror = nei; r.readAsArrayBuffer(fil); }).then(function (buf) { return pdf.getDocument({ data: new Uint8Array(buf), isEvalSupported: false }).promise; }).then(function (d) {
        var ut = [], alle = Math.min(d.numPages, plass);
        function neste(nr) {
          if (nr > alle) { ut.flere = d.numPages > alle; d.destroy(); return ut; }
          return d.getPage(nr).then(function (s) {
            var v = s.getViewport({ scale: 1 }), c = document.createElement('canvas'), g; v = s.getViewport({ scale: 2200 / Math.max(v.width, v.height) }); c.width = Math.round(v.width); c.height = Math.round(v.height); g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height);
            return s.render({ canvasContext: g, viewport: v }).promise.then(function () { ut.push(tegnet(c)); c.width = c.height = 0; return neste(nr + 1); });
          });
        }
        return neste(1);
      }, function (e) { throw new Error(e && e.name === 'PasswordException' ? 'PDF-en er låst med passord. Ta et bilde av planen i stedet.' : 'Klarte ikke å åpne filen. Bruk en PDF eller et bilde.'); });
    });
  }
  function les(fil, plass) { return fil.type === 'application/pdf' || /\.pdf$/i.test(fil.name) ? avPdf(fil, plass) : avBilde(fil); }

  // ---------- Foreldre: legg inn og ta bort ----------
  function ny(send, valgt) {
    var n = T.naa(), d = n.getDay(), a = { hvem: valgt ? [valgt] : [], uke: d === 6 || d === 0 || (d === 5 && n.getHours() >= 12) ? mandag(1) : mandag(0), mnd: null, sider: [], jobber: false, feil: '' }, MAKS = 8;
    var barn = skolefolk(); if (!valgt && barn.length === 1) { a.hvem = [barn[0].id]; }
    var ett = T.st().people.filter(function (p) { return p.id === a.hvem[0]; })[0];
    if (ett && ett.place && ett.place.kind === 'barnehage') { a.uke = null; a.mnd = maaned(n.getDate() > 24 ? 1 : 0); }  // barnehagen gir gjerne ut én plan for måneden
    function velg(filer) {
      var l = [].slice.call(filer); a.jobber = true; a.feil = ''; T.tegn();
      (function neste() {
        var x = l.shift(); if (!x || a.sider.length >= MAKS) { a.jobber = false; if (x) { a.feil = 'Det er plass til 8 sider. Resten er ikke med.'; } T.tegn(); return; }
        les(x, MAKS - a.sider.length).then(function (s) { a.sider = a.sider.concat(s); if (s.flere) { a.feil = 'Det er plass til 8 sider. Resten er ikke med.'; } neste(); }, function (e) { a.jobber = false; a.feil = e.message; T.tegn(); });
      })();
    }
    function lag() {
      var fil = h('input', { type: 'file', accept: 'application/pdf,image/*', multiple: true, 'class': 'skjult', id: 'planfil' }); fil.addEventListener('change', function () { if (fil.files.length) { velg(fil.files); } });
      return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Ny plan' }), h('p', { 'class': 'ledetekst', text: 'Hvem er den til?' }),
        h('div', { 'class': 'valg' }, barn.map(function (p) { var paa = a.hvem.indexOf(p.id) >= 0; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), onclick: function () { a.hvem = paa ? a.hvem.filter(function (i) { return i !== p.id; }) : a.hvem.concat([p.id]); T.tegn(); } }, [h('span', { 'class': 'prikk', style: 'background:' + p.color }), h('span', { raa: p.name })]); })),
        h('p', { 'class': 'ledetekst', text: 'Når gjelder den?' }),
        h('div', { 'class': 'valg' }, [[mandag(0), null, 'Denne uka'], [mandag(1), null, 'Neste uke'], [null, maaned(0), 'Denne måneden'], [null, maaned(1), 'Neste måned'], [null, null, 'Hver uke']].map(function (x) { var paa = a.uke === x[0] && a.mnd === x[1]; return h('button', { 'class': paa ? 'paa' : '', 'aria-pressed': String(paa), onclick: function () { a.uke = x[0]; a.mnd = x[1]; T.tegn(); } }, [h('span', { text: x[2] }), x[0] ? h('small', { 'class': 'plnr', text: 'Uke ' + T.ukenr(T.fraIso(x[0])) }) : x[1] ? h('small', { 'class': 'plnr', raa: mndnavn(x[1]) }) : null]); })),
        fil, a.sider.length ? h('div', { 'class': 'plsider' }, a.sider.map(function (s, i) { return h('button', { 'aria-label': 'Ta bort siden', onclick: function () { a.sider.splice(i, 1); T.tegn(); } }, [h('img', { src: s, alt: '' }), h('span', { 'aria-hidden': 'true', text: '×' })]); })) : null,
        a.jobber ? h('p', { 'class': 'svak', role: 'status', text: 'Åpner planen …' }) : h('div', { 'class': 'rad' }, [h('label', { 'class': 'knapp' + (a.sider.length ? '' : ' sterk'), 'for': 'planfil', tabindex: '0', text: a.sider.length ? 'Legg til en side' : 'Velg PDF eller bilde' })]),
        h('p', { 'class': 'feiltekst', role: 'alert', text: a.feil }),
        h('div', { 'class': 'rad' }, [a.sider.length ? h('button', { 'class': 'knapp sterk', disabled: a.jobber, onclick: function () { if (!a.hvem.length) { a.feil = 'Velg hvem planen er til.'; T.tegn(); return; } T.lukk(); T.si('Legger inn planen …'); send('plan', { people: a.hvem, week: a.uke, month: a.mnd, pages: a.sider }, 'Planen ligger på tavla.', lag); }, text: 'Lagre' }) : null, h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Avbryt' })])]);
    }
    T.visArk(lag);
  }
  function skolefolk() { var st = T.st(), l = st.people.filter(function (p) { return p.kid || p.school; }); return l.length ? l : st.people; }
  function del(send, boks) {
    var l = skolefolk().concat(T.st().people.filter(function (p) { return skolefolk().indexOf(p) < 0 && til(p.id).length; }));
    return [boks('Uke- og månedsplaner', [h('p', { text: 'Legg inn planen fra skolen eller barnehagen som PDF eller bilde, for en uke eller en måned. Barna åpner den med ett trykk på forsiden av tavla.' })].concat(l.map(function (p) {
      return h('div', { 'class': 'planbarn' }, [T.hode(p), h('div', { 'class': 'hva1' }, [h('b', { raa: p.name })].concat(til(p.id).length ? til(p.id).map(function (x) {
        return h('div', { 'class': 'planrad' }, [h('button', { 'class': 'lenke', onclick: function () { aapen = { plan: x, str: 1 }; rort = Date.now(); mal(); }, text: navnet(x) }), x.week ? h('small', { text: 'Uke ' + T.ukenr(T.fraIso(x.week)) }) : null, h('button', { 'class': 'planvekk', 'aria-label': 'Ta bort planen', onclick: function () { bort(send, x); }, text: '×' })]);
      }) : [h('span', { 'class': 'svak', text: 'Ingen plan ennå' })])), h('button', { 'class': 'knapp', onclick: function () { ny(send, p.id); }, text: 'Legg inn' })]);
    })).concat([h('p', { 'class': 'svak', text: 'Planen forsvinner av seg selv når uka eller måneden er over. Den lagres bare i Home Assistant hos dere.' })]))];
  }
  function bort(send, x) { T.visArk(function () { return T.bakgrunn([h('h2', { 'class': 'stor', text: 'Ta bort planen?' }), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp sterk', onclick: function () { T.lukk(); send('plan/delete', { id: x.id }, 'Planen er tatt bort.'); }, text: 'Ta bort' }), h('button', { 'class': 'knapp', onclick: T.lukk, text: 'Avbryt' })])]); }); }

  return { start: function (t) { T = t; h = T.h; }, knapp: knapp, vis: vis, har: function (id) { return !!til(id).length; }, del: del, aktiv: function () { return !!aapen; } };
})();
