/* Velgeren og Styring. Velgeren spør om familien eller huset skal vises. Styring lages av områdene i Home Assistant, og hvert utseende tegner rommene på sin måte.
   Skrevet for Safari 12. Alt som kan trykkes på, har data-gjor. Alt som kan dras, har data-dra. */
window.STYRING = (function () {
  'use strict';
  var MASKIN = window.MASKIN;
  var T, h, D = window.DRAKT || {}, modus = 'familien', fane = 'rom', rom = null, d = null, sett = '', feil = '', drar = null, vent = {}, kilde = 'bytt', aapnet = 0, foreslatt = null, pin = null, hentet = 0, sisteStart = 0, rotEl = null, lager = {}, nokkel = null, F = window.SENTRAL, egen = null, vanlig = false, loggerInn = false;
  var IK = {
    bytt: '<path d="M4 8h15M15 4l4 4-4 4M20 16H5M9 12l-4 4 4 4"/>', rom: '<path d="M3 11l9-7 9 7v9H3zM12 4v16M3 13h18"/>', lys: '<path d="M9 17c0-3-3-4-3-8a6 6 0 0 1 12 0c0 4-3 5-3 8zM9.500 20.500h5"/>',
    varme: '<path d="M10 14V5a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0zM12 9v8"/>', musikk: '<path d="M9 18V6l11-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="17.500" cy="16" r="2.500"/>', dorer: '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V8a4 4 0 0 1 8 0v3M12 15v2"/>',
    ulast: '<rect x="5" y="11" width="14" height="9" rx="2"/><path d="M8 11V7a4 4 0 0 1 7.500-2M12 15v2"/>', dor: '<path d="M6 21V4h12v17M3 21h18M14.500 12v1"/>', vindu: '<rect x="4" y="4" width="16" height="16" rx="1"/><path d="M12 4v16M4 12h16"/>', port: '<path d="M3 21V9l9-5 9 5v12M7 21v-9h10v9M7 15h10M7 18h10"/>', gardin: '<path d="M3 4h18M5 4v16h14V4M5 8h14M5 12h14M5 16h14"/>',
    tilbake: '<path d="M14 5l-7 7 7 7"/>', av: '<path d="M12 3v8M7 6a8 8 0 1 0 10 0"/>', forrige: '<path d="M18 6v12l-9-6zM6 6v12" fill="currentColor"/>', neste: '<path d="M6 6v12l9-6zM18 6v12" fill="currentColor"/>', pause: '<path d="M8.500 6v12M15.500 6v12" stroke-width="3.500"/>', spill: '<path d="M8 5v14l11-7z" fill="currentColor"/>'
  };
  var FANER = [['rom', 'Rom'], ['lys', 'Lys', 'lights'], ['varme', 'Varme', 'heat'], ['musikk', 'Musikk', 'media'], ['dorer', 'Dører', 'doors']];
  var PALETT = ['#4355c4', '#1d8a54', '#8b4fc4', '#d6432f', '#1f78d1', '#b0541a', '#0d7f86', '#b8356f'];
  function bland(a, b, t) { function p(c, i) { return parseInt(c.substr(1 + 2 * i, 2), 16); } return '#' + [0, 1, 2].map(function (i) { return ('0' + Math.round(p(a, i) + (p(b, i) - p(a, i)) * t).toString(16)).slice(-2); }).join(''); }

  // ---------- byggeklosser ----------
  function M() { return T.mobil(); }
  function E(s) { return T.esc(s).replace(/>/g, '&gt;'); }  // navn fra Home Assistant oversettes ikke
  function t(s) { return E(T.t(s)); }
  function ik(n, k) { return '<svg class="fik ' + (k || '') + '" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">' + IK[n] + '</svg>'; }
  function svg(w, H, inn, k) { return '<svg width="' + w + '" height="' + H + '" viewBox="0 0 ' + w + ' ' + H + '"' + (k ? ' class="' + k + '"' : '') + '>' + inn + '</svg>'; }
  function gjor(do_, id, v) { return ' data-gjor="' + do_ + '"' + (id === undefined ? '' : ' data-id="' + E(id) + '"') + (v === undefined ? '' : ' data-v="' + E(v) + '"'); }
  function knapp(tekst, do_, id, k, ikon) { return '<button class="knapp ' + (k || '') + '"' + gjor(do_, id) + '>' + (ikon ? ik(ikon) : '') + '<span>' + t(tekst) + '</span></button>'; }
  function gr(n, des) { return n === null || n === undefined ? '' : T.t(String(des === false ? Math.round(n) : Math.round(n * 2) / 2).replace('.', ',')) + '°'; }
  function uteNavn() { return window.FOSprak.lang === 'nb' ? 'Ute' : T.t('Utendørs'); }  // «Ute» alene betyr at noen er borte
  function navnPaa(r) { return r.id === 'ute' ? uteNavn() : r.name; }
  function antall(n) { return n === 1 ? '1 lys på' : n + ' lys på'; }
  function romAv(id) { return d && d.rooms.filter(function (r) { return r.id === id; })[0]; }
  function finn(id) { var ut = null; d.rooms.forEach(function (r) { ['lights', 'heat', 'media', 'doors'].forEach(function (k) { r[k].forEach(function (x) { if (x.id === id) { ut = x; } }); }); }); return ut; }
  function lysTekst(l) { return !l.ok ? T.t('Uten kontakt') : !l.on ? T.t('Av') : l.dim ? l.pct + ' %' : T.t('På'); }
  function inne() { return d && d.temp !== null ? t(gr(d.temp) + ' inne') : ''; }
  function under(r) { return [r.temp === null ? '' : E(gr(r.temp)), r.hum === null ? '' : t(Math.round(r.hum) + ' % fukt')].filter(Boolean); }
  function klokke() { return T.klokka(T.naa()); }
  function sl(x, k) { return '<div class="sl ' + (k || '') + '" data-dra="h" data-do="nivaa" data-id="' + E(x.id) + '" role="slider" aria-label="' + E(x.name) + '" aria-valuenow="' + x.pct + '"><u></u><i style="width:' + x.pct + '%"></i><b style="left:' + x.pct + '%"></b></div>'; }
  function br(x) { return '<button class="br' + (x.on ? ' pa' : '') + '" role="switch" aria-checked="' + x.on + '" aria-label="' + E(x.name) + '"' + gjor('veksle', x.id) + '><b></b></button>'; }

  function lysrad(x) {
    return '<div class="sr srlys' + (x.dim ? ' dimmes' : '') + (x.ok ? '' : ' dod') + '"><button class="srn"' + gjor('veksle', x.id) + '>' + ik('lys', x.on ? 'tent' : 'slukt') + '<b>' + E(x.name) + '</b></button>' + (x.dim && x.ok ? sl(x) : '') + '<span class="srv" data-tall="' + E(x.id) + '">' + E(lysTekst(x)) + '</span>' + (x.dim || !x.ok ? '' : br(x)) + '</div>';
  }
  var GJOR = { av: 'Av', varmer: 'Varmer', kjoler: 'Kjøler', holder: 'Varm nok', pa: 'På' };
  function varmetekst(x) { return !x.ok ? t('Uten kontakt') : t(GJOR[x.doing]) + (x.now === null ? '' : ', ' + t(gr(x.now) + ' nå')); }
  function pm(x) { return x.set && x.ok ? '<span class="pm"><button class="pmk" aria-label="' + t('Kaldere') + '"' + gjor('trinn', x.id, -1) + '>–</button><button class="pmk" aria-label="' + t('Varmere') + '"' + gjor('trinn', x.id, 1) + '>+</button></span>' : ''; }
  function varmerad(x) { return '<div class="sr srvarme' + (x.ok ? '' : ' dod') + '"><span class="srn"><span><b>' + E(x.name) + '</b><small>' + varmetekst(x) + '</small></span></span><strong data-tall="' + E(x.id) + '">' + (x.target === null ? '' : E(gr(x.target))) + '</strong>' + pm(x) + '</div>'; }
  function spill(x) {
    function k(n, do_, vis, kl) { return vis ? '<button class="' + (kl || '') + '" aria-label="' + t(n === 'pause' ? 'Pause' : n === 'spill' ? 'Spill' : n === 'neste' ? 'Neste sang' : 'Forrige sang') + '"' + gjor(do_, x.id) + '>' + ik(n) + '</button>' : ''; }
    return '<span class="spill">' + k('forrige', 'forrige', x.previous) + k(x.state === 'spiller' ? 'pause' : 'spill', 'spill', x.play, 'midtk') + k('neste', 'neste', x.next) + '</span>';
  }
  function musikkrad(x) {
    return '<div class="sr srmus"><span class="srn"><span><b>' + E(x.title || x.name) + '</b><small>' + (x.title ? (x.artist ? E(x.artist) + ', ' : '') + E(x.name) : t(x.state === 'av' ? 'Stille' : x.state === 'pause' ? 'Pause' : 'Spiller')) + '</small></span></span>' + spill(x) +
      (x.volume === null || x.state === 'av' ? '' : '<div class="vol">' + ik('musikk') + '<div class="sl" data-dra="h" data-do="volum" data-id="' + E(x.id) + '" role="slider" aria-label="' + t('Lydstyrke') + '" aria-valuenow="' + x.volume + '"><u></u><i style="width:' + x.volume + '%"></i><b style="left:' + x.volume + '%"></b></div></div>') + '</div>';
  }
  var DOR = { last: 'Låst', ulast: 'Ulåst', feil: 'Låsen har satt seg fast', apen: 'Åpen', lukket: 'Lukket', ukjent: 'Vet ikke' };
  function dorrad(x) {
    if (x.maskin) { return maskinrad(x); }
    var k = '', ikon = x.kind === 'las' ? (x.state === 'last' ? 'dorer' : 'ulast') : x.kind;
    if (x.ok && x.kind === 'las') { k = x.state === 'last' ? knapp('Lås opp', 'apne', x.id) : knapp('Lås', 'las', x.id, 'sterk'); }
    if (x.ok && x.kind === 'port') { k = x.state === 'apen' ? knapp('Lukk', 'lukk', x.id, 'sterk') : knapp('Åpne', 'apne', x.id); }
    if (x.ok && x.kind === 'gardin') { k = '<span class="tre">' + knapp('Opp', 'apne', x.id) + knapp('Stopp', 'stopp', x.id) + knapp('Ned', 'lukk', x.id) + '</span>'; }
    return '<div class="sr srdor' + (x.state === 'ulast' || x.state === 'feil' || (x.state === 'apen' && x.kind !== 'gardin') ? ' obs' : '') + (x.kind === 'gardin' ? ' medtre' : '') + '"><span class="srn">' + ik(ikon) + '<span><b>' + E(x.name) + '</b><small>' + t(x.ok ? DOR[x.state] : 'Uten kontakt') + '</small></span></span>' + k + '</div>';
  }
  // Maskinene står sammen med dørene på romsiden, øverst
  function medMaskiner(r) { var n = {}, k; for (k in r) { n[k] = r[k]; } n.doors = (r.machines || []).concat(r.doors); return n; }
  function maskinrad(x) { return '<div class="sr srmask ' + x.state + '">' + MASKIN.tegn(x, 70) + '<span class="srn"><span><b>' + E(x.name) + '</b><small>' + t(MASKIN.lang(x, T.kl)) + '</small></span></span>' + (x.state === 'ferdig' ? knapp(MASKIN.egen('Maskinen er tømt', 'Tømt'), 'tomt', x.id, 'sterk') : '') + '</div>'; }
  function maskinmerke(r, h, k) { var x = MASKIN.viktigst(r); return x ? '<span class="mmerke ' + (k || '') + ' ' + x.state + '">' + MASKIN.tegn(x, h) + '<i>' + t(MASKIN.kort(x)) + '</i></span>' : ''; }
  // Vaskerommet får de maskinene som faktisk står der
  function mobler(r) {
    var s = slag(r), l = (r.machines || []).slice(0, 2);
    if (s !== 'vask' || !l.length) { return MOBLER[s][1]; }
    return l.map(function (x, i) { return '<g transform="translate(' + (l.length > 1 ? 14 + i * 64 : 12) + ' 0)">' + MASKIN.del(x) + (x.state === 'ferdig' ? MASKIN.hake(47, -57, .8) : '') + '</g>'; }).join('') + (l.length > 1 ? '' : '<path d="M84 -32h50l-6 32H90z" fill="#e0a13a"/><path d="M88 -34q20 -16 42 0z" fill="#fff"/>');
  }
  var RAD = { lights: lysrad, heat: varmerad, media: musikkrad, doors: dorrad };

  // ---------- Huset ----------
  function natt() { var n = T.naa(); return D.himmel(n.getHours() + n.getMinutes() / 60); }
  var GLO = '<radialGradient id="gl"><stop offset="0" stop-color="#fff2b0" stop-opacity=".95"/><stop offset=".35" stop-color="#ffe08a" stop-opacity=".45"/><stop offset="1" stop-color="#ffe08a" stop-opacity="0"/></radialGradient>';
  function himmel(w, H, g, sol) {
    var n = T.naa(), k = n.getHours() + n.getMinutes() / 60, q = natt(), m = q[2], f = D.bakke(n).map(function (c) { return bland(c, '#14213a', m * .62); }), dag = k > 6 && k < 20.5, i, o;
    o = '<defs><linearGradient id="hi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + q[0] + '"/><stop offset=".8" stop-color="' + q[1] + '"/></linearGradient>' + GLO + '</defs><rect width="' + w + '" height="' + H + '" fill="url(#hi)"/>';
    if (m > .55) { for (i = 0; i < 46; i += 1) { o += '<circle cx="' + (i * 197 + 31) % w + '" cy="' + (i * 83 + 17) % (g * .5) + '" r="' + (1 + i % 3 * .6) + '" fill="#fff" opacity="' + (.35 + i % 4 * .16) + '"/>'; } }
    o += dag ? '<circle cx="' + sol[0] + '" cy="' + sol[1] + '" r="' + (M() ? 40 : 56) + '" fill="#fff3b8" opacity=".4"/><circle cx="' + sol[0] + '" cy="' + sol[1] + '" r="' + (M() ? 26 : 36) + '" fill="#ffd44f"/>' : '<circle cx="' + sol[0] + '" cy="' + sol[1] + '" r="26" fill="#f4efda"/><circle cx="' + (sol[0] + 11) + '" cy="' + (sol[1] - 7) + '" r="22" fill="' + bland(q[0], q[1], Math.min(1, sol[1] / H)) + '"/>';
    [[.1, 150, 210], [.42, 190, 250], [.93, 175, 240]].forEach(function (x) { var X = w * x[0], y = g - x[1] * (M() ? .72 : 1) - 30, b = x[2]; o += '<path d="M' + (X - b) + ' ' + g + 'L' + X + ' ' + y + 'L' + (X + b) + ' ' + g + 'z" fill="' + bland('#9db9cf', '#1f2d5a', m * .8) + '"/><path d="M' + X + ' ' + y + 'l' + b * .23 + ' ' + (g - y) * .23 + 'l-' + b * .1 + ' -6l-' + b * .09 + ' 16l-' + b * .1 + ' -14l-' + b * .1 + ' 8z" fill="' + bland('#ffffff', '#8b9ac8', m * .7) + '"/>'; });
    o += '<path d="M0 ' + (g - 58) + 'C' + w * .2 + ' ' + (g - 110) + ' ' + w * .36 + ' ' + (g - 20) + ' ' + w * .56 + ' ' + (g - 60) + 'S' + w * .85 + ' ' + (g - 108) + ' ' + w + ' ' + (g - 62) + 'V' + H + 'H0z" fill="' + f[0] + '"/><path d="M0 ' + (g - 14) + 'C' + w * .25 + ' ' + (g - 40) + ' ' + w * .5 + ' ' + (g + 6) + ' ' + w * .75 + ' ' + (g - 18) + 'S' + w * .95 + ' ' + (g - 30) + ' ' + w + ' ' + (g - 16) + 'V' + H + 'H0z" fill="' + f[1] + '"/><rect y="' + (g + 10) + '" width="' + w + '" height="' + (H - g) + '" fill="' + f[2] + '"/>';
    return { s: o, m: m, bakke: f[2], lauv: f[3] };
  }
  function gran(X, Y, k, m) { return '<g transform="translate(' + X + ' ' + Y + ') scale(' + k + ')"><rect x="-5" y="-20" width="10" height="24" fill="' + bland('#6b4b3a', '#1c2340', m * .6) + '"/><path d="M0 -104L26 -58H-26zM0 -80L34 -34H-34zM0 -56L40 -12H-40z" fill="' + bland(D.vinter(T.naa()) ? '#5f8d7c' : '#2f7a58', '#14213a', m * .6) + '"/></g>'; }
  function tre(X, Y, k, B) {
    if (D.vinter(T.naa())) { return '<g transform="translate(' + X + ' ' + Y + ') scale(' + k + ')" stroke="' + bland('#7a5a44', '#1c2340', B.m * .6) + '" fill="none" stroke-linecap="round"><path d="M0 2V-46" stroke-width="8"/><path d="M0 -26L-20 -52M0 -34L20 -62M0 -44L-10 -78M0 -44L9 -84" stroke-width="4.500"/></g>'; }
    return '<g transform="translate(' + X + ' ' + Y + ') scale(' + k + ')"><rect x="-5" y="-40" width="10" height="44" fill="' + bland('#6b4b3a', '#1c2340', B.m * .6) + '"/><ellipse cx="0" cy="-66" rx="32" ry="40" fill="' + B.lauv + '"/></g>';
  }
  function tak(x, y, B, H, m) {
    var hv = bland('#fffaf0', '#a9a7c4', m * .6), s = Math.min(36, B * .16);
    return '<rect x="' + (x + B * .72) + '" y="' + (y - H - 24) + '" width="' + Math.min(26, B * .12) + '" height="46" fill="' + bland('#8c5a4c', '#2a2038', m * .6) + '"/><path d="M' + (x - 18) + ' ' + (y + 4) + 'L' + (x + s) + ' ' + (y - H) + 'H' + (x + B - s) + 'L' + (x + B + 18) + ' ' + (y + 4) + 'z" fill="' + (D.vinter(T.naa()) ? bland('#ffffff', '#8b9ac8', m * .6) : bland('#3d4753', '#161a33', m * .6)) + '"/><rect x="' + (x - 13) + '" y="' + y + '" width="' + (B + 26) + '" height="8" rx="3" fill="' + hv + '"/>';
  }
  function vegg(m) { return bland('#cf4631', '#4a1f3a', m * .55); }
  function familiehus(x, y, B, H, th, m) {
    var o = tak(x, y, B, th, m) + '<rect x="' + x + '" y="' + (y + 6) + '" width="' + B + '" height="' + (H - 6) + '" fill="' + vegg(m) + '"/>', folk = T.st().people.slice(0, 8), rader = Math.max(2, Math.ceil(folk.length / 2)), hv = bland('#fffaf0', '#a9a7c4', m * .6), i, rh = (H - 12) / rader, vh = rh * .66, vw = Math.min(B * .3, vh * 1.5), dw = B * .14, dh = Math.min(H * .36, 118), mid = x + B / 2;
    for (i = x + 13; i < x + B; i += 13) { o += '<path d="M' + i + ' ' + (y + 8) + 'V' + (y + H) + '" stroke="#000" opacity=".07" stroke-width="2"/>'; }
    folk.forEach(function (p, j) {
      var X = j % 2 ? x + B - vw - B * .06 : x + B * .06, Y = y + 12 + rh * .13 + Math.floor(j / 2) * rh;
      o += '<rect x="' + (X - 5) + '" y="' + (Y - 5) + '" width="' + (vw + 10) + '" height="' + (vh + 10) + '" rx="4" fill="' + hv + '"/><rect x="' + X + '" y="' + Y + '" width="' + vw + '" height="' + vh + '" fill="#ffe08a"/><clipPath id="vf' + j + '"><rect x="' + X + '" y="' + Y + '" width="' + vw + '" height="' + vh + '"/></clipPath><g clip-path="url(#vf' + j + ')"><circle cx="' + (X + vw / 2) + '" cy="' + (Y + vh + 12) + '" r="' + vh * .47 + '" fill="' + E(p.color) + '"/><g transform="translate(' + (X + vw / 2 - vh * .43) + ' ' + (Y + 5) + ') scale(' + vh * .0086 + ')">' + T.dyr(p) + '</g></g>';
    });
    return o + '<rect x="' + (mid - dw / 2 - 5) + '" y="' + (y + H - dh - 5) + '" width="' + (dw + 10) + '" height="' + (dh + 5) + '" fill="' + hv + '"/><rect x="' + (mid - dw / 2) + '" y="' + (y + H - dh) + '" width="' + dw + '" height="' + dh + '" fill="' + bland('#2f6f73', '#15304a', m * .5) + '"/><circle cx="' + (mid + dw / 2 - 8) + '" cy="' + (y + H - dh / 2) + '" r="3.500" fill="#ffd44f"/>';
  }
  // Møblene står på gulvet (y = 0), 150 brede
  var MOBLER = {
    stue: ['#f2dcae', '<rect x="10" y="-40" width="104" height="26" rx="10" fill="#c6533c"/><rect x="4" y="-28" width="116" height="20" rx="8" fill="#d8674d"/><path d="M14 -8v8M110 -8v8" stroke="#5a3a30" stroke-width="5"/><rect x="60" y="-38" width="22" height="18" rx="4" fill="#ffd16b" transform="rotate(10 70 -30)"/><path d="M136 -24c-12-6-14-22-10-32 10 6 12 18 10 32zM136 -24c10-8 16-20 14-32-12 4-16 18-14 32z" fill="#4f9a63"/><path d="M126 -24h20l-3 24h-14z" fill="#e9e1d2"/>'],
    kjokken: ['#d5e6cf', '<rect x="4" y="-86" width="34" height="86" rx="4" fill="#e8eef0"/><path d="M4 -50h34M32 -72v14M32 -42v16" stroke="#93a6ac" stroke-width="3"/><rect x="42" y="-38" width="104" height="38" fill="#3f8a86"/><rect x="40" y="-44" width="108" height="8" rx="2" fill="#f3e7cf"/><path d="M76 -36v36M110 -36v36" stroke="#2f6c69" stroke-width="2"/><path d="M88 -56h28v12H88z" fill="#c8482f"/><path d="M84 -54h36" stroke="#8c2f20" stroke-width="4" stroke-linecap="round"/><path d="M60 -44v-10a5 5 0 0 1 10 0" fill="none" stroke="#8fa5ab" stroke-width="4"/>'],
    gang: ['#f0d2b4', '<rect x="56" y="-84" width="46" height="84" fill="#f6efe0"/><rect x="61" y="-79" width="36" height="79" fill="#2f6f73"/><circle cx="90" cy="-38" r="3" fill="#ffd44f"/><path d="M8 -74h38" stroke="#8a5a3a" stroke-width="5" stroke-linecap="round"/><path d="M12 -70l-6 38h20l-6-38z" fill="#3a72b8"/><path d="M36 -70l-6 30h18l-6-30z" fill="#e0a13a"/><path d="M112 0h28v-6c-8 0-10-4-14-10h-14z" fill="#6b4a3a"/>'],
    bad: ['#bfe0ea', '<rect x="46" y="-34" width="98" height="28" rx="14" fill="#fff"/><path d="M40 -34h110" stroke="#dfe9ec" stroke-width="7" stroke-linecap="round"/><path d="M60 -6v6M130 -6v6" stroke="#9fb2b8" stroke-width="6"/><g fill="#fff"><circle cx="78" cy="-42" r="8"/><circle cx="92" cy="-45" r="10"/><circle cx="106" cy="-41" r="7"/></g><path d="M12 0v-30M4 -30h18" stroke="#fff" stroke-width="8" stroke-linecap="round"/><circle cx="14" cy="-62" r="15" fill="#e6f4f8" stroke="#fff" stroke-width="4"/>'],
    seng: ['#c9d2ee', '<rect x="6" y="-52" width="10" height="52" rx="3" fill="#8a5a3a"/><rect x="12" y="-26" width="126" height="18" rx="5" fill="#f4efe6"/><rect x="50" y="-32" width="90" height="24" rx="8" fill="#6c7fc4"/><rect x="18" y="-38" width="32" height="15" rx="6" fill="#fff"/><path d="M18 -8v8M134 -8v8" stroke="#8a5a3a" stroke-width="7"/>'],
    barn: ['#cfe6d6', '<rect x="6" y="-42" width="8" height="42" rx="3" fill="#f0e6d2"/><rect x="10" y="-22" width="84" height="14" rx="4" fill="#f4efe6"/><rect x="36" y="-28" width="60" height="20" rx="7" fill="#3a9a64"/><rect x="14" y="-32" width="24" height="12" rx="5" fill="#fff"/><path d="M14 -8v8M92 -8v8" stroke="#f0e6d2" stroke-width="6"/><circle cx="118" cy="-13" r="13" fill="#fff"/><path d="M118 -20l7 5-3 8h-8l-3-8z" fill="#2b2f3a"/>'],
    barn2: ['#e2d3f0', '<rect x="6" y="-42" width="8" height="42" rx="3" fill="#f0e6d2"/><rect x="10" y="-22" width="84" height="14" rx="4" fill="#f4efe6"/><rect x="36" y="-28" width="60" height="20" rx="7" fill="#9a62cf"/><rect x="14" y="-32" width="24" height="12" rx="5" fill="#fff"/><path d="M14 -8v8M92 -8v8" stroke="#f0e6d2" stroke-width="6"/><rect x="106" y="-16" width="16" height="16" fill="#e0a13a"/><rect x="124" y="-16" width="16" height="16" fill="#3a72b8"/><rect x="115" y="-32" width="16" height="16" fill="#d6432f"/>'],
    kontor: ['#e6dcc4', '<rect x="14" y="-34" width="104" height="7" rx="2" fill="#8a5a3a"/><path d="M22 -27v27M110 -27v27" stroke="#8a5a3a" stroke-width="6"/><rect x="40" y="-70" width="50" height="30" rx="3" fill="#33474d"/><rect x="44" y="-66" width="42" height="22" fill="#8fd0e4"/><path d="M65 -40v6" stroke="#33474d" stroke-width="6"/><rect x="126" y="-46" width="18" height="46" fill="#d8674d"/>'],
    vask: ['#cfe3e6', '<rect x="12" y="-62" width="54" height="62" rx="5" fill="#f6fafb"/><rect x="12" y="-62" width="54" height="12" rx="5" fill="#8fa5ab"/><circle cx="39" cy="-25" r="17" fill="#8fa5ab"/><circle cx="39" cy="-25" r="12" fill="#8fd0e4"/><path d="M84 -32h50l-6 32H90z" fill="#e0a13a"/><path d="M88 -34q20 -16 42 0z" fill="#fff"/>'],
    'do': ['#d9d2e6', '<path d="M52 0l4 -16h26l6 16z" fill="#fff"/><path d="M46 -34h48q0 20 -20 20H56q-10 -4 -10 -20z" fill="#fff"/><rect x="32" y="-60" width="18" height="44" rx="4" fill="#f1f5f6"/><rect x="104" y="-46" width="26" height="16" rx="4" fill="#fff"/>'],
    garasje: ['#d8dcd6', '<path d="M12 -20c2-14 12-26 26-26h44c12 0 20 10 26 22l22 5c6 2 8 6 8 19H8c-2-8 0-16 4-20z" fill="#3a72b8"/><path d="M34 -40h20v14H24c2-6 5-11 10-14zM60 -40h20c6 0 10 6 14 14H60z" fill="#cfe9f2"/><circle cx="38" cy="-8" r="10" fill="#2b2f3a"/><circle cx="110" cy="-8" r="10" fill="#2b2f3a"/>'],
    bod: ['#e3d5bd', '<path d="M10 -58h60M10 -30h60M12 -78V0M68 -78V0" stroke="#8a5a3a" stroke-width="5"/><rect x="18" y="-76" width="20" height="16" fill="#e0a13a"/><rect x="42" y="-72" width="18" height="12" fill="#3f8a86"/><rect x="20" y="-46" width="30" height="14" fill="#c8482f"/><rect x="88" y="-34" width="44" height="34" fill="#c99a63"/><path d="M110 -34v34" stroke="#a8764a" stroke-width="5"/>'],
    annet: ['#ead9c2', '<rect x="14" y="-34" width="52" height="24" rx="8" fill="#3f8a86"/><rect x="10" y="-54" width="16" height="46" rx="8" fill="#4d9c98"/><path d="M20 -10v10M60 -10v10" stroke="#5a3a30" stroke-width="5"/><path d="M118 0v-62" stroke="#5a4a48" stroke-width="5"/><path d="M104 0h28" stroke="#5a4a48" stroke-width="6" stroke-linecap="round"/><path d="M102 -58l9 -24h14l9 24z" fill="#fff0b4"/>']
  };
  var SLAG = [['do', /toalett|\bwc\b|\bdo\b|toilet|powder/i], ['vask', /vask|laundry|utility|bryggers/i], ['bad', /\bbad|bath|dusj|shower/i], ['kjokken', /kj(ø|o)kken|k(ø|o)kken|kitchen|spis|dining/i], ['garasje', /garasje|garage|carport/i], ['bod', /bod\b|lager|kjeller|loft|k(æ|ae)lder|basement|attic|storage|cellar|server|teknisk/i], ['kontor', /kontor|office|study|arbeid|pc\b|data/i], ['gang', /gang\b|entr(e|é)|hall|trapp|trappe|stair|corridor|landing|vindfang/i], ['barn', /barn|b(ø|o)rne|\bkids?\b|child|nursery|gutte|jente|lekerom|playroom/i], ['seng', /sove|bed ?room|gjest|guest|v(æ|ae)relse/i], ['stue', /stue|living|lounge|tv|sofa|family room|peis/i]];
  function slag(r) {
    var i, barn = T.st().people.filter(function (p) { return p.kid && r.name.toLowerCase().indexOf(p.name.toLowerCase()) >= 0; })[0];
    if (barn) { return T.st().people.filter(function (p) { return p.kid; }).indexOf(barn) % 2 ? 'barn2' : 'barn'; }
    for (i = 0; i < SLAG.length; i += 1) { if (SLAG[i][1].test(r.name)) { return SLAG[i][0]; } }
    return 'annet';
  }
  function lampe(x, y, k, paa) { return '<path d="M' + x + ' ' + y + 'v' + 14 * k + '" stroke="#4a4550" stroke-width="2.500"/>' + (paa ? '<circle cx="' + x + '" cy="' + (y + 30 * k) + '" r="' + 78 * k + '" fill="url(#gl)"/>' : '') + '<path d="M' + (x - 15 * k) + ' ' + (y + 30 * k) + 'q' + 15 * k + ' -' + 32 * k + ' ' + 30 * k + ' 0z" fill="' + (paa ? '#fff3bf' : '#8b8798') + '"/>'; }
  function celle(r, x, y, w, H, navn, nr) {
    var paa = r.on > 0, q = MOBLER[slag(r)], id = 'cel' + (navn ? 'n' : 'v') + nr, k = Math.min((w - (navn ? 26 : 10)) / 152, (H - (navn ? 66 : 16)) / 88, navn ? Math.max(1.150, H / 190) : 9), st1 = Math.min(M() ? 21 : 24, (w - 64) / (r.name.length * .56)), o, i;
    o = '<clipPath id="' + id + '"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + H + '"/></clipPath><g clip-path="url(#' + id + ')"><rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + H + '" fill="' + q[0] + '"/>';
    for (i = x + 18; i < x + w; i += 24) { o += '<path d="M' + i + ' ' + y + 'v' + H + '" stroke="#fff" opacity=".28" stroke-width="5"/>'; }
    o += '<rect x="' + x + '" y="' + (y + H - 12) + '" width="' + w + '" height="12" fill="#a87650"/><g transform="translate(' + (x + w / 2 - 75 * k) + ' ' + (y + H - 11) + ') scale(' + k + ')">' + mobler(r) + '</g>';
    if (!paa) { o += '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + H + '" fill="#1d2549" opacity=".72"/>'; }
    o += lampe(x + w - (navn ? 34 : w * .3), y, navn ? 1 : .6, paa) + '</g>';
    if (navn) {
      var mx = MASKIN.viktigst(r);
      o += '<text x="' + (x + 14) + '" y="' + (y + 30) + '" font-size="' + st1.toFixed(1) + '" font-weight="600" fill="' + (paa ? '#26363b' : '#fff') + '">' + E(r.name) + '</text><text x="' + (x + 14) + '" y="' + (y + 54) + '" font-size="' + (M() ? 17 : 20) + '" font-weight="500" fill="' + (paa ? '#4a4a3c' : '#d5daf0') + '">' + romtekst(r, !mx && !M() && w > 168) + '</text>';
      if (mx) {
        var ms = M() ? 16 : 18, mt = T.t(MASKIN.kort(mx)), mi = slag(r) === 'vask' ? 0 : 22, mb = mt.length * ms * .56 + 22 + mi, mxx = x + 14 + (r.temp === null ? 0 : E(gr(r.temp)).length * (M() ? 9.500 : 11.500) + 8);
        o += '<g transform="translate(' + mxx + ' ' + (y + (M() ? 37 : 36)) + ')"><rect width="' + mb + '" height="' + (ms + 11) + '" rx="' + (ms + 11) / 2 + '" fill="' + (mx.state === 'ferdig' ? '#1d7a49' : '#1a66b5') + '"/>' + (mi ? '<g transform="translate(9 ' + (ms + 7) + ') scale(.32)">' + MASKIN.del(mx) + '</g>' : '') + '<text x="' + (mi + (mb - mi) / 2) + '" y="' + (ms + 3) + '" text-anchor="middle" font-size="' + ms + '" font-weight="600" fill="#fff">' + E(mt) + '</text></g>';
      }
      o = '<g class="trykk" role="button" tabindex="0" aria-label="' + E(r.name) + '"' + gjor('rom', r.id) + '>' + o + '</g>';
    }
    return o;
  }
  function romtekst(r, lys) { return [r.temp === null ? '' : E(gr(r.temp)), lys && r.on ? t(antall(r.on)) : ''].filter(Boolean).join(', ') || (r.temp === null && !lys && r.on ? t(antall(r.on)) : ''); }
  function snitt(x, y, B, rader, rh, th, navn, m) {
    var o = tak(x, y, B, th, m), f = navn ? 8 : 4, nr = 0;
    o += '<rect x="' + x + '" y="' + (y + 6) + '" width="' + B + '" height="' + (rader.length * rh + f + 2) + '" fill="' + vegg(m) + '"/>';
    rader.forEach(function (l, i) {
      var stue = l.length > 2, sum = l.reduce(function (a, r) { return a + (stue && slag(r) === 'stue' ? 1.350 : 1); }, 0), X = x + f, u = (B - f * (l.length + 1)) / sum;
      l.forEach(function (r) { var w = u * (stue && slag(r) === 'stue' ? 1.350 : 1); o += celle(r, X, y + f + 4 + i * rh, w, rh - f, navn, nr); nr += 1; X += w + f; });
    });
    return o;
  }
  // Etasje for etasje når alle rom har en etasje i Home Assistant. Ellers fylles huset ovenfra
  function etasjer(bredde) {
    var l = d.rooms.filter(function (r) { return !r.out; }), grupper = [], ut = [];
    if (d.floors) { l.forEach(function (r) { var g = grupper.filter(function (x) { return x.f === r.floor; })[0]; if (!g) { g = { f: r.floor, l: [] }; grupper.push(g); } g.l.push(r); }); } else { grupper = [{ l: l }]; }
    grupper.forEach(function (g) { var n = Math.ceil(g.l.length / bredde), i, a = 0, b; for (i = 0; i < n; i += 1) { b = Math.ceil((g.l.length - a) / (n - i)); ut.push(g.l.slice(a, a + b)); a += b; } });
    return ut;
  }
  function lykt(x, y, k, paa) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')">' + (paa ? '<circle cx="0" cy="-104" r="74" fill="url(#gl)"/>' : '') + '<path d="M0 0V-88" stroke="#2f3a44" stroke-width="8" stroke-linecap="round"/><path d="M-14 -90h28l5 -28h-38z" fill="' + (paa ? '#fff3bf' : '#8b8798') + '"/><path d="M-22 -118h44l-14 -14h-16z" fill="#2f3a44"/></g>'; }
  // Med eget dashbord vet ikke tavla noe om rommene. Da viser Velgeren seks tegninger som bare er pynt, og aldri status
  var SEKS = [
    '<path d="M9 17c0-3-3-4-3-8a6 6 0 0 1 12 0c0 4-3 5-3 8zM9.500 20.500h5"/>',
    '<path d="M10 14V5a2 2 0 0 1 4 0v9a4 4 0 1 1-4 0zM12 9v8"/>',
    '<path d="M9 18V6l10-2v12"/><circle cx="6.500" cy="18" r="2.500"/><circle cx="16.500" cy="16" r="2.500"/>',
    '<path d="M5.500 11h13v9h-13zM8.500 11V8a3.500 3.500 0 0 1 7 0v3M12 14.500v2"/>',
    '<path d="M13 3L6 13h5l-1 8 7-10h-5z"/>',
    '<path d="M3.500 7.500h11.500v9.500H3.500zM15 11l5.500-3v9L15 14"/>'
  ];
  function seks(f) { return SEKS.map(function (x, i) { return f(i); }).join(''); }
  function symbol(i, x, y, s, f, w) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + s / 24 + ')" fill="none" stroke="' + f + '" stroke-width="' + w + '" stroke-linecap="round" stroke-linejoin="round">' + SEKS[i] + '</g>'; }
  function egethus(x, y, B, H, th, m) {
    var kol = B < H * 1.05 ? 2 : 3, kant = Math.max(4, Math.min(7, B / 50)), b = B * (kol === 3 ? .25 : .35), v = H * (kol === 3 ? .34 : .23), st = Math.min(b, v) * .7, hv = bland('#fffdf6', '#a9a7c4', m * .6), i,
      o = tak(x, y, B, th, m) + '<rect x="' + x + '" y="' + (y + 6) + '" width="' + B + '" height="' + H + '" fill="' + bland('#2f6f73', '#1b3350', m * .6) + '"/>';
    for (i = 1; i < B / 16; i += 1) { o += '<path d="M' + (x + i * 16) + ' ' + (y + 8) + 'v' + (H - 2) + '" stroke="#000" opacity=".1" stroke-width="2"/>'; }
    return o + seks(function (j) {
      var X = x + B * (kol === 3 ? .07 + .305 * (j % 3) : .1 + .45 * (j % 2)), Y = y + 6 + H * (kol === 3 ? .1 + .46 * Math.floor(j / 3) : .075 + .305 * Math.floor(j / 2));
      return '<rect x="' + X + '" y="' + Y + '" width="' + b + '" height="' + v + '" rx="5" fill="#ffe08a" stroke="' + hv + '" stroke-width="' + kant + '"/>' + symbol(j, X + (b - st) / 2, Y + (v - st) / 2, st, '#24474a', 1.8);
    });
  }
  function nettbrett(w) {
    var C = ['#e39a12', '#d63b2f', '#8048b8', '#2b8a4b', '#1f6fb8', '#2f3e46'];
    return '<svg class="netb" width="' + Math.round(w) + '" height="' + Math.round(w * 226 / 322) + '" viewBox="0 0 322 226" aria-hidden="true"><path d="M14 16C90 10 230 12 307 15c5 60 3 140 1 196-90 6-210 4-293 1C10 150 11 70 14 16z" fill="#fff" stroke="#2f3e46" stroke-width="7" stroke-linejoin="round"/>' + seks(function (i) {
      var a = 33 + 89 * (i % 3), b = 32 + 88 * Math.floor(i / 3);
      return '<path d="M' + a + ' ' + (b + 2) + 'c25-3 52-2 77 0 2 25 1 50 0 74-26 2-51 2-76 0-2-25-2-50-1-74z" fill="' + C[i] + '" fill-opacity=".14" stroke="' + C[i] + '" stroke-width="4.500" stroke-linejoin="round"/>' + symbol(i, a + 14, b + 14, 50, C[i], 2.4);
    }) + '</svg>';
  }
  // Det gule feltet står nederst til høyre, aldri ved siden av det gule feltet til Familien
  function ruter(kol) {
    var C = ['#1f9d61', '#e4572e', '#8d4fc4', '#1f7ad6', '#e07b1a', '#ffc928'], rad = 6 / kol;
    return '<span class="seksr" aria-hidden="true">' + seks(function (i) { return '<i style="left:' + i % kol * 100 / kol + '%;top:' + Math.floor(i / kol) * 100 / rad + '%;width:' + (100 / kol + .2) + '%;height:' + (100 / rad + .2) + '%;background:' + C[i] + '"><svg viewBox="0 0 24 24">' + symbol(i, 0, 0, 24, '#16130f', 1.7) + '</svg></i>'; }) + '</span>';
  }
  function maaneseks(s) {
    var r = s < 220 ? 47 : 37, k = r * 1.08;
    return '<svg width="' + Math.round(s) + '" height="' + Math.round(s) + '" viewBox="0 0 400 400" aria-hidden="true"><circle cx="200" cy="200" r="198" fill="#1f2148"/><circle cx="200" cy="200" r="150" fill="none" stroke="#3b3f7c" stroke-width="3"/><circle cx="200" cy="200" r="64" fill="#ffe3a0"/><g fill="#efcb7c"><circle cx="182" cy="184" r="12"/><circle cx="218" cy="208" r="16"/><circle cx="190" cy="224" r="8"/></g>' + seks(function (i) {
      var a = (i * 60 - 90) * Math.PI / 180, x = 200 + 150 * Math.cos(a), y = 200 + 150 * Math.sin(a);
      return '<circle cx="' + x.toFixed(1) + '" cy="' + y.toFixed(1) + '" r="' + r + '" fill="#2d3068" stroke="#ffe3a0" stroke-width="2.500"/>' + symbol(i, (x - k / 2).toFixed(1), (y - k / 2).toFixed(1), k, '#ffe3a0', s < 220 ? 2 : 1.7);
    }) + '</svg>';
  }
  var STOPP = ['#d99a00', '#d6402c', '#8048b8', '#1c8a54', '#1f6fc9', '#12282d'];
  function stopp(i, s, sted) { return '<span class="lst" style="' + sted + ';width:' + s + 'px;height:' + s + 'px;border-color:' + STOPP[i] + ';border-width:' + Math.max(3, Math.round(s * .08)) + 'px"><svg viewBox="0 0 24 24">' + symbol(i, 0, 0, 24, '#12282d', 1.9) + '</svg></span>'; }
  function seksstopp(stor) {
    var s = Math.round(Math.min(stor ? 64 : 50, (innerWidth - 88) / 7));
    return '<div class="lvl lseks" aria-hidden="true" style="height:' + s + 'px"><s style="top:' + (s / 2 - 1) + 'px"></s>' + seks(function (i) { return stopp(i, s, 'top:0;left:' + i * 20 + '%;margin-left:-' + (i * s / 5).toFixed(1) + 'px'); }) + '</div>';
  }
  function litehus() { var l = d ? d.rooms.filter(function (r) { return !r.out; }).slice(0, 4) : [], ut = []; while (l.length) { ut.push(l.splice(0, 2)); } return ut; }

  // ---------- Kjøleskapet ----------
  var TALL = ['#d63b2f', '#1f6fb8', '#1f6fb8', '#e0980c', '#2b8a4b'];
  function mag(f) { return '<i class="mag" style="background-color:' + f + '" aria-hidden="true"></i>'; }
  function magnettall(s, k) { return '<div class="klokke ' + (k || '') + '"' + (k ? '' : ' id="klokke"') + '>' + s.split('').map(function (c, i) { return '<span class="tall' + i % 5 + (c === ':' ? ' kolon' : '') + '" style="color:' + (c === ':' ? '#26343a' : TALL[i % 5]) + '">' + E(c) + '</span>'; }).join('') + '</div>'; }
  function bryter(paa, pct, w, H) {
    var x = w * .2, y = 20, b = w * .46, k = H - 40, m = y + k / 2, o, i, n = paa ? Math.max(1, Math.round(pct / 20)) : 0;
    o = '<rect x="2" y="2" width="' + (w - 4) + '" height="' + (H - 4) + '" rx="13" fill="#fdfdf9" stroke="#d3dcd9" stroke-width="2"/><circle cx="' + w / 2 + '" cy="10" r="3" fill="#b8c4c1"/><circle cx="' + w / 2 + '" cy="' + (H - 10) + '" r="3" fill="#b8c4c1"/><rect x="' + x + '" y="' + y + '" width="' + b + '" height="' + k + '" rx="8" fill="#c4cecb"/>';
    o += paa ? '<path d="M' + (x + 4) + ' ' + (y + 9) + 'h' + (b - 8) + 'V' + m + 'h-' + (b - 8) + 'z" fill="#ffd968"/><path d="M' + (x + 4) + ' ' + m + 'h' + (b - 8) + 'v' + (k / 2 - 4) + 'h-' + (b - 8) + 'z" fill="#fff"/><path d="M' + (x + b / 2) + ' ' + (y + k * .2) + 'v' + k * .16 + '" stroke="#8a6100" stroke-width="4" stroke-linecap="round"/>' :
      '<path d="M' + (x + 4) + ' ' + (y + 4) + 'h' + (b - 8) + 'V' + m + 'h-' + (b - 8) + 'z" fill="#fff"/><path d="M' + (x + 4) + ' ' + m + 'h' + (b - 8) + 'v' + (k / 2 - 9) + 'h-' + (b - 8) + 'z" fill="#e2e8e6"/><circle cx="' + (x + b / 2) + '" cy="' + (y + k * .73) + '" r="6" fill="none" stroke="#6b7b78" stroke-width="3.500"/>';
    for (i = 0; i < 5; i += 1) { o += '<rect x="' + w * .76 + '" y="' + (y + k - 10 - i * (k - 10) / 4) + '" width="' + w * .1 + '" height="9" rx="4.500" fill="' + (i < n ? '#f0a512' : '#d5dedb') + '"/>'; }
    return svg(w, H, o);
  }
  // Bredden på tegningen. Arket følger innholdet, og blir høyst 90 % så høyt som det er bredt
  function arkbredde() {
    var w = innerWidth, k = (w - 144) * .636, teller = nedtelling() === null ? 0 : 57, tekst = (w < 960 ? 180 : 238) + teller + (eget() && eget().name.length > 20 ? 36 : 0), H = Math.min(innerHeight - 222, k * .9 + teller);  // nedtellingen og lange navn trenger plass under tegningen
    return M() ? { stor: Math.max(150, Math.min(w - 100, 300, (innerHeight - 470) * 1.42)), liten: w < 360 ? 84 : 118 } : { stor: Math.max(180, Math.min(k * .72, (H - tekst) * 1.42, 620)), liten: Math.min(230, (w - 144) * .364 - 40) };
  }
  var TEGNING = '<svg viewBox="0 0 240 150" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 138c40-6 80 4 120-1s80 3 112-1" stroke="#4c9b50" stroke-width="8"/><path d="M52 132V66l48-38 48 38v66" stroke="#c8372d" stroke-width="7"/><path d="M40 74l60-48 60 48" stroke="#33474d" stroke-width="7"/><path d="M86 132V98h26v34" stroke="#1f6fb8" stroke-width="6"/><circle cx="208" cy="32" r="14" stroke="#f0a512" stroke-width="7"/><path d="M208 58v8M182 34h-8M189 52l-6 6M227 52l6 6" stroke="#f0a512" stroke-width="6"/><g stroke="#33474d" stroke-width="5"><circle cx="172" cy="92" r="8"/><path d="M172 100v20M172 106l-12 8M172 106l12 8M172 120l-8 14M172 120l8 14"/><circle cx="204" cy="104" r="7"/><path d="M204 111v13M204 115l-9 6M204 115l9 6M204 124l-6 10M204 124l6 10"/></g></svg>';

  // Lange navn får mindre skrift, så ordene ikke deles midt i
  function passe(navn, plass, storst, k) { var l = Math.max.apply(null, navn.split(/[\s-]+/).map(function (o) { return o.length; })), s = Math.floor(plass / (l * k)); return s < storst ? ' style="font-size:' + Math.max(14, s) + 'px"' : ''; }

  // ---------- Fargene ----------
  function flatehoyde(p, over, nede) { return !p ? '0' : p >= 100 ? '100%' : 'calc(' + nede + 'px + (100% - ' + (over + nede) + 'px) * ' + p / 100 + ')'; }

  // ---------- Døgnet ----------
  var KRATER = [[-.38, -.3, .2], [.25, -.45, .13], [.38, .18, .22], [-.2, .35, .16], [.02, -.05, .1], [-.6, .12, .1], [.12, .62, .12]], maaner = 0;
  function maane(p, s) {
    var r = s / 2 - 16, id = 'mn' + maaner, f = p / 100, rx = Math.abs(1 - 2 * f) * r, kr = KRATER.map(function (c) { return '<circle cx="' + (c[0] * r).toFixed(1) + '" cy="' + (c[1] * r).toFixed(1) + '" r="' + (c[2] * r).toFixed(1) + '"/>'; }).join(''), o;
    maaner += 1;
    o = '<g transform="translate(' + s / 2 + ' ' + s / 2 + ')">' + (p ? '<circle r="' + (r + 15) + '" fill="#ffdf9a" opacity=".07"/><circle r="' + (r + 8) + '" fill="#ffdf9a" opacity=".1"/>' : '') + '<circle r="' + r + '" fill="#2a2e58"/><g fill="#343966">' + kr + '</g>';
    if (p) { o += '<clipPath id="' + id + '"><path d="M0 -' + r + 'A' + r + ' ' + r + ' 0 0 1 0 ' + r + (p >= 100 ? 'A' + r + ' ' + r + ' 0 0 1 0 -' + r : 'A' + rx + ' ' + r + ' 0 0 ' + (f < .5 ? 0 : 1) + ' 0 -' + r) + 'z"/></clipPath><g clip-path="url(#' + id + ')"><circle r="' + r + '" fill="#ffe4a3"/><g fill="#f0c978">' + kr + '</g></g>'; } else { o += '<circle r="' + (r - 1) + '" fill="none" stroke="#5a5f95" stroke-width="2"/>'; }
    return svg(s, s, o + '</g>');
  }
  function pkt(c, r, g) { var a = g * Math.PI / 180; return (c + r * Math.cos(a)).toFixed(1) + ' ' + (c + r * Math.sin(a)).toFixed(1); }
  function buevei(c, r, a, b) { return 'M' + pkt(c, r, a) + 'A' + r + ' ' + r + ' 0 ' + (b - a > 180 ? 1 : 0) + ' 1 ' + pkt(c, r, b); }
  function bue(c, r, a, b, w, f, x) { return '<path ' + (x || '') + ' d="' + buevei(c, r, a, b) + '" fill="none" stroke="' + f + '" stroke-width="' + w + '" stroke-linecap="round"/>'; }
  var RINGER = ['#ffd98a', '#f3a08f', '#8fc0f2', '#93d3a9', '#c9a9f2'];
  function ringer(l, s) {
    var c = s / 2, k = s / 600, o = '<circle cx="' + c + '" cy="' + c + '" r="' + 292 * k + '" fill="#1f2243"/>', steg = l.length > 3 ? 48 : 56, w = l.length > 3 ? 36 : 42;
    l.forEach(function (x, i) {
      var r = (262 - i * steg) * k, b = 135 + 270 * x.pct / 100, fs = Math.max(15, 23 * k), a = x.dim && b < 150 ? 135 + 38 * k / r * 57.300 : 139, far = x.on && b >= 150 ? x.dim ? b - 30 * k / r * 57.300 : 400 : 400, plass = (far - a) / 57.300 * (r - 7 * k), navn = x.name.length * fs * .56 < plass && !(x.on && x.dim && b < 150) ? x.name : '';
      o += '<g class="ring" data-ring="' + E(x.id) + '" data-r="' + r + '" data-c="' + c + '"' + gjor('veksle', x.id) + '>' + bue(c, r, 135, 405, w * k, '#30346a') + (x.on ? bue(c, r, 135, Math.max(136, b), w * k, RINGER[i], 'class="fyll"') : '') + '<path id="rt' + i + '" d="' + buevei(c, r - 7 * k, a, 404) + '" fill="none"/><text font-size="' + fs.toFixed(1) + '" font-weight="700" fill="' + (x.on ? '#1d2045' : '#c9cbea') + '"><textPath href="#rt' + i + '" xlink:href="#rt' + i + '">' + E(navn) + '</textPath></text></g>';
      if (x.dim && x.ok) { o += '<g class="hank" data-dra="ring" data-do="nivaa" data-id="' + E(x.id) + '" data-r="' + r + '" data-c="' + c + '" transform="translate(' + pkt(c, r, b) + ')"><circle r="' + Math.max(24, 34 * k) + '" fill="transparent"/><circle r="' + 27 * k + '" fill="#fff"/><circle r="' + 10 * k + '" fill="' + RINGER[i] + '"/></g>'; }
    });
    return '<svg class="rsvg" width="' + s + '" height="' + s + '" viewBox="0 0 ' + s + ' ' + s + '">' + o + '</svg>';
  }
  // Dagen til hver person som buer rundt klokka, slik forsiden i Døgnet viser den
  function dogn(s) {
    var c = s / 2, k = s / 560, st = T.st(), n = T.naa(), i = T.iso(n), folk = st.people.slice(0, 5), o = '<circle cx="' + c + '" cy="' + c + '" r="' + 215 * k + '" fill="#23264d"/>', a, l = T.avtaler(i);
    function g(tid) { return (tid - 12) * 15 - 90; }
    folk.forEach(function (p, j) {
      var r = (190 - j * 26) * k;
      o += '<circle cx="' + c + '" cy="' + c + '" r="' + r + '" fill="none" stroke="#2f3362" stroke-width="' + 19 * k + '"/>';
      l.forEach(function (e) { if (e.all_day || e.people.indexOf(p.id) < 0) { return; } var x = Math.max(0, T.time ? kltall(e.start, i) : 0), y = Math.min(24, kltall(e.end, i)); if (y > x) { o += bue(c, r, g(x), Math.max(g(x) + 1, g(y)), 19 * k, bland(p.color, '#ffffff', .25), kltall(e.end, i) < n.getHours() + n.getMinutes() / 60 ? 'opacity=".5"' : ''); } });
    });
    o += bue(c, 245 * k, g(6), g(18), 5 * k, '#ffd98a') + bue(c, 245 * k, g(18.500), g(29.500), 5 * k, '#4b5196');
    a = g(n.getHours() + n.getMinutes() / 60);
    return svg(s, s, o + '<path d="M' + pkt(c, 72 * k, a) + 'L' + pkt(c, 240 * k, a) + '" stroke="#fff" stroke-width="' + 4 * k + '" stroke-linecap="round"/><circle cx="' + pkt(c, 245 * k, a).split(' ')[0] + '" cy="' + pkt(c, 245 * k, a).split(' ')[1] + '" r="' + 10 * k + '" fill="#fff"/><circle cx="' + c + '" cy="' + c + '" r="' + 66 * k + '" fill="#23264d"/><text x="' + c + '" y="' + (c + 15 * k) + '" text-anchor="middle" font-size="' + (klokke().length > 5 ? 34 : 44) * k + '" font-weight="800" fill="#f3f1ff">' + E(klokke()) + '</text>', 'dognsvg');
  }
  function kltall(s, dag) { var x = new Date(s), y = T.iso(x); return y < dag ? 0 : y > dag ? 24 : x.getHours() + x.getMinutes() / 60; }

  // ---------- Tidslinja ----------
  function linje(id, navn, u, p, f, hoyre, dra, trykk, min, max) {
    return '<div class="lr"><button class="ln"' + trykk + '><i style="' + (p ? 'background:' + f : 'box-shadow:inset 0 0 0 3px ' + f) + '"></i><span><b' + passe(navn, M() ? 110 : 172, M() ? 17 : 23, .57) + '>' + E(navn) + '</b><small>' + u + '</small></span></button><div class="lsp"' + (dra ? ' data-dra="h" data-do="' + dra + '" data-id="' + E(id) + '" role="slider" aria-label="' + E(navn) + '"' + (min === undefined ? '' : ' data-min="' + min + '" data-max="' + max + '"') : '') + '><s></s><i style="width:' + p + '%;background:' + f + '"></i>' + (dra ? '<b style="left:' + p + '%;border-color:' + f + '"></b>' : '') + '</div><div class="lh1">' + hoyre + '</div></div>';
  }
  function skala() { return '<div class="lr lsk"><div class="ln"></div><div class="lsp">' + (M() ? ['Av', '50', '100 %'] : ['Av', '25', '50', '75', '100 %']).map(function (x, i, l) { return '<span style="left:' + i * 100 / (l.length - 1) + '%">' + t(x) + '</span>'; }).join('') + '</div><div class="lh1"></div></div>'; }
  var RUT = '<div class="lrut"><div>' + [0, 25, 50, 75, 100].map(function (x) { return '<i style="left:' + x + '%"></i>'; }).join('') + '</div></div>';
  function varmelinje(x) {
    var a = x.min, b = x.max, p = x.target === null ? 0 : Math.max(0, Math.min(100, (x.target - a) / (b - a) * 100)), n = x.now === null ? null : Math.max(4, Math.min(96, (x.now - a) / (b - a) * 100));
    return linje(x.id, x.name, t(x.ok ? GJOR[x.doing] : 'Uten kontakt'), p, '#e0980c', '<span data-tall="' + E(x.id) + '">' + E(gr(x.target)) + '</span>', x.set && x.ok ? 'grader' : '', ' disabled', a, b).replace('<s></s>', '<s></s>' + (n === null ? '' : '<u class="nal" style="left:' + n + '%"><em>' + t(gr(x.now) + ' nå') + '</em></u>')).replace('class="lr"', 'class="lr lvarme"');
  }

  // ---------- topp og faner ----------
  function topp(tilbake, tittel, a, b, av) { return '<div class="topp">' + (tilbake ? '<button class="tilb" aria-label="' + t('Tilbake') + '"' + gjor('fane', 'rom') + '>' + ik('tilbake') + '</button>' : '') + tittel + '<div class="fst"><b>' + (a || '') + '</b><span>' + (b || '') + '</span></div>' + (av || '') + '</div>'; }
  function altAv() { return knapp('Slå av alt', 'alt_av', undefined, 'avk', 'av'); }
  function romAvKnapp(r) { return r.lights.length ? knapp('Slå av lyset', 'rom_av', r.id, 'avk', 'av') : ''; }
  function kl(k) { return '<div class="klokke ' + (k || '') + '" id="klokke">' + E(klokke()) + '</div>'; }
  function lysPa() { return t(d.on ? antall(d.on) : 'Alle lys er av'); }
  function harNoe(n) { return d && d.rooms.some(function (r) { return r[n].length; }); }
  function faner() {
    return '<div class="faner sfan" role="tablist">' + FANER.filter(function (f) { return !f[2] || harNoe(f[2]); }).map(function (f) { return '<button role="tab" aria-selected="' + (fane === f[0]) + '" class="' + (fane === f[0] ? 'paa' : '') + '"' + gjor('fane', f[0]) + '>' + (D.ikoner ? ik(f[0]) : '') + '<span class="fnavn">' + t(f[1]) + '</span></button>'; }).join('') + byttKnapp() + '</div>';
  }
  function byttKnapp() { return '<button class="byttk"' + gjor('velger') + '>' + ik('bytt') + '<span class="fnavn">' + t('Bytt') + '</span></button>'; }

  // ---------- de fem utseendene ----------
  var UT = {
    huset: {
      velger: function (v) {
        var w = innerWidth, H = innerHeight, m = M(), hoy = !m && H > w, g = m ? H - 304 : H - 208, B = himmel(w, H, g, m ? [w - 72, 116] : [w * .57, 120]), k = m ? Math.min(1, w / 390) : Math.min(1.500, w / 1024), stor = m ? [216 * k, Math.min(300, g - 178), 50] : [420 * k, Math.min(330 * k, g - 215), 82], liten = m ? [110 * k, Math.min(180, g - 230), 34] : [268 * k, Math.min(224 * k, g - 260), 60], f = v.v === 'familien' ? stor : liten, s = v.v === 'familien' ? liten : stor, o = B.s, x2;
        x2 = w - s[0] - (m ? 20 : w * .085);
        if (!m) { o += gran(w * .03, g + 12, 1, B.m) + (eget() && s === stor ? '' : gran(w * .545, g + 6, 1.150, B.m) + gran(w * .59, g + 14, .85, B.m)) + tre(w * .965, g + 8, 1.100, B); }
        o += familiehus(m ? 24 : w * .08, g + 10 - f[1], f[0], f[1], f[2], B.m);
        o += eget() ? egethus(x2, g + 4 - s[1], s[0], s[1], s[2], B.m) : snitt(x2, g + 4 - s[1], s[0], litehus(), (s[1] - 4) / Math.max(1, litehus().length), s[2], false, B.m);
        return '<div class="hvelg" style="background:' + B.bakke + '">' + svg(w, H, o, 'bak') + kl('hkl') + '<div class="hkort">' + valg('familien', v, '', 'hk') + valg('styring', v, '', 'hk') + '</div></div>';
      },
      hus: function () {
        var w = innerWidth, m = M(), H0 = innerHeight - (m ? 68 : 76), rader = etasjer(m ? 2 : 4), ute = d.rooms.filter(function (r) { return r.out; })[0], th = m ? 40 : 78, over = m ? 92 : 100, nede = m ? (ute ? 78 : 30) : 44, rh = Math.max(m ? 108 : 104, Math.min(m ? 150 : 300, Math.floor((H0 - over - th - nede) / Math.max(1, rader.length)))), H = Math.max(H0, over + th + nede + rh * rader.length), g = H - (m ? nede - 4 : 40), bred = w - (m ? 28 : ute ? 234 : 64), x = m ? 14 : 32, B = himmel(w, H, g, m ? [w - 64, 112] : [w - 110, 190]), o = B.s, ux = w - 92;
        if (!m && ute) { o += gran(w - 24, g + 6, 1, B.m) + tre(w - 156, g + 10, .95, B); }
        o += snitt(x, g + 12 - rh * rader.length - 8, bred, rader, rh, th, true, B.m);
        if (ute) {
          o += '<g class="trykk" role="button" tabindex="0" aria-label="' + E(uteNavn()) + '"' + gjor('rom', ute.id) + '>' + (m ? '<rect x="0" y="' + (H - 66) + '" width="' + w + '" height="66" fill="transparent"/>' + lykt(44, H - 8, .4, ute.on) + '<text x="78" y="' + (H - 34) + '" font-size="21" font-weight="600" fill="#fff">' + E(uteNavn()) + '</text><text x="78" y="' + (H - 12) + '" font-size="17" font-weight="500" fill="#fff">' + romtekst(ute, true) + '</text>' :
            lykt(ux, g + 16, 1.350, ute.on) + '<rect x="' + (ux - 74) + '" y="' + (g - 264) + '" width="148" height="68" rx="22" fill="#fffcf5"/><text x="' + ux + '" y="' + (g - 235) + '" text-anchor="middle" font-size="24" font-weight="600" fill="#26363b">' + E(uteNavn()) + '</text><text x="' + ux + '" y="' + (g - 210) + '" text-anchor="middle" font-size="19" font-weight="500" fill="#26363b">' + romtekst(ute, true) + '</text>') + '</g>';
        }
        return '<div class="hscene" style="background:' + B.bakke + '">' + svg(w, H, o) + '<div class="htopp">' + kl() + altAv() + '</div></div>';
      },
      rom: function (r) {
        var w = innerWidth, m = M(), q = MOBLER[r.out ? 'annet' : slag(r)], b = m ? 580 : 1024, H = m ? 236 : Math.max(248, Math.min(Math.round(innerHeight * .4), Math.round(w * .242))), vh = H * b / w, paa = r.on > 0, n = natt(), o = '', i, x, topp0 = 280 - vh;
        if (r.out) {
          var B = himmel(b, vh, vh - 26, [b * .8, m ? 150 : 70]);
          o = '<g transform="translate(0 ' + topp0 + ')">' + B.s + gran(b * .42, vh - 14, 1, B.m) + tre(b * .52, vh - 12, 1.100, B) + lykt(b * .68, vh - 8, 1.150, paa) + gran(b * .92, vh - 10, 1.200, B.m) + '</g>';
        } else {
          for (i = 10; i < b; i += 34) { o += '<path d="M' + i + ' ' + topp0 + 'v400" stroke="#fff" opacity=".3" stroke-width="7"/>'; }
          o += '<rect x="0" y="250" width="' + b + '" height="40" fill="#a87650"/>';
          var x0 = m ? 24 : 440;  // vinduet, møblene, og ei hylle når det er plass
          o += '<rect x="' + x0 + '" y="66" width="150" height="104" fill="#fffaf0"/><rect x="' + (x0 + 8) + '" y="74" width="64" height="88" fill="url(#hi)"/><rect x="' + (x0 + 78) + '" y="74" width="64" height="88" fill="url(#hi)"/><path d="M' + (x0 + 8) + ' 162v-22l28-26 36 34v14zM' + (x0 + 78) + ' 162v-14l30-30 34 30v14z" fill="' + bland('#9db9cf', '#1f2d5a', n[2] * .8) + '"/><rect x="' + (x0 - 6) + '" y="168" width="162" height="8" rx="3" fill="#e5d8bd"/>';
          o += '<ellipse cx="' + (x0 + 330) + '" cy="266" rx="220" ry="8" fill="#d9b48c"/><g transform="translate(' + (x0 + 190) + ' 262) scale(1.800)">' + mobler(r) + '</g>';
          if (r.heat.length) { o += '<rect x="' + (x0 + 196) + '" y="52" width="132" height="38" rx="9" fill="#fff"/><path d="M' + (x0 + 208) + ' 80h108" stroke="#c9d3d6" stroke-width="5" stroke-linecap="round"/>' + (r.heat.some(function (x) { return x.doing === 'varmer'; }) ? '<g stroke="#e8894a" stroke-width="4" fill="none" stroke-linecap="round" opacity=".85"><path d="M' + (x0 + 230) + ' 100q7 6 0 12t0 12M' + (x0 + 262) + ' 100q7 6 0 12t0 12M' + (x0 + 294) + ' 100q7 6 0 12t0 12"/></g>' : ''); }
          x = x0 + 400;
          o += '<rect x="' + x + '" y="128" width="' + (m ? 130 : 150) + '" height="8" rx="2" fill="#8a5a3a"/><path d="M' + (x + 10) + ' 128v-36h11v36M' + (x + 24) + ' 128v-42h13v42M' + (x + 40) + ' 128v-32h9v32" fill="#c8482f"/><path d="M' + (x + 52) + ' 128v-38h10v38" fill="#3a72b8"/><path d="M' + (x + 84) + ' 128h26l-4-18h-18z" fill="#fffaf0"/><path d="M' + (x + 97) + ' 110c-11-4-13-16-9-23 9 4 10 14 9 23zM' + (x + 97) + ' 110c9-5 13-14 12-21-10 2-13 12-12 21z" fill="#4f9a63"/>';
          if (!paa) { o += '<rect y="' + topp0 + '" width="' + b + '" height="400" fill="#1d2549" opacity=".6"/>'; }
          o += lampe(m ? 500 : 384, topp0, m ? 1.500 : 1.800, paa) + (paa ? '<circle cx="' + (x0 + 330) + '" cy="130" r="150" fill="url(#gl)" opacity=".35"/>' : '');
        }
        o = '<svg width="' + w + '" height="' + H + '" viewBox="0 ' + topp0 + ' ' + b + ' ' + vh + '" preserveAspectRatio="xMidYMax slice"><defs><linearGradient id="hi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + n[0] + '"/><stop offset="1" stop-color="' + n[1] + '"/></linearGradient>' + GLO + '</defs><rect y="' + topp0 + '" width="' + b + '" height="400" fill="' + q[0] + '"/>' + o + '</svg>';
        var hoyre = r.heat.map(function (x) { return '<section class="lapp varm">' + varmerad(x) + '</section>'; }).concat(r.media.length ? ['<section class="lapp"><h2>' + t('Musikk') + '</h2>' + r.media.map(musikkrad).join('') + '</section>'] : []).concat(r.doors.length ? ['<section class="lapp dorl">' + r.doors.map(dorrad).join('') + '</section>'] : []).join('');
        return '<div class="hill">' + o + '<div class="romtopp' + (r.out ? ' lappen' : paa ? '' : ' morkt') + '"><button class="tilb" aria-label="' + t('Tilbake') + '"' + gjor('fane', 'rom') + '>' + ik('tilbake') + '</button><div><h1>' + E(navnPaa(r)) + '</h1><span>' + under(r).join(', ') + '</span></div></div></div><div class="lapper hl">' +
          (r.lights.length ? '<section class="lapp bred"><div class="lh"><h2>' + t('Lys') + '</h2><button class="av2"' + gjor('rom_av', r.id) + '>' + t('Slå av alle') + '</button></div>' + r.lights.map(lysrad).join('') + '</section>' : '') + (hoyre ? '<div class="hkol">' + hoyre + '</div>' : '') + '</div>';
      },
      kort: function (navn, inn) { return '<section class="lapp samlet"><h2>' + navn + '</h2>' + inn + '</section>'; }
    },
    kjoleskapet: {
      velger: function (v) {
        var m = M(), n = T.naa(), st = v.v === 'styring', a = arkbredde(), z = m ? 1 : Math.max(.92, a.stor / 403), s = T.st().show && d ? [d.on > 0, d.on ? snittPct() : 0] : [false, 0];
        return '<div class="kjol kvelg"><div class="frys">' + magnettall(klokke()) + '<div class="papir kdato"><b>' + t(T.stor(T.DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + T.MND[n.getMonth()]) + '</b><span>' + t(v.hilsen) + '</span></div><i class="haandtak"></i></div><div class="dor"><i class="haandtak"></i>' +
          valg('familien', v, mag('#d63b2f') + '<span class="kteg"' + (st || m ? '' : ' style="width:' + Math.round(Math.max(380, a.stor)) + 'px"') + '>' + TEGNING + '</span>', 'papir ' + (st ? 'gul ' : 'ark1 ') + 'kv') + valg('styring', v, mag('#1f6fb8') + '<span class="kbr">' + (eget() ? nettbrett(st ? a.stor : a.liten) : bryter(s[0], s[1], m ? (st ? 116 : 92) : st ? Math.round(176 * z) : 132, m ? (st ? 142 : 112) : st ? Math.round(218 * z) : 164)) + '</span>', 'papir ' + (st ? 'ark1 ' : 'gul ') + 'kv') + '</div></div>';
      },
      hus: function () {
        var n = d.rooms.length, kol = M() ? 2 : innerWidth < 961 ? 3 : 4, rader = Math.ceil(n / kol), plass = (innerHeight - (M() ? 200 : 250)) / rader - 50, H = Math.max(96, Math.min(190, plass)), w = Math.round(Math.min(120, H * .68 + 4));
        return '<div class="frys">' + magnettall(klokke()) + '<div class="papir kdato"><b>' + lysPa() + '</b><span>' + inne() + '</span></div><button class="papir gul kav"' + gjor('alt_av') + '>' + mag('#d63b2f') + t('Slå av alt') + '</button><i class="haandtak"></i></div><div class="dor"><i class="haandtak"></i><div class="kgrid">' +
          d.rooms.map(function (r, i) { var navn = navnPaa(r), vri = 'rotate(' + [-1.500, 1, -.8, 1.400, 1.200, -1.200, 1, -1][i % 8] + 'deg)'; return '<div class="krm" style="width:' + 100 / kol + '%">' + (MASKIN.viktigst(r) ? '<span class="kbox med">' : '') + '<button class="kpl' + (r.lights.length ? '' : ' uten') + '" aria-label="' + E(navn) + '" aria-pressed="' + (r.on > 0) + '"' + (r.lights.length ? gjor(r.on ? 'rom_av' : 'rom_pa', r.id) : gjor('rom', r.id)) + '>' + bryter(r.on > 0, r.pct, w, H) + '</button>' + maskinmerke(r, M() ? 50 : 72, 'kmask') + (MASKIN.viktigst(r) ? '</span>' : '') + '<button class="papir teip" style="-webkit-transform:' + vri + ';transform:' + vri + '"' + gjor('rom', r.id) + '><b' + passe(navn, (innerWidth - (M() ? 46 : 100)) / kol - (M() ? 66 : 80), M() ? 22 : 28, .47) + '>' + E(navn) + '</b><em>' + E(gr(r.temp, false)) + '</em>' + ik('tilbake') + '</button></div>'; }).join('') + '</div></div>';
      },
      rom: function (r) {
        var navn = navnPaa(r), u = under(r), hoyre;
        hoyre = r.heat.map(function (x) { return '<section class="papir kvarm">' + mag('#1f6fb8') + varmerad(x) + '</section>'; }).concat(r.media.map(function (x) { return '<section class="papir gul kmus">' + mag('#2b8a4b') + musikkrad(x) + '</section>'; })).concat(r.doors.map(function (x) { return '<section class="papir kdor">' + dorrad(x) + '</section>'; })).join('');
        return '<div class="frys"><button class="papir ktil" aria-label="' + t('Tilbake') + '"' + gjor('fane', 'rom') + '>' + ik('tilbake') + '</button><h1 class="kst' + (navn.length > (M() ? 6 : 8) ? ' lang' : '') + '" aria-label="' + E(navn) + '">' + navn.split(' ').map(function (o) { return '<span class="kord">' + o.split('').map(function (c, i) { var a = 'rotate(' + [-6, 4, -3, 5][i % 4] + 'deg)'; return '<span style="color:' + TALL[[0, 1, 3, 4][i % 4]] + ';-webkit-transform:' + a + ';transform:' + a + '">' + E(c) + '</span>'; }).join('') + '</span>'; }).join('') + '</h1>' + (u.length ? '<div class="papir kdato"><b>' + u[0] + '</b><span>' + (u[1] || '') + '</span></div>' : '') + '<i class="haandtak"></i></div><div class="dor"><i class="haandtak"></i>' +
          (r.lights.length ? '<section class="papir ark1 klys">' + mag('#d63b2f') + '<div class="ktopp"><h2>' + t('Lys') + '</h2><button class="kavl"' + gjor('rom_av', r.id) + '>' + t('Slå av alle') + '</button></div>' + r.lights.map(lysrad).join('') + '</section>' : '') + (hoyre ? '<div class="kho">' + hoyre + '</div>' : '') + '</div>';
      },
      kort: function (navn, inn, i) { return '<section class="papir samlet' + (i % 3 === 1 ? ' gul' : '') + '">' + mag(TALL[[0, 1, 4, 3][i % 4]]) + '<h2>' + navn + '</h2>' + inn + '</section>'; }
    },
    fargene: {
      velger: function (v) {
        var s = d ? d.rooms.filter(function (r) { return r.lights.length; }).slice(0, 5) : [];
        var folk = T.st().people.slice(0, M() ? 5 : 6), st = v.v === 'familien', hd = Math.max(20, Math.min(M() ? st ? 62 : 44 : st ? 112 : 70, Math.floor((M() ? innerWidth - 40 : innerWidth * (st ? 1.75 : 1) / 2.75 - 68) / folk.length) - (M() ? 8 : 12)));  // alle hodene på én rad
        return '<div class="fvelg">' + valg('familien', v, kl() + '<span class="fhoder">' + folk.map(function (p) { return '<i style="width:' + hd + 'px;height:' + hd + 'px;background:' + E(p.color) + '"><svg viewBox="-10 -10 120 120">' + T.dyr(p) + '</svg></i>'; }).join('') + '</span>', 'fv') +
          valg('styring', v, '<span class="fvinn">' + (eget() ? '<span class="fstr">' + ruter(3) + '</span>' : '<span class="fstr">' + s.map(function (r, i) { var f = PALETT[(i + 1) % 8]; return '<i style="background:' + bland(f, '#16130f', .72) + '"><u style="height:' + r.pct + '%;background:' + f + '"></u></i>'; }).join('') + '</span>'), 'fv', '</span>') + '</div>';
      },
      hus: function () {
        var kol = M() ? 2 : 4, rader = Math.ceil(d.rooms.length / kol);
        return topp(false, kl(), lysPa(), inne(), altAv()) + '<div class="fgrid" style="grid-template-rows:repeat(' + rader + ',minmax(' + (M() ? 124 : 150) + 'px,1fr))">' + d.rooms.map(function (r, i) {
          var f = PALETT[i % 8], navn = navnPaa(r); return '<button class="ff"' + gjor('rom', r.id) + ' style="background:' + bland(f, '#16130f', r.on ? .42 : .84) + '"><u style="height:' + flatehoyde(r.pct, M() ? 74 : 92, 54) + ';background:' + f + '"></u><b' + passe(navn, innerWidth / kol - 42, M() ? 30 : 40, .5) + '>' + E(navn) + '</b><span>' + E(gr(r.temp)) + '</span><em>' + (r.lights.length ? t(r.on ? antall(r.on) : 'Av') : '') + '</em>' + maskinmerke(r, M() ? 44 : 66, 'fmask') + '</button>'; }).join('') + '</div>';
      },
      rom: function (r) {
        var F = ['#d6432f', '#1f78d1', '#1d8a54', '#8b4fc4', '#b0541a', '#0d7f86', '#b8356f', '#4355c4'], n = r.lights.length + r.heat.length, kol = M() ? Math.min(2, n) : Math.min(n > 8 ? 5 : 4, n, Math.floor(innerWidth / 190)), u = under(r);
        return topp(true, '<h1 class="tittel"' + (M() ? passe(navnPaa(r).replace(/ /g, '.'), innerWidth - 235, 38, .56) : '') + '>' + E(navnPaa(r)) + '</h1>', u[0], u[1], romAvKnapp(r)) + (n ? '<div class="fkol">' + r.lights.map(function (x, i) {
          var f = F[i % 8], p = x.ok ? x.pct : 0;
          return '<div class="ff fl' + (x.ok ? '' : ' dod') + '" style="width:' + 100 / kol + '%;background:' + bland(f, '#16130f', x.on ? .42 : .8) + '"><u data-fyll style="height:' + flatehoyde(p, M() ? 56 : 72, M() ? 78 : 92) + ';background:' + f + '"></u><button class="fhele" role="switch" aria-checked="' + x.on + '" aria-label="' + E(x.name) + '"' + gjor('veksle', x.id) + '></button><b' + passe(x.name, innerWidth / kol - 42, M() ? 26 : 34, .56) + '>' + E(x.name) + '</b><em data-tall="' + E(x.id) + '"' + (x.ok ? '' : ' class="liten"') + '>' + E(lysTekst(x)) + '</em>' + (x.dim && x.ok ? '<div class="fdra" data-dra="v" data-do="nivaa" data-id="' + E(x.id) + '" data-over="' + (M() ? 56 : 72) + '" data-nede="' + (M() ? 78 : 92) + '" role="slider" aria-label="' + E(x.name) + '" aria-valuenow="' + x.pct + '" style="bottom:' + (p ? flatehoyde(p, M() ? 56 : 72, M() ? 78 : 92).replace('100%', x.pct >= 100 ? 'calc(100% - 56px)' : '100%') : '0') + '"><s></s></div>' : '') + '</div>'; }).join('') +
          r.heat.map(function (x) { return '<div class="ff fvarm" style="width:' + 100 / kol + '%"><b' + passe(x.name, innerWidth / kol - 42, M() ? 26 : 34, .56) + '>' + E(x.name) + '</b><span>' + varmetekst(x) + '</span><em data-tall="' + E(x.id) + '">' + E(gr(x.target)) + '</em>' + pm(x) + '</div>'; }).join('') + '</div>' : '') + (r.media.length || r.doors.length ? '<div class="fbunn">' + r.media.map(musikkrad).join('') + r.doors.map(dorrad).join('') + '</div>' : '');
      },
      kort: function (navn, inn, i) { return '<section class="samlet fk" style="background:' + PALETT[i % 8] + '"><h2>' + navn + '</h2>' + inn + '</section>'; }
    },
    dognet: {
      velger: function (v) {
        var fam = v.v === 'familien', H = innerHeight, w = innerWidth, S = M() ? Math.min(w - 60, H * .37) : Math.min(560, w * .56, H - 200), L = M() ? Math.min(150, H * .19) : Math.min(270, w * .27);
        return '<div class="dognetv">' + valg('familien', v, dogn(fam ? S : L + 20), 'dv') + valg('styring', v, eget() ? maaneseks(fam ? L : M() ? S * .95 : Math.min(600, w * .5, H * .56)) : maane(d && d.on ? snittPct() : 0, fam ? L : S * .86), 'dv') + '</div>';
      },
      hus: function () {
        var n = d.rooms.length, kol = M() ? 2 : 4, rader = Math.ceil(n / kol), s = Math.round(Math.max(112, Math.min(220, innerWidth / kol - 24, (innerHeight - (M() ? 150 : 180)) / rader - 60)));
        return topp(false, kl(), lysPa(), inne(), altAv()) + '<div class="dgrid">' + d.rooms.map(function (r) { var navn = navnPaa(r); return '<button class="dm"' + gjor('rom', r.id) + '>' + '<span class="dmm">' + maane(r.pct, s) + maskinmerke(r, M() ? 42 : 58, 'dmask') + '</span><b' + passe(navn, innerWidth / kol - 24, M() ? 21 : 26, .6) + '>' + E(navn) + '</b><span>' + romtekst(r, true) + '</span></button>'; }).join('') + '</div>';
      },
      rom: function (r) {
        var m = M(), s = m ? Math.min(340, innerWidth - 40) : Math.round(Math.min(600, innerWidth * .58, innerHeight - 110)), paaring = r.lights.filter(function (x) { return x.ok; }).slice(0, 4), u = under(r);
        return '<div class="dsk" style="' + (m ? '' : 'width:' + (s + 30) + 'px') + '">' + (paaring.length ? ringer(paaring, s) : maane(0, s)) + '<div class="dmidt"><h1' + (r.name.length > (paaring.length > 3 ? 6 : 9) ? ' class="lang"' : '') + '>' + E(navnPaa(r)) + '</h1><span>' + (u[0] || '') + '</span></div></div><div class="dved"><div class="drtopp"><button class="tilb" aria-label="' + t('Tilbake') + '"' + gjor('fane', 'rom') + '>' + ik('tilbake') + '</button>' + romAvKnapp(r) + '</div>' +
          r.lights.map(function (x) { var i = paaring.indexOf(x); return i < 0 ? lysrad(x) : '<button class="dl"' + gjor('veksle', x.id) + '><i style="' + (x.on ? 'background:' + RINGER[i] : 'box-shadow:inset 0 0 0 3px ' + RINGER[i]) + '"></i><b>' + E(x.name) + '</b><span data-tall="' + E(x.id) + '">' + E(lysTekst(x)) + '</span></button>'; }).join('') +
          r.heat.map(function (x) { return '<div class="dk">' + varmerad(x) + '</div>'; }).join('') + r.media.map(function (x) { return '<div class="dk">' + musikkrad(x) + '</div>'; }).join('') + r.doors.map(function (x) { return '<div class="dk">' + dorrad(x) + '</div>'; }).join('') + '</div>';
      },
      kort: function (navn, inn) { return '<section class="samlet dk"><h2>' + navn + '</h2>' + inn + '</section>'; }
    },
    linja: {
      velger: function (v) {
        var n = T.naa(), i = T.iso(n), l = T.videre(i, true).filter(function (e) { return !e.all_day; }), nu = n.getHours() + n.getMinutes() / 60, a = Math.min(nu - .5, 20), b = Math.max(24, a + 4), forst = l.filter(function (e) { return Date.parse(e.start) > n; })[0], p = d && d.on ? snittPct() : 0;
        function X(k) { return Math.max(0, Math.min(100, (k - a) / (b - a) * 100)); }
        return '<div class="lvelg"><div class="topp">' + kl() + '<div class="fst"><b>' + t(v.hilsen) + '</b><span>' + t(T.stor(T.DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + T.MND[n.getMonth()]) + '</span></div></div>' +
          valg('familien', v, '', 'lv', '<div class="lvl"><s></s>' + l.slice(0, 3).map(function (e) { var q = X(kltall(e.start, i)), z = X(kltall(e.end, i)), eier = T.person(e.people[0]); return '<i class="lbar" style="left:' + q + '%;width:' + Math.max(1.500, z - q) + '%;background:' + E(eier && e.people.length === 1 ? eier.color : '#12282d') + '"></i>' + (e !== forst ? '' : '<span style="' + (q > 80 ? 'right:' + (100 - Math.max(z, q + 1.500)) + '%' : 'left:' + q + '%') + '">' + t(T.kl(e.start)) + '</span>'); }).join('') + '<u class="nal" style="left:' + X(nu) + '%"><em>' + t('nå') + '</em></u></div>') +
          valg('styring', v, '', 'lv', eget() ? seksstopp(v.v === 'styring') : '<div class="lvl"><s></s><i class="lbar" style="left:0;width:' + p + '%;background:var(--middag)"></i><b class="lkn" style="left:' + p + '%"></b></div>') + '</div>';
      },
      hus: function () {
        return topp(false, kl(), lysPa(), inne(), altAv()) + '<div class="lin1' + (d.rooms.length > 8 ? ' tett1' : '') + '">' + RUT + d.rooms.map(function (r, i) { return linje(r.id, navnPaa(r), MASKIN.viktigst(r) ? t(MASKIN.kort(MASKIN.viktigst(r))) : r.lights.length ? t(r.on ? antall(r.on) : 'Av') : '', r.pct, PALETT[i % 8], E(gr(r.temp)), r.lights.length ? 'rom_nivaa' : '', gjor('rom', r.id)).replace('</span></button>', '</span>' + (MASKIN.viktigst(r) ? MASKIN.tegn(MASKIN.viktigst(r), M() ? 28 : 44) : '') + '</button>'); }).join('') + skala() + '</div>';
      },
      rom: function (r) {
        var u = under(r);
        return topp(true, '<h1 class="tittel"' + (M() ? passe(navnPaa(r).replace(/ /g, '.'), innerWidth - 235, 38, .56) : '') + '>' + E(navnPaa(r)) + '</h1>', u[0], u[1], romAvKnapp(r)) + (r.lights.length ? '<div class="lin1">' + RUT + r.lights.map(function (x, i) { return linje(x.id, x.name, x.ok ? t(x.on ? 'På' : 'Av') : t('Uten kontakt'), x.ok ? x.pct : 0, PALETT[(i * 3 + 3) % 8], x.dim ? '<span data-tall="' + E(x.id) + '">' + (x.on ? x.pct + ' %' : '') + '</span>' : x.ok ? br(x) : '', x.dim && x.ok ? 'nivaa' : '', gjor('veksle', x.id)); }).join('') + skala() + '</div>' : '') +
          (r.heat.length || r.media.length || r.doors.length ? '<div class="lin2">' + r.heat.map(varmelinje).join('') + r.media.map(musikkrad).join('') + r.doors.map(dorrad).join('') + '</div>' : '');
      },
      kort: function (navn, inn) { return '<section class="samlet lk"><h2>' + navn + '</h2>' + inn + '</section>'; }
    }
  };
  function snittPct() { var l = d.rooms.filter(function (r) { return r.on; }); return Math.round(l.reduce(function (a, r) { return a + r.pct * r.on; }, 0) / Math.max(1, d.on)); }
  function samling() {  // Lys, Varme, Musikk og Dører: ett kort for hvert rom som har noe av det
    var f = FANER.filter(function (x) { return x[0] === fane; })[0], U = UT[T.drakt], spalter = innerWidth > 760 ? [[0, ''], [0, '']] : [[0, '']], l = d.rooms.filter(function (r) { return r[f[2]].length; }), hode, u = fane === 'lys' ? [lysPa(), ''] : fane === 'varme' ? [inne(), ''] : ['', ''], av = fane === 'lys' && d.on ? altAv() : '';
    hode = T.drakt === 'kjoleskapet' ? '<div class="topp ktopp"><h1 class="tittel">' + t(f[1]) + '</h1><span class="svak stopp">' + u[0] + '</span>' + av + '</div>' : topp(false, '<h1 class="tittel">' + t(f[1]) + '</h1>', u[0], u[1], av);
    // Hvert kort går i den korteste spalten
    l.forEach(function (r, i) { var s = spalter.length > 1 && spalter[1][0] < spalter[0][0] ? spalter[1] : spalter[0]; s[0] += 1 + r[f[2]].length; s[1] += U.kort(E(navnPaa(r)), r[f[2]].map(RAD[f[2]]).join(''), i); });
    return hode + '<div class="samling">' + spalter.map(function (s) { return '<div>' + s[1] + '</div>'; }).join('') + '</div>';
  }

  // ---------- Velgeren ----------
  function sist(v) { try { if (v) { localStorage.setItem('fo-sist', v); } v = localStorage.getItem('fo-sist'); return har(v) ? v : 'familien'; } catch (e) { return 'familien'; } }
  // Styring og Hjemmesentral slås på for familien. Hjemmesentral kan i tillegg slås av på én skjerm
  function skjermAv() { try { return localStorage.getItem('fo-sentral') === 'av'; } catch (e) { return false; } }
  function har(v) { var st = T.st(); return v === 'familien' || (v === 'styring' ? st.control.on : v === 'sentral' ? !!(st.central && st.central.on) && !skjermAv() : false); }
  function valgene() { return ['sentral', 'familien', 'styring'].filter(har); }
  function laast() { return har('sentral') && T.st().central.pin && !nokkel; }
  function kart() { return modus === 'sentral' || (modus === 'velger' && har('sentral') && !laast()) ? 'sentral' : 'styring'; }
  function delt() { var n = valgene(); return har('sentral') && (n.length > 2 || T.st().central.chooser === 'delt'); }
  // Hvilken passer nå, og hvorfor
  function forslag() {
    var n = T.naa(), i = T.iso(n), st = T.st(), k = n.getHours(), a = T.videre(i, true).filter(function (e) { return !e.all_day && !e.private && Date.parse(e.start) > n; })[0], m = a && Math.round((Date.parse(a.start) - n) / 60000), mid = st.dinners[i], mt = T.middagstid(i) * 60 - k * 60 - n.getMinutes(), husk = (st.pack[T.iso(T.pluss(n, 1))] || []).filter(function (x) { return !x.done; }), hilsen = k < 5 ? 'God natt' : k < 10 ? 'God morgen' : k < 18 ? 'God dag' : 'God kveld', plan, v = null;
    plan = a ? a.title + (m < 60 ? ' om ' + m + (m === 1 ? ' minutt' : ' minutter') : ' kl. ' + T.kl(a.start)) : 'Ingen flere planer i dag';
    if (kilde === 'bytt') { v = foreslatt === 'familien' ? (har('sentral') ? 'sentral' : 'styring') : 'familien'; }  // den dere ikke kom fra
    else if (a && m <= 90) { v = 'familien'; } else if (k >= 6 && k < 9) { v = 'familien'; }
    else if (mid && mid.name && mt > 0 && mt <= 90) { v = 'familien'; plan = mid.name + ' kl. ' + T.middagTid(i); }
    else if (k >= 19 && k < 22 && husk.length) { v = 'familien'; plan = 'Husk til i morgen: ' + husk[0].text; }
    return { v: v || sist(), plan: plan, hilsen: hilsen, husk: k >= 15 && husk.length && plan.indexOf('Husk') !== 0 ? 'Husk til i morgen: ' + husk[0].text : '' };
  }
  function valg(hvem, v, foran, k, etter) {
    if (hvem === 'styring' && !har('styring')) { hvem = 'sentral'; }
    var stor = v.v === hvem, igjen = nedtelling(), teller = stor && igjen !== null;
    return '<button class="' + k + ' ' + (stor ? 'stor1' : 'liten1x') + ' til-' + hvem + '"' + gjor('velg', hvem) + '>' + foran + '<span class="vtekst">' + (hvem === 'styring' && eget() ? '<b class="egetnavn">' + E(eget().name) + '</b><span>' + t('Styring') + '</span></span>' : '<b>' + t(hvem === 'familien' ? 'Familien' : hvem === 'styring' ? 'Styring' : 'Hjemmesentral') + '</b><span>' + (hvem === 'familien' ? t(v.plan) : hvem === 'sentral' && laast() ? t('Krever PIN') : d ? lysPa() : t(feil || 'Lys, varme og musikk')) + '</span>' + (hvem !== 'familien' && inne() ? '<small>' + inne() + '</small>' : '') + '</span>') + (etter || '') +
      (teller ? '<span class="vned"><em class="ned"><i style="-webkit-animation-duration:10s;animation-duration:10s;-webkit-animation-delay:-' + (10 - igjen) + 's;animation-delay:-' + (10 - igjen) + 's"></i></em><small class="igjen">' + t(nedtekst(igjen)) + '</small></span>' : '') + '</button>';
  }
  function nedtekst(n) { n = Math.max(1, Math.ceil(n)); return 'Åpner om ' + n + (n === 1 ? ' sekund' : ' sekunder'); }
  // Teller bare når noen nettopp kom bort til skjermen. Står Velgeren og venter på noen, blir den stående
  function nedtelling() { return kilde === 'kom' ? Math.max(0, 10 - (Date.now() - aapnet) / 1000) : null; }
  function visVelger(hvorfor) { nokkel = null; if (F.opptatt()) { return; } foreslatt = modus === 'velger' ? foreslatt : modus; kilde = hvorfor; modus = 'velger'; aapnet = Date.now(); rom = null; fane = 'rom'; sett = ''; d = lager[kart()] || null; hentStyring(); T.tegn(); }
  function velg(hvem) {
    if (hvem === 'sentral' && laast()) { apneSentral(); return; }
    if (hvem === 'sentral') { F.forfra(); }
    modus = hvem; sist(hvem); rom = null; fane = 'rom'; sett = ''; vanlig = loggerInn = false; if (hvem !== 'familien') { d = lager[kart()] || null; hentStyring(); } T.tegn(); }
  function apneSentral() { pinArk('Åpne Hjemmesentral', function (n) { T.lukk(); nokkel = n; velg('sentral'); return Promise.resolve(); }); }

  // ---------- familiens eget dashbord ----------
  /* Et dashbord fra Home Assistant i en ramme. Navnet på rammen er det Home Assistant selv ser etter: uten det bytter dashbordet
     adressen til hele tavla når noen går til en annen side, og neste gang skjermen lastes, er tavla borte. */
  var RAMME = 'ha-main-window', MENY = 'dockedSidebar', SKJULT = '"always_hidden"';
  function eget() { return har('styring') && T.st().control.dashboard || null; }
  function skjult() { return !!eget() && kart() === 'styring' && !(modus === 'styring' && vanlig); }  // vår egen Styring vises ikke, og hentes ikke
  function les(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }
  function innlogget() { return !!(window.SKJERM && window.SKJERM.inne) || !!les('hassTokens'); }
  // Appen gir bare innloggingen sin til det ytterste vinduet, så der kan ikke dashbordet vises i en ramme
  function iAppen() { try { var w = window.top, m = w.webkit && w.webkit.messageHandlers; return window.SKJERM.inne && !!(w.externalApp || w.externalAppV2 || (m && m.getExternalAuth)); } catch (e) { return false; } }
  function rort() { window.TAVLE.rort(); }
  function lytt(r) {  // trykk i rammen når ikke ut til tavla. Siden i rammen byttes ved innlogging, så dette gjøres hver gang den er lastet
    try { ['touchstart', 'touchmove', 'mousedown', 'wheel', 'keydown'].forEach(function (x) { r.contentWindow.document.addEventListener(x, rort, { capture: true, passive: true }); }); } catch (e) { /* en side fra et annet sted */ }
    rort();
  }
  function lagRamme(b) {
    var r = document.createElement('iframe');
    r.name = RAMME; r.className = 'eramme'; r.title = b.name; r.setAttribute('allow', 'fullscreen; autoplay; microphone; camera');
    r.addEventListener('load', function () { lytt(r); });
    r.src = '/' + encodeURIComponent(b.id);
    return r;
  }
  function egenSide(hva, b) {
    var forGammel = Math.min(screen.width, screen.height) < 600 ? 'Enheten er for gammel' : 'Nettbrettet er for gammelt', x = {
      app: ['Åpne ' + b.name, 'I appen til Home Assistant kan ikke dashbordet vises inne i tavla. Det åpnes i appen i stedet.', 'Tilbake til tavla: trykk på menyen øverst til venstre, og velg «Familien».', 'Åpne dashbordet', 'eget_app'],
      inn: ['Logg inn for å se ' + b.name, 'Denne skjermen er koblet til med kode, og det gjelder bare tavla. Dashbordet fra Home Assistant trenger innlogging, én gang på denne skjermen.', 'Bruk helst en egen bruker som ikke er administrator. Alle som bruker skjermen, får samme tilgang som den som er logget inn.', 'Logg inn', 'eget_inn'],
      advarsel: [forGammel, 'Dashbordet «' + b.name + '» vises av Home Assistant, som trenger en nyere nettleser enn den som er her.', 'Resten av tavla virker som før. Prøver dere likevel, kan det ta et halvt minutt.'],
      gammel: [forGammel, 'Dashbordet «' + b.name + '» kom ikke opp. Det vises av Home Assistant, som trenger en nyere nettleser enn den som er her.', 'Resten av tavla virker som før.'],
      borte: ['Dashbordet kom ikke opp', 'Home Assistant viste ikke «' + b.name + '». Vent litt, og prøv igjen.', '']
    }[hva], feilet = !x[3];
    return '<div class="side flate2 elogg"><div class="ekort"><h1>' + t(x[0]) + '</h1><p>' + t(x[1]) + '</p>' + (x[2] ? '<p class="eraad">' + t(x[2]) + '</p>' : '') + '<div class="rad">' + (feilet ? '' : knapp(x[3], x[4], undefined, 'sterk')) + knapp('Vis vanlig Styring', 'eget_vanlig', undefined, feilet ? 'sterk' : '') + (hva === 'advarsel' ? knapp('Prøv likevel', 'eget_likevel') : feilet ? knapp('Prøv igjen', 'eget_last') : '') + '</div></div></div>';
  }
  /* Kommer dashbordet opp? Gamle nettbrett kan hente siden til Home Assistant uten å klare å vise den, og da blir rammen stående tom.
     Tavla ser derfor etter noe synlig i rammen, og sier fra når det ikke kommer. Sjekken på findLast er den Home Assistant selv bruker
     for å skille ut eldre nettlesere. Den brukes bare til å velge ord, for mange eldre nettlesere virker fint. */
  var FORGAMMEL = 'fo-forgammel', VENT = 60, vakt = 0;
  function eldre() { return !('findLast' in Array.prototype); }
  /* Mangler nettleseren noe av dette, starter ikke Home Assistant av seg selv. Den viser en advarsel med en knapp, og sjekken er dens egen.
     Etter et trykk på knappen blir bare teksten stående, også de neste 30 dagene, så den teksten betyr ikke at noe er i gang. */
  function utenStotte() { return typeof BigInt === 'undefined' || typeof document.createElement('dialog').showModal !== 'function'; }
  function likevel(r) { try { return r.contentWindow.document.querySelector('#ha-launch-screen-info-box .ha-launch-screen-actions button'); } catch (e) { return null; } }
  function harInnhold(rot) {
    var ko = [rot], n = 0, x, p, i, l;
    while (ko.length && n < 4000) {
      x = ko.pop(); n += 1;
      if (x.nodeType === 3) {
        p = x.parentNode; p = p && p.host || p;
        if (/\S/.test(x.nodeValue) && p && p.getBoundingClientRect && p.getBoundingClientRect().height > 0) { return true; }
      } else if (/^(img|canvas|video|iframe|ha-card)$/i.test(x.nodeName) && x.getBoundingClientRect().height > 0) { return true;  // et dashbord kan være bare bilder
      } else if (!/^(script|style|template|ha-sidebar)$/i.test(x.nodeName)) {
        for (l = x.childNodes, i = l.length - 1; i >= 0; i -= 1) { ko.push(l[i]); }
        if (x.shadowRoot) { for (l = x.shadowRoot.childNodes, i = l.length - 1; i >= 0; i -= 1) { ko.push(l[i]); } }
      }
    }
    return false;
  }
  // «klar», «venter», «advarsel» når Home Assistant spør om den skal starte likevel, «taus» når siden er hentet uten at noe i den kjører, eller «lukket» når det er en side tavla ikke kan se inn i
  function rammen(r) {
    var dok, ha, start, info, i, igang = false;
    try { dok = r.contentWindow.document; if (!dok || !dok.body) { return 'venter'; } } catch (e) { return 'lukket'; }
    ha = dok.querySelector('home-assistant, ha-authorize'); start = dok.getElementById('ha-launch-screen'); info = dok.getElementById('ha-launch-screen-info-box');
    if (!start && harInnhold(ha || dok.body)) { return 'klar'; }
    if (start && likevel(r)) { return 'advarsel'; }
    for (i = 0; info && i < info.children.length; i += 1) { if (info.children[i].nodeName !== 'P' || !utenStotte()) { igang = true; } }
    return ha && !igang ? 'taus' : 'venter';
  }
  function dekk(m, hva) {
    var g = m.e.querySelector('.edekk'), x; if (g) { g.parentNode.removeChild(g); }
    m.e.classList[hva && hva !== 'laster' ? 'add' : 'remove']('esagt'); if (!hva) { return; }
    x = h('div', { 'class': 'edekk' }); x.innerHTML = hva === 'laster' ? '<div class="side flate2 elogg"><div class="ekort"><p>' + t('Laster …') + '</p></div></div>' : egenSide(hva, m.b); m.e.firstChild.appendChild(x);
  }
  function sjekk(m) {
    var s;
    if (egen !== m || !m.e.parentNode) { clearInterval(vakt); return; }
    s = rammen(m.r); m.n += 1;
    if (s === 'lukket') { clearInterval(vakt); m.sagt = ''; dekk(m, null); return; }  // for eksempel innlogging hos en annen tjeneste. Den skal ikke dekkes til
    if (s === 'klar') { clearInterval(vakt); m.sagt = ''; dekk(m, null); try { localStorage.removeItem(FORGAMMEL); } catch (e) { /* uten lagring */ } return; }
    if (s === 'advarsel' && m.sagt !== s) { m.sagt = s; dekk(m, s); }
    if (m.sagt || m.n < VENT) { return; }
    m.sagt = s === 'taus' && eldre() ? 'gammel' : 'borte'; dekk(m, m.sagt);
    if (m.sagt === 'gammel') { try { localStorage.setItem(FORGAMMEL, navigator.userAgent); } catch (e) { /* uten lagring */ } }  // neste gang slipper de å vente
  }
  function pass(m) {  // hver gang rammen har lastet en side, og når den er laget
    if (egen !== m) { return; }
    clearInterval(vakt); m.n = 0; if (!m.sagt && /venter|taus/.test(rammen(m.r))) { dekk(m, 'laster'); }
    vakt = setInterval(function () { sjekk(m); }, 500); sjekk(m);
  }
  function provLikevel(m) {  // trykker på knappen til Home Assistant, og venter like lenge som ellers
    var k = m && m.r && likevel(m.r); if (!k) { return false; }
    k.click(); m.sagt = ''; dekk(m, 'laster'); pass(m); return true;
  }
  function tegnEget(rot, b) {
    var hva = iAppen() ? 'app' : eldre() && les(FORGAMMEL) === navigator.userAgent && !(egen && egen.r && egen.e.parentNode === rot) ? 'gammel' : innlogget() || loggerInn ? 'ramme' : 'inn', n = [hva, b.id, b.name, T.drakt, window.FOSprak.lang].join('|'), e, i, m;
    if (egen && egen.id === n && egen.e.parentNode === rot) {  // rammen blir stående. Flyttes den, lastes hele dashbordet på nytt
      for (i = rot.childNodes.length - 1; i >= 0; i -= 1) { if (rot.childNodes[i] !== egen.e) { rot.removeChild(rot.childNodes[i]); } }
      return;
    }
    rot.innerHTML = ''; e = h('div', { 'class': 'app sty eget' });
    e.innerHTML = (hva === 'ramme' ? '<div class="erull"></div>' : egenSide(hva, b)) + '<div class="faner sfan efan"><b class="enavn">' + E(b.name) + '</b>' + (hva === 'ramme' || hva === 'inn' ? '<button class="elast"' + gjor('eget_last') + '>' + t('Last på nytt') + '</button>' : '') + byttKnapp() + '</div>';
    m = egen = { id: n, e: e, b: b, r: hva === 'ramme' ? lagRamme(b) : null, n: 0, sagt: '' };
    if (m.r) { e.firstChild.appendChild(m.r); m.r.addEventListener('load', function () { pass(m); }); }
    rot.appendChild(e); if (m.r) { pass(m); }
  }
  function egetTrykk(do_) {
    if (do_ === 'eget_likevel') { if (provLikevel(egen)) { return true; } do_ = 'eget_last'; }
    if (do_ === 'eget_last') { egen = null; try { localStorage.removeItem(FORGAMMEL); } catch (e) { /* uten lagring */ } } else if (do_ === 'eget_inn') { loggerInn = true; } else if (do_ === 'eget_vanlig') { vanlig = true; d = lager.styring || null; hentStyring(); } else if (do_ === 'eget_app') {
      window.top.history.pushState(null, '', '/' + encodeURIComponent(eget().id)); window.top.dispatchEvent(new CustomEvent('location-changed', { detail: { replace: false } })); return true;
    } else { return false; }
    sett = ''; T.tegn(); return true;
  }
  // Trykker noen seg til Familietavla i menyen til Home Assistant, går tavla dit selv i stedet for å vise seg inni seg selv
  function iRing() { try { return !!egen && !!egen.r && egen.e.parentNode === rotEl && egen.r.contentWindow.location.pathname === '/familietavla'; } catch (e) { return false; } }
  /* Menyen til Home Assistant. Valget ligger i nettleseren, og gjelder hele Home Assistant der. Det som sto fra før, tas vare på */
  function menySkjult() { return les('fo-meny') !== null && les(MENY) === SKJULT; }
  function meny(skjul) {
    var for_ = les('fo-meny'), ny, ha;
    if (skjul === undefined || skjul === menySkjult()) { return menySkjult(); }
    try {
      if (skjul) { localStorage.setItem('fo-meny', les(MENY) || ''); localStorage.setItem(MENY, SKJULT); } else { if (for_) { localStorage.setItem(MENY, for_); } else { localStorage.removeItem(MENY); } localStorage.removeItem('fo-meny'); }
    } catch (e) { return menySkjult(); }
    try { ny = JSON.parse(les(MENY) || '"docked"'); ha = window.top.document.querySelector('home-assistant'); if (ha) { ha.dispatchEvent(new window.top.CustomEvent('hass-dock-sidebar', { detail: { dock: ny } })); } } catch (e) { /* gjelder fra neste gang siden lastes */ }
    return menySkjult();
  }
  // Et dashbord uten noe fra huset: det samme bildet til den delte Velgeren. Der vises bare venstre kant over teksten på brede skjermer, og det øverste på smale
  function egetBilde(bred) {
    var e = h('div', { 'class': 'app sty egetb' }), w = innerWidth, H = innerHeight, B = bred ? w * .273 : w, sone = H / 3, V = bred ? H * .677 : (sone - Math.min(24, sone * .13)) * w / Math.min(w * .37, sone * .8), d0 = T.drakt, o, q, x, y, b, hh, s;
    if (d0 === 'huset') {
      b = B * (bred ? .74 : .7); hh = Math.min(V * .56, b * 1.45); q = himmel(w, H, V * .9, [B * .2, V * .1]); x = (B - b) / 2; y = V * .9 - hh;
      o = svg(w, H, q.s + egethus(x, y, b, hh, Math.min(70, V * .13), q.m));
    } else if (d0 === 'kjoleskapet') {
      b = B * .86; o = '<div class="kjol edor"><div class="papir ark1 eark" style="left:' + B * .07 + 'px;top:' + (V - b * .94) / 2 + 'px;width:' + b + 'px;height:' + b * .94 + 'px">' + mag('#1f6fb8') + nettbrett(b * .86) + '</div></div>';
    } else if (d0 === 'fargene') {
      o = '<div class="eboks" style="width:' + B + 'px;height:' + V + 'px">' + ruter(2) + '</div>';
    } else if (d0 === 'dognet') {
      s = Math.min(B * .88, V * .8); o = '<div class="eboks dhus" style="width:' + w + 'px;height:' + H + 'px"></div><div class="eboks" style="left:' + (B - s) / 2 + 'px;top:' + (V - s) / 2 + 'px">' + maaneseks(s) + '</div>';
    } else {
      s = Math.round(Math.min(B * .3, V * .115)); o = '<div class="eboks elin" style="width:' + w + 'px;height:' + H + 'px"><u style="left:' + (B / 2 - 1) + 'px;height:' + V + 'px"></u>' + seks(function (i) { return stopp(i, s, 'left:' + (B - s) / 2 + 'px;top:' + (V * (.1 + .16 * i) - s / 2).toFixed(1) + 'px'); }) + '</div>';
    }
    e.innerHTML = o; return e;
  }
  /* Navnet på dashbordet skriver familien selv. Skriften krymper til det går på én linje, og så på to. Først når den er liten, deles et ord */
  function passNavn(rot) {
    [].forEach.call(rot.querySelectorAll('.egetnavn'), function (e) {
      var s0, s; e.style.fontSize = ''; e.style.overflowWrap = e.style.wordWrap = 'normal'; s0 = s = parseFloat(getComputedStyle(e).fontSize);
      while (s > 20 && (e.scrollWidth > e.clientWidth + 1 || Math.round(e.offsetHeight / (s * 1.08)) > (s > s0 * .7 ? 1 : 2))) { s = Math.max(20, s * .95); e.style.fontSize = s + 'px'; }
      e.style.overflowWrap = e.style.wordWrap = '';
    });
  }

  // ---------- tegn ----------
  function tegn(rot) {
    if (drar || F.opptatt()) { return; }
    if (skjult()) { d = null; }
    if (modus === 'styring' && !vanlig && eget()) { rotEl = rot; rom = null; sett = ''; tegnEget(rot, eget()); return; }
    egen = null;
    if (modus === 'sentral' || (modus === 'velger' && delt())) {
      rotEl = rot; rom = null; if (rot.firstChild && (!rot.firstChild.classList || !rot.firstChild.classList.contains('sen'))) { rot.innerHTML = ''; }
      if (modus === 'sentral') { F.tegn(rot, feil); } else { F.velger(rot, forslag(), valgene(), nedtelling(), T.forside, eget() ? egetBilde : d && !laast() ? styringBilde : null); passNavn(rot); }
      return;
    }
    var gammel = rot.querySelector('.side'), rull = gammel ? gammel.scrollTop : 0, her = modus + fane + rom, e, r = romAv(rom), inn;
    if (rom && !r && d) { rom = null; }
    rotEl = rot; rot.innerHTML = ''; maaner = 0;
    if (modus === 'velger') { inn = UT[T.drakt].velger(forslag()); } else {
      inn = '<div class="side ' + { huset: 'huset', kjoleskapet: 'kjol', fargene: '', dognet: 'dhus', linja: '' }[T.drakt] + ' s-' + (d ? r ? 'ettrom' : fane === 'rom' ? 'hus' : 'samlet1 flate2' : 'venter') + '"' + (r && T.drakt === 'huset' ? ' style="background:' + bland(D.bakke(T.naa())[2], '#14213a', natt()[2] * .62) + '"' : '') + '>' + (!d ? '<p class="sventer">' + t(feil || 'Laster …') + '</p>' : !d.rooms.length ? '<p class="sventer">' + t('Fant ingen rom. Legg lysene i områder i Home Assistant, så kommer de hit.') + '</p>' : r ? UT[T.drakt].rom(medMaskiner(r)) : fane === 'rom' ? UT[T.drakt].hus() : samling()) + '</div>' + faner();
    }
    e = h('div', { 'class': 'app sty' + (modus === 'velger' ? ' velger' : '') }); e.innerHTML = inn; rot.appendChild(e); passNavn(e);
    if (sett === her && (gammel = e.querySelector('.side'))) { gammel.scrollTop = rull; }
    sett = her;
  }

  function styringBilde() { var e = h('div', { 'class': 'app sty' }); e.innerHTML = '<div class="side ' + { huset: 'huset', kjoleskapet: 'kjol', fargene: '', dognet: 'dhus', linja: '' }[T.drakt] + ' s-hus">' + UT[T.drakt].hus() + '</div>'; return e; }

  // ---------- samtale med Home Assistant ----------
  // Det som nettopp er trykket på, holdes i noen sekunder. Lysene bruker litt tid på å svare
  function hold(ny) {
    var n = Date.now();
    Object.keys(vent).forEach(function (id) { if (vent[id].til < n) { delete vent[id]; } });
    ny.rooms.forEach(function (r) {
      ['lights', 'heat', 'media', 'doors'].forEach(function (k) { r[k].forEach(function (x) { var v = vent[x.id]; if (v) { Object.keys(v.ny).forEach(function (a) { x[a] = v.ny[a]; }); } }); });
      regn(r);
    });
    ny.on = ny.rooms.reduce(function (a, r) { return a + r.on; }, 0);
    return ny;
  }
  function regn(r) { var l = r.lights.filter(function (x) { return x.on && x.ok; }); r.on = l.length; r.pct = l.length ? Math.round(l.reduce(function (a, x) { return a + x.pct; }, 0) / l.length) : 0; }
  // Forbruket endrer seg hele tiden, og skal ikke tegne hele siden på nytt
  function kjerne(x) { return x && x.power ? JSON.stringify(x, function (k, v) { return k === 'now' && this === x.power ? 0 : v; }) : JSON.stringify(x); }
  function ta(j, fra) {
    if (fra && fra !== kart()) { lager[fra] = j; return; }
    var ny = hold(j), likt = kjerne(ny) === kjerne(d); if (likt && ny.power && d.power && ny.power.now !== d.power.now) { F.strom(ny.power.now); }
    d = lager[kart()] = ny; feil = ''; if (!likt && aktiv() && !drar && !T.arkOppe()) { T.tegn(); } }
  function hentStyring() { hentet = Date.now(); if (skjult()) { d = null; return; } if (modus === 'sentral' && laast()) { visVelger('ro'); return; } var fra = kart(); T.call(fra, null, fra === 'sentral' ? nokkel : null).then(function (j) { ta(j, fra); }, function (e) { if (e.kode === 'sentral_pin') { nokkel = null; if (modus === 'sentral') { visVelger('ro'); } return; } var ny = e.name === 'TypeError' ? 'Får ikke kontakt med Home Assistant. Prøver igjen.' : e.message; if (ny !== feil) { feil = ny; if (!d && aktiv()) { T.tegn(); } else if (aktiv()) { T.si(ny, true); } } }); }
  function endre(id, ny) { var x = finn(id), k; if (!x) { return; } for (k in ny) { x[k] = ny[k]; } vent[id] = { til: Date.now() + 4000, ny: ny }; d.rooms.forEach(regn); d.on = d.rooms.reduce(function (a, r) { return a + r.on; }, 0); }
  function send(do_, id, v, voksen) {
    var sti = modus === 'sentral' ? 'sentral' : 'styring';
    return T.call(voksen ? 'voksen/' + sti : sti, { 'do': do_, id: id, value: v }, voksen || (sti === 'sentral' ? nokkel : null)).then(function (j) { if (!voksen) { ta(j, sti); } setTimeout(hentStyring, 1200); return true; }, function (e) {
      if (e.kode === 'pin_kreves') { tastPin(do_, id); return false; }
      if (e.kode === 'sentral_pin') { nokkel = null; visVelger('ro'); return false; }
      vent = {}; T.si(e.name === 'TypeError' ? 'Får ikke kontakt. Prøv igjen.' : e.message, true); hentStyring(); return false;
    });
  }

  function utfor(do_, id, v) {
    if (F.utfor(do_, id) || egetTrykk(do_)) { return; }
    var x = id && d && finn(id), r = d && romAv(id);
    if (do_ === 'fane') { fane = id; rom = null; sett = ''; T.tegn(); return; }
    if (do_ === 'rom') { rom = id; sett = ''; T.tegn(); return; }
    if (do_ === 'tomt') { d.rooms.forEach(function (q) { (q.machines || []).forEach(function (m) { if (m.id === id) { m.state = 'stille'; } }); }); T.tegn(); send(do_, id); return; }
    if (do_ === 'velger') { visVelger('bytt'); return; }
    if (do_ === 'velg') { velg(id); return; }
    if (do_ === 'veksle' && x) { if (!x.ok) { T.si('Får ikke kontakt med ' + x.name + ' nå.', true); return; } var paa = !x.on; endre(id, x.on ? { on: false, pct: 0 } : { on: true, pct: x.dim ? x.forrige || 100 : 100 }); T.tegn(); send(paa ? 'pa' : 'av', id); return; }
    if (do_ === 'trinn' && x) { var ny = Math.max(x.min, Math.min(x.max, x.target + x.step * v)); if (ny === x.target) { T.si(v > 0 ? 'Varmere enn dette går ikke herfra.' : 'Kaldere enn dette går ikke herfra.'); return; } endre(id, { target: ny }); T.tegn(); clearTimeout(vent[id].tid); snart(id, ny); return; }
    if (do_ === 'alt_av' || do_ === 'rom_av' || do_ === 'rom_pa') { (do_ === 'alt_av' ? d.rooms : [r]).forEach(function (q) { q.lights.forEach(function (l) { if (l.ok) { endre(l.id, do_ === 'rom_pa' ? { on: true, pct: l.dim ? l.forrige || 100 : 100 } : { on: false, pct: 0 }); } }); }); T.tegn(); send(do_, id); return; }
    if (do_ === 'spill' && x) { endre(id, { state: x.state === 'spiller' ? 'pause' : 'spiller' }); T.tegn(); send(do_, id); return; }
    if (do_ === 'apne' && x && x.kind !== 'gardin') { tastPin(do_, id); return; }
    if (do_ === 'las' && x) { T.si('Låser …'); }
    send(do_, id);
  }
  // Flere trykk på pluss blir til én beskjed
  var snartTid = {};
  function snart(id, v) { clearTimeout(snartTid[id]); snartTid[id] = setTimeout(function () { send('grader', id, v); }, 700); }

  // ---------- PIN for å låse opp og åpne ----------
  function tastPin(do_, id) {
    var x = finn(id); if (!x) { return; }
    pinArk((x.kind === 'las' ? 'Lås opp ' : 'Åpne ') + x.name, function (n) { return send(do_, id, undefined, n).then(function (gikk) { T.lukk(); if (gikk) { T.si(x.kind === 'las' ? x.name + ' er låst opp.' : x.name + ' åpnes.'); } }); });
  }
  function pinArk(tittel, ferdig) {
    var a = { kode: '', feil: '', travelt: false };
    pin = a;
    function ok() {
      if (a.travelt) { return; }
      a.travelt = true; mal();
      T.call('pin', { pin: a.kode }).then(function (j) { return ferdig(j.token); }).then(null, function (e) { a.travelt = false; a.kode = ''; a.feil = e.message; mal(); });
    }
    function tast(k) { if (a.travelt) { return; } a.feil = ''; if (k === 'ok') { if (a.kode.length >= 4) { ok(); } return; } a.kode = k === 'slett' ? a.kode.slice(0, -1) : (a.kode + k).slice(0, 8); mal(); }
    function mal() { if (pin === a) { T.visArk(lag); } }
    function lag() {
      var prikker = [], i; for (i = 0; i < Math.max(4, a.kode.length); i += 1) { prikker.push(h('i', { 'class': i < a.kode.length ? 'full' : '' })); }
      return T.bakgrunn([h('div', { 'class': 'pinark' }, [h('h2', { 'class': 'stor', text: tittel }), h('p', { 'class': 'svak', text: T.st().pin === false ? 'Lag en PIN under Foreldre først.' : 'Tast PIN-koden' }), h('div', { 'class': 'prikker' + (a.feil ? ' galt' : '') }, prikker), h('p', { 'class': 'pinfeil', role: 'alert', text: a.feil }),
        h('div', { 'class': 'taster' }, ['1', '2', '3', '4', '5', '6', '7', '8', '9', 'slett', '0', 'ok'].map(function (k) { return h('button', { 'class': k.length > 1 ? 'ord' + (k === 'ok' ? ' sterk' : '') : '', disabled: a.travelt || (k === 'ok' && a.kode.length < 4) || (k === 'slett' && !a.kode), onclick: function () { tast(k); }, text: k === 'slett' ? 'Slett' : k === 'ok' ? 'OK' : k }); }))]), h('div', { 'class': 'rad' }, [h('button', { 'class': 'knapp', onclick: function () { pin = null; T.lukk(); }, text: 'Avbryt' })])]);
    }
    mal();
  }

  // ---------- fingeren ----------
  function punkt(e) { var p = e.touches && e.touches[0] || e.changedTouches && e.changedTouches[0] || e; return { x: p.clientX, y: p.clientY }; }
  function mellom(p) { return Math.max(0, Math.min(1, p)); }
  function regnUt(p) {
    var r = drar.boks, a, el = drar.el;
    if (drar.slag === 'v') { return mellom((r.bottom - +el.getAttribute('data-nede') - (p.y - drar.dy)) / (r.height - el.getAttribute('data-over') - el.getAttribute('data-nede'))); }
    if (drar.slag === 'ring') { a = Math.atan2(p.y - (r.top + r.height / 2), p.x - (r.left + r.width / 2)) * 180 / Math.PI; a = (a - 135 + 720) % 360; return a > 315 ? 0 : a > 270 ? 1 : a / 270; }
    return mellom((p.x - r.left) / r.width);
  }
  function flytt(v) {
    var el = drar.el, p = v * 100, tekst, min = el.getAttribute('data-min'), verdi, tall;
    if (drar.do_ === 'varme') { verdi = Math.round((+min + v * (el.getAttribute('data-max') - min)) / 50) * 50; tekst = verdi + ' K'; } else if (min !== null) { verdi = Math.round((+min + v * (el.getAttribute('data-max') - min)) * 2) / 2; tekst = gr(verdi); } else { verdi = Math.round(p); if (drar.do_ !== 'volum' && verdi < 3) { verdi = 0; } tekst = verdi ? verdi + ' %' : T.t('Av'); }
    drar.verdi = verdi;
    if (drar.slag === 'h') { el.querySelector('i').style.width = p + '%'; el.querySelector('b').style.left = p + '%'; }
    if (drar.slag === 'v') { var fyll = el.parentNode.querySelector('[data-fyll]'), over = +el.getAttribute('data-over'), nede = +el.getAttribute('data-nede'), y = verdi ? nede + (drar.boks.height - over - nede) * v : 0; fyll.style.height = y + 'px'; el.style.bottom = y + 'px'; }
    if (drar.slag === 'ring') { var c = +el.getAttribute('data-c'), r = +el.getAttribute('data-r'), b = 135 + 270 * v, g = el.previousSibling, f = g.querySelector('.fyll'); el.setAttribute('transform', 'translate(' + pkt(c, r, b) + ')'); if (f) { f.setAttribute('d', buevei(c, r, 135, Math.max(136, b))); } }
    if (drar.do_ === 'varme' || drar.do_ === 'volum') { tall = rotEl.querySelector('[data-' + (drar.do_ === 'varme' ? 'ct' : 'vol') + '="' + drar.id.replace(/"/g, '\\"') + '"]'); if (tall) { tall.textContent = drar.do_ === 'volum' ? verdi + ' %' : tekst; } }
    if (drar.do_ !== 'varme' && drar.do_ !== 'volum' && drar.do_ !== 'rom_nivaa') { tall = rotEl.querySelectorAll('[data-tall="' + el.getAttribute('data-id').replace(/"/g, '\\"') + '"]'); [].forEach.call(tall, function (x) { x.textContent = tekst; }); }
  }
  function ned(e) {
    if (!aktiv() || T.arkOppe() || (e.type === 'mousedown' && (e.button || drar))) { return; }
    var el = e.target.closest && e.target.closest('[data-dra]'), p = punkt(e), boks;
    if (!el || !rotEl || !rotEl.contains(el)) { return; }
    boks = (el.getAttribute('data-dra') === 'v' ? el.parentNode : el.getAttribute('data-dra') === 'ring' ? el.ownerSVGElement : el).getBoundingClientRect();
    drar = { el: el, slag: el.getAttribute('data-dra'), do_: el.getAttribute('data-do'), id: el.getAttribute('data-id'), boks: boks, x: p.x, y: p.y, i: false, dy: 0 };
    if (drar.slag === 'v') { drar.dy = p.y - (el.getBoundingClientRect().bottom); }
    if (drar.slag !== 'h' || e.type === 'mousedown') { drar.i = true; if (drar.slag === 'h') { flytt(regnUt(p)); } e.preventDefault(); }
  }
  function flyttes(e) {
    if (!drar) { return; }
    var p = punkt(e);
    if (!drar.i) { if (Math.abs(p.y - drar.y) > 8 && Math.abs(p.y - drar.y) > Math.abs(p.x - drar.x)) { drar = null; return; } if (Math.abs(p.x - drar.x) < 5) { return; } drar.i = true; }  // opp og ned blar på siden
    e.preventDefault(); drar.rort = true; flytt(regnUt(p));
  }
  var slapp = 0;
  function opp(e) {
    if (!drar) { return; }
    var q = drar, x = finn(q.id), r;
    if (!q.i) { flytt(regnUt(punkt(e))); }
    if (q.verdi === undefined || (q.slag !== 'h' && !q.rort)) { drar = null; if (q.slag !== 'h' && x) { slapp = Date.now(); utfor('veksle', q.id); } return; }
    drar = null; slapp = Date.now();
    if (q.do_ === 'varme') { endre(q.id, { on: true, pct: x.pct || 100, ct: [x.ct[0], x.ct[1], q.verdi] }); } else if (q.do_ === 'grader') { endre(q.id, { target: q.verdi }); } else if (q.do_ === 'volum') { endre(q.id, { volume: q.verdi }); } else if (q.do_ === 'rom_nivaa') { r = romAv(q.id); var dimbare = r.lights.some(function (l) { return l.dim && l.ok; }); r.lights.forEach(function (l) { if (l.ok && (l.dim || !dimbare || !q.verdi)) { endre(l.id, { on: q.verdi > 0, pct: l.dim ? q.verdi : q.verdi ? 100 : 0 }); } }); } else { endre(q.id, { on: q.verdi > 0, pct: q.verdi }); }
    T.tegn(); send(q.do_, q.id, q.verdi);
  }
  function klikk(e) {
    if (!aktiv() || !rotEl || Date.now() - slapp < 350) { return; }
    var el = e.target.closest && e.target.closest('[data-gjor]');
    if (!el || !rotEl.contains(el) || el.disabled) { return; }
    if (e.type === 'keydown') { if (!/^(Enter| )$/.test(e.key) || el.tagName === 'BUTTON') { return; } e.preventDefault(); }
    utfor(el.getAttribute('data-gjor'), el.getAttribute('data-id') || undefined, el.hasAttribute('data-v') ? +el.getAttribute('data-v') : undefined);
  }

  function paa() { return !!(T && T.st() && T.st().control) && valgene().length > 1; }
  function aktiv() { return modus !== 'familien' && paa() && (modus === 'velger' || har(modus)); }
  function tikk() {
    if (!T.st()) { return; }
    if (!paa() || (modus !== 'velger' && !har(modus))) { if (modus !== 'familien') { modus = 'familien'; T.tegn(); } return; }
    if (!sisteStart) { sisteStart = Date.now(); if (T.mobil()) { if (sist() !== 'familien' && !/#\w/.test(location.hash)) { if (sist() === 'sentral' && laast()) { visVelger('ro'); } else { velg(sist()); } } } else if (!/#\w/.test(location.hash) && T.fane() === 'idag') { visVelger('kom'); } }
    if (document.hidden || T.hviler()) { return; }
    var n = Date.now(), st = T.st(), s;
    if (modus === 'velger') {
      if ((s = nedtelling()) !== null) { if (s <= 0) { var fv = forslag().v; if (fv === 'sentral' && laast()) { kilde = 'ro'; T.tegn(); return; } velg(fv); return; } var g = rotEl && rotEl.querySelector('.igjen'), ny = T.t(nedtekst(s)); if (g && g.textContent !== ny) { g.textContent = ny; } g = rotEl && rotEl.querySelector('.sen .ned i'); if (g) { g.style.width = (10 - s) * 10 + '%'; } }
      if (n - hentet > 30000) { hentStyring(); }
      return;
    }
    if (iRing()) { velg('familien'); return; }
    if ((modus === 'styring' || modus === 'sentral') && n - hentet > 3000 && !drar && !F.opptatt()) { hentStyring(); }
    if (st.control.back && !T.mobil() && !T.arkOppe() && T.fane() !== 'foreldre' && !window.TURER.aktiv() && !window.OPPSKRIFT.aktiv() && !window.PLAN.aktiv() && n - T.sist() > st.control.back * 60000) { visVelger('ro'); }
  }

  return {
    start: function (t0) {
      T = t0; h = T.h;
      F.start({ eget: eget, E: E, t: t, gjor: gjor, gr: gr, navnPaa: navnPaa, uteNavn: uteNavn, antall: antall, lysTekst: lysTekst, finn: function (id) { return finn(id) || {}; }, GJOR: GJOR, DOR: DOR, endre: endre, send: send, laast: laast, kart: kart, nedtekst: nedtekst, d: function () { return d; }, nokkel: function () { return nokkel; }, vises: function () { return modus === 'sentral' && aktiv(); } }, T);
      ['touchstart', 'mousedown'].forEach(function (x) { document.addEventListener(x, ned, { passive: false }); });
      ['touchmove', 'mousemove'].forEach(function (x) { document.addEventListener(x, flyttes, { passive: false }); });
      ['touchend', 'mouseup'].forEach(function (x) { document.addEventListener(x, opp); });
      document.addEventListener('touchcancel', function () { drar = null; });
      document.addEventListener('click', klikk); document.addEventListener('keydown', klikk);
      setInterval(tikk, 250);
    },
    aktiv: aktiv, tegn: tegn, meny: meny,
    knapp: function () { return paa() ? h('button', { 'class': 'byttk', onclick: function () { visVelger('bytt'); } }, [(function () { var s = h('span'); s.innerHTML = ik('bytt'); return s.firstChild; })(), h('span', { 'class': 'fnavn', text: 'Bytt' })]) : null; },
    skjerm: function (v) { try { if (v !== undefined) { localStorage.setItem('fo-sentral', v ? 'paa' : 'av'); } } catch (e) { /* privat vindu */ } return !skjermAv(); },
    familien: function () { nokkel = null; if (modus !== 'familien') { modus = 'familien'; sist('familien'); } },
    /* Bildene kommer opp: når noen vekker skjermen, står Velgeren der */
    hviler: function () { if (paa() && T.st().control.back && !T.mobil()) { foreslatt = null; nokkel = null; modus = 'velger'; d = lager[kart()] || null; kilde = 'ro'; rom = null; fane = 'rom'; } },
    vaaken: function () { if (aktiv() && modus === 'velger') { kilde = 'kom'; aapnet = Date.now(); hentStyring(); T.tegn(); } }
  };
})();
