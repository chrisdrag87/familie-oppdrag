/* Hjemmesentral: dashbordet for de voksne, og den delte Velgeren. Tilstand, trykk og drag ligger i styring.js. Her tegnes alt.
   Flaten er 1024 x 748 eller større, og skaleres til skjermen. Telefoner og stående nettbrett får én spalte. Skrevet for Safari 12. */
window.SENTRAL = (function () {
  'use strict';
  var S, T, side = 'hjem', rom = null, lampe = null, kamera = null, holder = null, natt = '', bilder = {}, henter = {};
  var IK = {
    home: '<path d="M3 11l9-8 9 8M5 10v10h14V10M10 20v-6h4v6"/>',
    bulb: '<path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.3 1 2.1h5c0-.8.4-1.6 1-2.1A6 6 0 0 0 12 3z"/>',
    thermo: '<path d="M10 14.5V5a2 2 0 0 1 4 0v9.5a4 4 0 1 1-4 0z"/>',
    shield: '<path d="M12 3l8 3v6c0 5-3.5 8-8 9-4.5-1-8-4-8-9V6zM8.5 12l2.5 2.5L16 9.5"/>',
    camera: '<path d="M3 8h4l2-3h6l2 3h4v11H3zM12 11a3.5 3.5 0 1 0 0 7 3.5 3.5 0 0 0 0-7z"/>',
    calendar: '<path d="M4 6h16v14H4zM4 10h16M8 3v4M16 3v4"/>',
    music: '<path d="M9 18V5l11-2v13M9 18a3 3 0 1 1-6 0 3 3 0 0 1 6 0zM20 16a3 3 0 1 1-6 0 3 3 0 0 1 6 0z"/>',
    bolt: '<path d="M13 2L5 13h6l-1 9 8-11h-6z"/>',
    dots: '<path d="M5 12h.01M12 12h.01M19 12h.01" stroke-width="3.2"/>',
    sun: '<path d="M12 8a4 4 0 1 0 0 8 4 4 0 0 0 0-8zM12 2v2M12 20v2M2 12h2M20 12h2M5 5l1.5 1.5M17.5 17.5L19 19M19 5l-1.5 1.5M6.5 17.5L5 19"/>',
    moon: '<path d="M20 14.5A8 8 0 1 1 9.5 4a6.5 6.5 0 0 0 10.5 10.5z"/>',
    cloud: '<path d="M7 19a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 17.8 9 4.8 4.8 0 0 1 17.5 19z"/>',
    partly: '<path d="M8 3v1.5M3 8h1.5M4.6 4.6l1 1M11.4 4.6l-1 1M8 6.5a2.5 2.5 0 0 0-2 4M9.5 20a4 4 0 0 1-.4-8 5 5 0 0 1 9.6 1.3A3.6 3.6 0 0 1 18 20z"/>',
    rain: '<path d="M7 15a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 17.8 5 4.8 4.8 0 0 1 17.5 15zM8 18l-1 3M12 18l-1 3M16 18l-1 3"/>',
    snow: '<path d="M7 15a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 17.8 5 4.8 4.8 0 0 1 17.5 15zM8 19h.01M12 21h.01M16 19h.01M12 18h.01" stroke-width="2.6"/>',
    storm: '<path d="M7 14a4.5 4.5 0 0 1-.6-8.96A6 6 0 0 1 17.8 4 4.8 4.8 0 0 1 17.5 14zM12.5 14l-2 4h3l-2 4"/>',
    fog: '<path d="M3 8h18M5 12h14M3 16h18M7 20h10"/>',
    wind: '<path d="M3 9h10a3 3 0 1 0-3-3M3 14h14a3 3 0 1 1-3 3M3 19h6"/>',
    play: '<path d="M7 4l13 8-13 8z"/>',
    pause: '<path d="M7 4h4v16H7zM13 4h4v16h-4z"/>',
    next: '<path d="M5 5l10 7-10 7zM19 5v14"/>',
    prev: '<path d="M19 5L9 12l10 7zM5 5v14"/>',
    plus: '<path d="M12 5v14M5 12h14"/>',
    minus: '<path d="M5 12h14"/>',
    left: '<path d="M15 5l-7 7 7 7"/>',
    right: '<path d="M9 5l7 7-7 7"/>',
    close: '<path d="M5 5l14 14M19 5L5 19"/>',
    drop: '<path d="M12 3c3.5 4.5 6 7.5 6 11a6 6 0 0 1-12 0c0-3.5 2.5-6.5 6-11z"/>',
    pulse: '<path d="M3 12h4l3-7 4 14 3-7h4"/>',
    door: '<path d="M6 21V4h12v17M3 21h18M14 12h.01" stroke-width="2.4"/>',
    window: '<path d="M5 4h14v16H5zM12 4v16M5 12h14"/>',
    battery: '<path d="M3 8h16v8H3zM21 10v4M6 11v2"/>',
    sofa: '<path d="M5 11V8a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2v3M3 13a2 2 0 0 1 4 0v2h10v-2a2 2 0 0 1 4 0v5H3zM6 18v2M18 18v2"/>',
    tv: '<path d="M3 6h18v12H3zM8 21h8"/>',
    speaker: '<path d="M7 3h10v18H7zM12 15a2.5 2.5 0 1 0 0 .01M12 7h.01" stroke-width="2"/>',
    flame: '<path d="M12 3c1 4 5 5.5 5 10a5 5 0 0 1-10 0c0-2 1-3 2-4 0 2 1 2.5 2 2.5C11 9 11 6 12 3z"/>',
    clock: '<path d="M12 3a9 9 0 1 0 0 18 9 9 0 0 0 0-18zM12 7v5l3.5 2"/>',
    dish: '<path d="M15 5a7 7 0 1 0 0 14 7 7 0 0 0 0-14zM15 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6zM4 4v16M2 4v4a2 2 0 0 0 4 0V4"/>',
    check: '<path d="M4 12.5l5.5 5.5L20 6.5"/>',
    lock: '<path d="M6 11h12v10H6zM8.500 11V8a3.500 3.500 0 0 1 7 0v3M12 15v2.500"/>',
    swap: '<path d="M4 8h15M15 4l4 4-4 4M20 16H5M9 12l-4 4 4 4"/>',
    garage: '<path d="M3 21V9l9-5 9 5v12M7 21v-9h10v9M7 15h10M7 18h10"/>',
    ulast: '<path d="M6 11h12v10H6zM8.500 11V8a3.500 3.500 0 0 1 6.800-1.200M12 15v2.500"/>',
    gardin: '<path d="M3 4h18M5 4v16h14V4M5 8h14M5 12h14M5 16h14"/>',
    penn: '<path d="M4 20l1-4.500L16.500 4l3.500 3.500L8.500 19zM14 6.500l3.500 3.500"/>',
    mat: '<path d="M7 3v7a2.500 2.500 0 0 1-5 0V3M4.500 12.500V21M17 21v-8h-3c0-5 1-9 4-10v18z"/>'
  };
  var VAER = { sunny: ['sun', 'Sol'], 'clear-night': ['moon', 'Klart'], partlycloudy: ['partly', 'Delvis skyet'], cloudy: ['cloud', 'Skyet'], rainy: ['rain', 'Regn'], pouring: ['rain', 'Mye regn'], snowy: ['snow', 'Snø'], 'snowy-rainy': ['snow', 'Sludd'], fog: ['fog', 'Tåke'], hail: ['snow', 'Hagl'], lightning: ['storm', 'Torden'], 'lightning-rainy': ['storm', 'Torden og regn'], windy: ['wind', 'Vind'], 'windy-variant': ['wind', 'Vind'] };
  var FARGER = ['#ff5a4a', '#ff9d3c', '#ffd84d', '#6fdc6a', '#4fd6e0', '#5a8dff', '#a86bff', '#ff6fb5'];

  // ---------- flaten ----------
  function flate() {
    var W = innerWidth, H = innerHeight, bred = W > 760 && W > H * 1.05, s = bred ? Math.min(W / 1024, H / 748) : W > 520 ? W / 520 : 1;
    return { bred: bred, s: s, w: Math.round(W / s), h: Math.round(H / s) };
  }
  function ramme(f, inn, k) { return '<div class="sen ' + (f.bred ? 'bred' : 'smal') + (k ? ' ' + k : '') + '"><div class="flate" style="width:' + f.w + 'px;height:' + f.h + 'px' + (f.s === 1 ? '' : ';-webkit-transform:scale(' + f.s + ');transform:scale(' + f.s + ')') + '">' + inn + '</div></div>'; }

  // ---------- byggeklosser ----------
  function E(s) { return S.E(s); }
  function t(s) { return S.t(s); }
  function g(do_, id, v) { return S.gjor(do_, id, v); }
  function ic(n, k) { return '<svg class="ic ' + (k || '') + '" viewBox="0 0 24 24" aria-hidden="true">' + (IK[n] || IK.dots) + '</svg>'; }
  function tall(n, des) { return n === null || n === undefined ? '–' : T.t(n.toFixed(des || 0).replace('.', ',')); }
  function grad(n, des) { return n === null || n === undefined ? '–' : E(tall(n, des) + '°'); }
  function boks(x, y, w, h, inn, k, mer) { return '<div class="' + (k || 'pn') + '" style="left:' + x + 'px;top:' + y + 'px;width:' + w + 'px;height:' + h + 'px"' + (mer || '') + '>' + inn + '</div>'; }
  function hode(i, tekst, liten) { return '<div class="hd">' + ic(i) + '<span class="el">' + tekst + '</span>' + (liten ? '<small>' + liten + '</small>' : '') + '</div>'; }
  function rw(i, navn, verdi, k) { return '<div class="rw">' + ic(i) + '<span>' + t(navn) + '</span><b class="el ' + (k || '') + '">' + verdi + '</b></div>'; }
  function li(navn, verdi, k) { return '<div class="li"><span class="gr el">' + navn + '</span><b class="' + (k || '') + '">' + verdi + '</b></div>'; }
  function sl(do_, id, p, navn, k, mer) { return '<div class="sl ' + (k || '') + '" data-dra="h" data-do="' + do_ + '" data-id="' + E(id) + '"' + (mer || '') + ' role="slider" aria-label="' + E(navn) + '" aria-valuenow="' + Math.round(p) + '"><u></u><i style="width:' + p + '%"></i><b style="left:' + p + '%"></b></div>'; }
  function d() { return S.d(); }
  function alle(k) { var l = []; d().rooms.forEach(function (r) { r[k].forEach(function (x) { l.push([x, r]); }); }); return l; }
  function klokke() { return E(T.klokka(T.naa())); }
  function dato(n) { return t(T.DAGER[n.getDay()] + ' ' + n.getDate() + '. ' + T.MND[n.getMonth()]); }
  function ute() { var w = T.st().weather.now, r = d() && d().rooms.filter(function (x) { return x.out && x.temp !== null; })[0]; return r ? r.temp : w ? w.temperature : null; }
  function vaer(c) { return VAER[c] || ['cloud', 'Skyet']; }
  function lysPaa(n) { return n ? t(S.antall(n)) : t('Alle lys er av'); }
  function dorene() { return alle('doors').filter(function (x) { return x[0].kind !== 'gardin'; }); }
  function aapne() { return dorene().filter(function (x) { return x[0].ok && x[0].kind !== 'las' && x[0].state === 'apen'; }); }
  function ulaste() { return dorene().filter(function (x) { return x[0].ok && x[0].kind === 'las' && x[0].state !== 'last'; }); }
  function fullt(x) { return x[0].name.toLowerCase().indexOf(x[1].name.toLowerCase()) >= 0 || /^(ytterdør|inngangsdør|garasjeport|front door|garage)/i.test(x[0].name) ? x[0].name : S.navnPaa(x[1]) + ', ' + x[0].name.toLowerCase(); }

  // ---------- sidene som finnes ----------
  function sider() {
    var q = d(), av = q.pages_off, l = [['hjem', 'Hjem', 'home'], ['rom', 'Rom', 'sofa']];
    function til(n, navn, ikon, finnes) { if (finnes && av.indexOf(n) < 0) { l.push([n, navn, ikon]); } }
    til('sikkerhet', 'Sikkerhet', 'shield', dorene().length || alle('alarms').length);
    til('kamera', 'Kamera', 'camera', q.cameras.length || q.camera_login);
    til('vaer', 'Vær', 'partly', T.st().weather.now);
    til('strom', 'Strøm', 'bolt', q.power);
    til('musikk', 'Musikk', 'music', alle('media').length);
    til('kalender', 'Kalender', 'calendar', true);
    return l;
  }
  function meny(f) {
    var l = sider(), w, mer;
    if (!f.bred) {
      mer = l.length > 3; l = l.slice(0, 3); var her = l.some(function (x) { return x[0] === side; });
      if (mer) { l.push(['mer', 'Mer', 'dots']); }
      return '<div class="pnav">' + l.map(function (x) { return '<button class="' + (x[0] === side || (x[0] === 'mer' && !her) ? 'paa' : '') + '"' + g('sside', x[0]) + '>' + ic(x[2]) + '<span>' + t(x[1]) + '</span></button>'; }).join('') + '<button' + g('velger') + '>' + ic('swap') + '<span>' + t('Bytt') + '</span></button></div>';
    }
    l = l.concat([['rediger', 'Rediger', 'penn'], ['velger', 'Bytt', 'swap']]); w = f.w / l.length;
    return '<div class="nav" style="top:' + (f.h - 84) + 'px">' + l.map(function (x, i) { return '<button class="ni' + (x[0] === side ? ' paa' : '') + '" style="left:' + i * w + 'px;width:' + w + 'px"' + (x[0] === 'velger' ? g('velger') : g('sside', x[0])) + '>' + (x[0] === side ? '<svg class="nx" viewBox="0 0 114 84" preserveAspectRatio="none"><path d="M0 0H114L104 12V84H10V12Z" fill="#d9f8ff"/></svg>' : '') + '<span>' + ic(x[2]) + t(x[1]) + '</span></button>'; }).join('') + '</div>';
  }
  function topp(f, navn, midt) {
    if (!f.bred) { return '<div class="ptop"><b class="el">' + navn + '</b><span class="el">' + (midt || '') + '</span></div>'; }
    var w = f.w - 32, a = w / 2 - 264, b = w / 2 + 264;
    return '<div class="top" style="width:' + w + 'px"><svg width="' + w + '" height="48"><path d="M0 46.500H' + a + 'L' + (a + 18) + ' 32.500H' + (b - 18) + 'L' + b + ' 46.500H' + w + '" fill="none" stroke="#9beeff" stroke-opacity=".75" stroke-width="1.500"/></svg><b>' + navn + '</b><div class="s el" style="left:' + (w / 2 - 226) + 'px">' + (midt || '') + '</div><div class="k">' + (ute() === null ? '' : '<small>' + E(S.uteNavn()) + ' ' + grad(ute(), 0) + '</small>') + '<span id="klokke">' + klokke() + '</span></div></div>';
  }

  // ---------- hjem ----------
  function kw(w) { return w === null || w === undefined ? '' : w >= 1000 ? tall(w / 1000, 1) + '<small>kW</small>' : tall(w, 0) + '<small>W</small>'; }
  function neste() { var n = T.naa(), e = T.videre(T.iso(n), true).filter(function (x) { return !x.all_day && !x.private && Date.parse(x.start) > n; })[0]; return e || null; }
  /* 48 kvarter er tolv timer, altså en hel runde: hver strek står der klokka var da strømmen ble brukt */
  function ring(q) {
    var n = T.naa(), o, i, v, a, G = q && q.power && q.power.bars || [], mx = 3000, m = (n.getHours() % 12) * 60 + n.getMinutes(), e = neste(), sek = n.getSeconds();
    G.forEach(function (x) { if (x > mx) { mx = x; } });
    o = '<svg class="r1" width="432" height="432" viewBox="-216 -216 432 432"><circle r="200" fill="#0a4562" fill-opacity=".5"/><circle r="140" fill="#083c56" fill-opacity=".55" stroke="#9beeff" stroke-opacity=".85" stroke-width="1.500"/>';
    for (i = 0; i < 60; i += 1) { o += '<path transform="rotate(' + i * 6 + ')" d="M0 -' + (i % 5 ? 195 : 190) + 'V-201" stroke="' + (i % 5 ? '#c6eaf4' : '#d9f8ff') + '" stroke-opacity="' + (i % 5 ? .55 : 1) + '" stroke-width="' + (i % 5 ? 1 : 3) + '"/>'; }
    if (G.length) { for (i = 0; i < 48; i += 1) { if (G[i] === null) { continue; } v = Math.max(0, G[i]) / mx; a = (m - (47.5 - i) * 15) / 720 * 360; o += '<path transform="rotate(' + a.toFixed(1) + ')" d="M0 -145V-' + (147 + 40 * v).toFixed(1) + '" stroke="' + (i === 47 ? '#fff' : v > .66 ? '#ffd27a' : v > .4 ? '#d5f6d8' : '#86f4ff') + '" stroke-opacity="' + (i === 47 ? 1 : (.45 + .5 * i / 48).toFixed(2)) + '" stroke-width="9"/>'; } }
    else { o += '<path transform="rotate(' + m / 2 + ')" d="M0 -147V-184" stroke="#fff" stroke-width="7" stroke-linecap="round"/>'; }
    return '<div class="uring">' + o + '</svg><svg class="r2" style="-webkit-animation-delay:-' + sek + 's;animation-delay:-' + sek + 's" width="432" height="432" viewBox="-216 -216 432 432"><circle r="211" fill="none" stroke="#9beeff" stroke-opacity=".45" stroke-width="1.500"/><path d="M-105.500 -182.700A211 211 0 0 1 0 -211" fill="none" stroke="#86f4ff" stroke-width="4" stroke-linecap="round"/><circle cy="-211" r="5" fill="#fff"/></svg><div class="rc"><div class="tid' + (T.klokka(n).length > 5 ? ' lang' : '') + '" id="klokke">' + klokke() + '</div><div class="dt">' + dato(n) + '</div>' + (q && q.power && q.power.now !== null ? '<div class="pow">' + kw(q.power.now) + '</div>' : e ? '<div class="nes el">' + E(e.title) + ' ' + E(T.kl(e.start)) + '</div>' : '') + '</div></div>';
  }
  function hjorner(q) {  // tall rundt klokka: stua, lufta, fukten og strømmen
    var R = q.rooms.filter(function (r) { return !r.out; }), s = R.filter(function (r) { return stua(r) && r.temp !== null; })[0] || R.filter(function (r) { return r.temp !== null; })[0], c = R.filter(function (r) { return r.co2 !== null; })[0], f = s && s.hum !== null ? s : R.filter(function (r) { return r.hum !== null; })[0], ut = [];
    ut.push(s ? '<b>' + grad(s.temp) + '</b><span class="el">' + E(s.name) + '</span>' : '');
    ut.push(c ? '<b class="' + luft(c.co2)[0] + '">' + c.co2 + '</b><span class="el">CO₂ ' + t(luft(c.co2)[1]).toLowerCase() + '</span>' : ute() !== null ? '<b>' + grad(ute()) + '</b><span>' + E(S.uteNavn()) + '</span>' : '');
    ut.push(f ? '<b>' + Math.round(f.hum) + '<small> %</small></b><span>' + t('Fukt') + '</span>' : '');
    ut.push(q.power && q.power.today !== null ? '<b>' + tall(q.power.today, q.power.today < 10 ? 1 : 0) + '<small> kWh</small></b><span>' + t('I dag') + '</span>' : '');
    return ut;
  }
  function luft(n) { return n >= 1200 ? ['bad', 'Dårlig'] : n >= 800 ? ['warn', 'Moderat'] : ['', 'Bra']; }
  function vaerboks(f) {
    var st = T.st(), w = st.weather.now, n = T.naa(), H = st.weather.hours.filter(function (x) { return Date.parse(x.time) > n.getTime(); }), i = T.iso(n), dag = (st.weather.days || []).filter(function (x) { return x.date === i; })[0], l = [], k;
    for (k = 0; k < H.length && l.length < 5; k += 3) { l.push(H[k]); }
    return '<div class="wt">' + ic(vaer(w.condition)[0]) + '<b>' + grad(w.temperature) + '</b><div><strong>' + t(vaer(w.condition)[1]) + '</strong>' + (dag && dag.low !== null ? E(tall(dag.low) + '° / ' + tall(dag.high) + '°') : '') + '</div></div>' + (l.length ? '<div class="wr">' + l.map(function (x) { return '<div>' + E(T.to(new Date(x.time).getHours())) + ic(vaer(x.condition)[0]) + '<b>' + grad(x.temperature) + '</b></div>'; }).join('') + '</div>' : '');
  }
  function middagboks() { var n = T.naa(), i = T.iso(n), m = T.st().dinners[i], x = T.st().dinners[T.iso(T.pluss(n, 1))]; return hode('mat', t('Middag')) + '<div class="stort">' + (m && m.name ? E(m.name) : t('Ikke bestemt')) + '</div><div class="mut">' + (m && m.name ? t('Kl.') + ' ' + E(T.middagTid(i)) : '') + '</div>' + (x && x.name ? '<div class="rw"><span>' + t('I morgen') + '</span><b class="el">' + E(x.name) + '</b></div>' : ''); }
  function styr(x, k) {
    function kn(i, do_, navn, vis, kl) { return vis ? '<button class="rnd ' + (kl || '') + '" aria-label="' + t(navn) + '"' + g(do_, x.id) + '>' + ic(i) + '</button>' : ''; }
    return '<div class="styr ' + (k || '') + '">' + kn('prev', 'forrige', 'Forrige sang', x.previous) + kn(x.state === 'spiller' ? 'pause' : 'play', 'spill', x.state === 'spiller' ? 'Pause' : 'Spill', x.play, 'big') + kn('next', 'neste', 'Neste sang', x.next) + '</div>';
  }
  function volum(x) { return x.volume === null || x.state === 'av' ? '' : '<div class="volr">' + ic('speaker') + sl('volum', x.id, x.volume, T.t('Lydstyrke')) + '<span data-vol="' + E(x.id) + '">' + x.volume + ' %</span></div>'; }
  function spilleren() { var l = alle('media'); return l.filter(function (x) { return x[0].state === 'spiller'; })[0] || l.filter(function (x) { return x[0].state === 'pause'; })[0] || l[0] || null; }
  function musikkboks(p) { var x = p[0]; return hode('speaker', E(fullt(p))) + '<div class="sang el">' + (x.title ? E(x.title) : t(x.state === 'av' ? 'Stille' : x.state === 'pause' ? 'Pause' : 'Spiller')) + '</div><div class="mut el">' + (x.artist ? E(x.artist) : '&nbsp;') + '</div>' + styr(x) + volum(x); }
  function husrader(maks) {
    var q = d(), l = [], a = aapne(), u = ulaste(), las = dorene().filter(function (x) { return x[0].kind === 'las'; }), bev = q.rooms.filter(function (r) { return r.motion; }), al = alle('alarms').filter(function (x) { return x[0].on; }), dor = dorene().filter(function (x) { return x[0].kind !== 'las'; }), kl = T.st().house || [];
    al.forEach(function (x) { l.push(rw('flame', ALARM[x[0].kind], E(S.navnPaa(x[1])), 'bad')); });
    if (alle('lights').length) { l.push(rw('bulb', 'Lys på', String(q.on), q.on ? 'gold' : '')); }
    if (dor.length) { l.push(rw('door', 'Åpent', a.length ? (a.length > 1 ? String(a.length) : E(fullt(a[0]))) : t('Alt lukket'), a.length ? 'warn' : 'ok')); }
    if (las.length) { l.push(rw('lock', 'Låser', u.length ? (u.length > 1 ? t(u.length + ' ulåst') : E(fullt(u[0]))) : t('Låst'), u.length ? 'warn' : 'ok')); }
    if (kl.length) { l.push(rw('check', 'Klar', E(T.t(kl[0].name)), 'gold')); }
    if (q.batteries.length) { l.push(rw('battery', 'Batterier', t(q.batteries.length === 1 ? '1 lavt' : q.batteries.length + ' lave'), 'warn')); }
    if (q.rooms.some(function (r) { return r.motion !== null; })) { l.push(rw('pulse', 'Bevegelse', bev.length ? (bev.length > 1 ? t(bev.length + ' rom') : E(S.navnPaa(bev[0]))) : t('Ingen'))); }
    return l.slice(0, maks);
  }
  var ALARM = { royk: 'Røyk', gass: 'Gass', vann: 'Vann på gulvet' };
  function folk() {
    var l = T.st().people.filter(function (p) { return !p.kid; }).slice(0, 2);
    return l.length ? '<div class="pp">' + l.map(function (p) { var h = p.where || (p.home === true ? 'Hjemme' : p.home === false ? 'Borte' : ''); return '<div class="persn"><div class="av' + (p.home ? ' home' : '') + '">' + (p.photo ? T.hode(p).outerHTML : E(p.name.charAt(0))) + '</div><div class="gr"><b class="el">' + E(p.name) + '</b><span class="el">' + (h ? t(h) : '') + '</span></div></div>'; }).join('') + '</div>' : '';
  }
  function husboks() { var p = folk(); return p + husrader(p ? 4 : 5).join(''); }
  function planer(maks) {
    var n = T.naa(), l = [], i;
    for (i = 0; i < 7 && l.length < maks; i += 1) { var dag = T.pluss(n, i), x = T.videre(T.iso(dag), i === 0); x.forEach(function (e) { l.push([i, dag, e]); }); }
    return l.slice(0, maks);
  }
  function naar(i, dag, e) { return i === 0 ? (e.all_day ? t('I dag') : E(T.kl(e.start))) : i === 1 ? t('I morgen') : t(T.stor(T.DAGER[dag.getDay()]).slice(0, 3)); }
  function hvem(e) { return e.alle ? '' : e.people.map(function (id) { var p = T.person(id); return p ? E(p.name) : ''; }).filter(Boolean).slice(0, 2).join(', '); }
  function avtaleboks() { var l = planer(4); return hode('calendar', t('Avtaler')) + (l.length ? l.map(function (x) { return '<div class="rw avt2"><em>' + naar(x[0], x[1], x[2]) + '</em><span class="el gr">' + E(x[2].title) + '</span><b class="el">' + hvem(x[2]) + '</b></div>'; }).join('') : '<p class="tomt">' + t('Ingen flere planer i dag') + '</p>'); }
  function kamerabilde(c) { return '<div class="kam" data-kam="' + E(c.id) + '">' + (bilder[c.id] && bilder[c.id].url ? '<img src="' + bilder[c.id].url + '" alt="">' : '<p>' + t(bilder[c.id] && bilder[c.id].feil ? 'Får ikke bilde fra kameraet' : 'Henter bildet …') + '</p>') + '<span class="kamn"><i></i>' + E(c.name) + '</span></div>'; }
  function romflis(r, stil) {
    return '<button class="rm' + (r.on ? ' lit' : '') + '" style="' + stil + '"' + g('srom', r.id) + '><span class="n el">' + E(S.navnPaa(r)) + '</span><span class="t">' + (r.temp === null ? (r.on ? '' : t(r.lights.length ? 'Av' : '')) : grad(r.temp, 1)) + '</span>' + (r.motion ? '<i class="mo"></i>' : '') + '<span class="x">' + (r.doors.some(function (x) { return x.ok && x.state === 'apen' && x.kind !== 'gardin'; }) ? ic('door') : '') + (r.on ? ic('bulb') + r.on : '') + '</span></button>';
  }
  function nattflis(stil) { return '<button class="rm hold" style="' + stil + '" data-hold="1"' + g('snatt') + '><i class="hf"></i><span class="n">' + t('God natt') + '</span><span class="t tx">' + t(natt || 'Hold inne') + '</span></button>'; }
  function hjem(f, bilde) {
    var q = d(), pw = Math.round(280 + (f.w - 1024) * .3), x2 = f.w - 16 - pw, rx = f.w / 2 - 216, H = hjorner(q), p = spilleren(), w = T.st().weather.now, o, l, per, rader, sone = f.h - 84 - 474 - 12, hoy, i, kam = q.corner === 'kamera' && q.cameras[0], maks = f.w > 1180 ? 14 : 12;
    if (!f.bred) { return phjem(f); }
    o = boks(16, 16, pw, 214, w ? vaerboks(f) : middagboks(), 'pn', w ? g('sside', 'vaer') : '') + boks(16, 240, pw, 222, p ? musikkboks(p) : w ? middagboks() : hode('music', t('Musikk')) + '<p class="tomt">' + t('Ingen høyttalere er med') + '</p>') +
      '<div class="ringp" style="left:' + rx + 'px;top:22px">' + ring(q) + '</div>' + [[rx + 6, 18, ''], [rx + 326, 18, ' rgt'], [rx + 6, 410, ''], [rx + 326, 410, ' rgt']].map(function (c, j) { return H[j] ? '<div class="cr' + c[2] + '" style="left:' + c[0] + 'px;top:' + c[1] + 'px">' + H[j] + '</div>' : ''; }).join('') +
      boks(x2, 16, pw, 214, husboks(), 'pn', sider().some(function (s) { return s[0] === 'sikkerhet'; }) ? g('sside', 'sikkerhet') : '') + (kam ? boks(x2, 240, pw, 222, kamerabilde(kam), 'pn pkam', g('sside', 'kamera')) : boks(x2, 240, pw, 222, avtaleboks(), 'pn', g('sside', 'kalender')));
    l = q.rooms.length + 1 > maks ? q.rooms.slice(0, maks - 2) : q.rooms.slice();
    var fliser = l.map(function (r) { return function (s) { return romflis(r, s); }; });
    if (l.length < q.rooms.length) { fliser.push(function (s) { return '<button class="rm" style="' + s + '"' + g('sside', 'rom') + '><span class="n">' + t('Flere rom') + '</span><span class="t tx">' + (q.rooms.length - l.length) + '</span></button>'; }); }
    if (alle('lights').length) { fliser.push(nattflis); }
    rader = fliser.length > 6 ? 2 : 1; per = Math.ceil(fliser.length / rader); hoy = Math.floor((sone - (rader - 1) * 10) / rader);
    o += '<div class="abs" style="left:16px;top:474px;width:' + (f.w - 32) + 'px;height:' + sone + 'px">';
    for (i = 0; i < fliser.length; i += 1) { var rad = Math.floor(i / per), n = rad ? fliser.length - per : Math.min(per, fliser.length), b = (f.w - 32 - (n - 1) * 10) / n; o += fliser[i]('left:' + (i % per) * (b + 10) + 'px;top:' + rad * (hoy + 10) + 'px;width:' + b + 'px;height:' + hoy + 'px'); }
    return o + '</div>' + (bilde ? '' : '');
  }
  function phjem(f) {
    var q = d(), H = hjorner(q), p = spilleren(), w = T.st().weather.now, s = Math.min(.662, (f.w - 104) / 432), R = 432 * s;
    return '<div class="rull" data-rull="hjem"><div class="ptopp" style="height:' + (R + 24) + 'px"><div class="ringp" style="left:' + (f.w - R) / 2 + 'px;top:12px;-webkit-transform:scale(' + s + ');transform:scale(' + s + ')">' + ring(q) + '</div>' + [['left:14px;top:14px', ''], ['right:14px;top:14px', ' rgt'], ['left:14px;bottom:2px', ''], ['right:14px;bottom:2px', ' rgt']].map(function (c, j) { return H[j] ? '<div class="cr' + c[1] + '" style="' + c[0] + '">' + H[j] + '</div>' : ''; }).join('') + '</div>' +
      '<div class="pn fl"' + g('sside', 'sikkerhet') + '>' + husboks() + '</div><div class="pfl">' + q.rooms.map(function (r) { return romflis(r, ''); }).join('') + (alle('lights').length ? nattflis('') : '') + '</div>' + (p ? '<div class="pn fl">' + musikkboks(p) + '</div>' : '') + (w ? '<div class="pn fl">' + vaerboks(f) + '</div>' : '') + '<div class="pn fl"' + g('sside', 'kalender') + '>' + avtaleboks() + '</div></div>';
  }

  // ---------- rom ----------
  function lys(x) {
    var na = !x.ok, farge = !na && (x.ct || x.rgb);
    return '<div class="lt' + (na ? ' na' : x.on ? ' lit' : '') + (x.dim && !na ? ' dimb' : '') + (farge ? ' cl' : '') + (lampe === x.id ? ' sel' : '') + '"><button class="lk" aria-pressed="' + x.on + '"' + g('veksle', x.id) + '>' + ic('bulb', 'm') + '<span class="n el">' + E(x.name) + '</span><span class="p" data-tall="' + E(x.id) + '">' + E(S.lysTekst(x)) + '</span>' + (x.dim || na ? '' : '<i class="sw2"></i>') + '</button>' +
      (x.dim && !na ? '<div class="ds">' + sl('nivaa', x.id, x.pct, x.name) + '</div>' : '') + (farge ? '<button class="cb" aria-label="' + t('Farge') + '"' + g('slampe', x.id) + '><i style="background:' + (x.on && x.color ? x.color : 'transparent') + '"></i></button>' : '') + '</div>';
  }
  function farge(x) {
    var o = '<div class="fargeb">';
    if (x.ct) { var c = x.ct[2] === null ? Math.round((x.ct[0] + x.ct[1]) / 2) : x.ct[2], p = Math.max(0, Math.min(100, (c - x.ct[0]) / (x.ct[1] - x.ct[0]) * 100)); o += '<div class="fr"><span class="lab el">' + E(x.name) + ', ' + t('varme i lyset') + '</span>' + sl('varme', x.id, p, T.t('Varme i lyset'), 'ct', ' data-min="' + x.ct[0] + '" data-max="' + x.ct[1] + '"') + '<b class="val" data-ct="' + E(x.id) + '">' + (x.ct[2] === null ? '' : c + ' K') + '</b></div>'; }
    if (x.rgb) { o += '<div class="fr"><span class="lab el">' + E(x.name) + ', ' + t('farge') + '</span><span class="pal">' + FARGER.map(function (q) { return '<button aria-label="' + t('Farge') + '" style="background:' + q + '"' + (x.color === q ? ' class="paa"' : '') + g('sfarge', x.id + '|' + q) + '></button>'; }).join('') + '</span></div>'; }
    return o + '</div>';
  }
  function info(navn, verdi, under, k) { return '<div class="ri"><span class="el">' + navn + '</span><b class="' + (k || '') + '">' + verdi + '</b><small class="el">' + (under || '') + '</small></div>'; }
  function varme(x) {
    return '<div class="ri w"><span class="el">' + E(x.name) + '</span><b data-tall="' + E(x.id) + '">' + (x.target === null ? t('Av') : grad(x.target, x.target % 1 ? 1 : 0)) + '</b><small class="el">' + (!x.ok ? t('Uten kontakt') : t(S.GJOR[x.doing]) + (x.now === null ? '' : ', ' + t(tall(x.now, x.now % 1 ? 1 : 0) + '° nå'))) + '</small>' + (x.set && x.ok ? '<button class="rnd m1" aria-label="' + t('Kaldere') + '"' + g('trinn', x.id, -1) + '>' + ic('minus') + '</button><button class="rnd m2" aria-label="' + t('Varmere') + '"' + g('trinn', x.id, 1) + '>' + ic('plus') + '</button>' : '') + '</div>';
  }
  function dor(p, medRom) {
    var x = p[0], k = '', ikon = x.kind === 'las' ? (x.state === 'last' ? 'lock' : 'ulast') : { dor: 'door', vindu: 'window', port: 'garage', gardin: 'gardin' }[x.kind], obs = x.ok && (x.state === 'ulast' || x.state === 'feil' || (x.state === 'apen' && x.kind !== 'gardin'));
    function kn(navn, do_, kl) { return '<button class="kb ' + (kl || '') + '"' + g(do_, x.id) + '>' + t(navn) + '</button>'; }
    if (x.ok && x.kind === 'las') { k = x.state === 'last' ? kn('Lås opp', 'apne', 'alt') : kn('Lås', 'las'); }
    if (x.ok && x.kind === 'port') { k = x.state === 'apen' ? kn('Lukk', 'lukk') : kn('Åpne', 'apne', 'alt'); }
    if (x.ok && x.kind === 'gardin') { k = kn('Opp', 'apne', 'alt') + kn('Stopp', 'stopp', 'alt') + kn('Ned', 'lukk', 'alt'); }
    return '<div class="sik">' + ic(ikon, 'sto') + '<div class="gr"><strong class="el">' + E(medRom ? fullt(p) : x.name) + '</strong><span class="' + (!x.ok ? 'mut' : obs ? 'warn' : 'ok') + '">' + t(x.ok ? S.DOR[x.state] : 'Uten kontakt') + '</span></div>' + (k ? '<div class="kbs">' + k + '</div>' : '') + '</div>';
  }
  function musikk(p, medRom) { var x = p[0]; return '<div class="mus"><div class="gr">' + hode('speaker', E(medRom ? fullt(p) : x.name)) + '<div class="sang el">' + (x.title ? E(x.title) : t(x.state === 'av' ? 'Stille' : x.state === 'pause' ? 'Pause' : 'Spiller')) + '</div>' + (x.artist ? '<div class="mut el">' + E(x.artist) + '</div>' : '') + '</div>' + styr(x, 'linjert') + volum(x) + '</div>'; }
  function valgtRom() { var R = d().rooms; return R.filter(function (r) { return r.id === rom; })[0] || R.filter(stua)[0] || R[0]; }
  function stua(r) { return /stue|living|lounge/i.test(r.name); }
  function rominn(r) {
    var o = '', x = r.lights.filter(function (l) { return l.id === lampe && l.ok; })[0];
    o += '<div class="ris">' + (r.temp === null ? '' : info(t('Temperatur'), grad(r.temp, 1), r.hum === null ? '' : t(Math.round(r.hum) + ' % fukt'))) + (r.co2 === null ? '' : info('CO₂', String(r.co2), 'ppm, ' + t(luft(r.co2)[1]).toLowerCase(), luft(r.co2)[0])) + r.heat.map(varme).join('') + (r.motion === null ? '' : info(t('Bevegelse'), t(r.motion ? 'Ja' : 'Nei'))) + r.alarms.map(function (a) { return info(E(a.name), t(!a.ok ? '–' : a.on ? 'Varsler' : 'OK'), '', a.on ? 'bad' : a.ok ? 'ok' : ''); }).join('') + '</div>';
    if (r.lights.length > 1) { o += '<div class="alt"><button class="kb alt"' + g(r.on ? 'rom_av' : 'rom_pa', r.id) + '>' + t(r.on ? 'Slå av alle her' : 'Slå på alle her') + '</button></div>'; }
    o += '<div class="lts">' + r.lights.map(lys).join('') + '</div>' + (x ? farge(x) : '');
    return o + r.media.map(function (m) { return musikk([m, r]); }).join('') + (r.doors.length ? '<div class="siks">' + r.doors.map(function (q) { return dor([q, r]); }).join('') + '</div>' : '');
  }
  function romside(f) {
    var q = d(), r = valgtRom(), n = lysPaa(q.on);
    if (!r) { return tom(f); }
    if (!f.bred) { return topp(f, E(S.navnPaa(r)), n) + '<div class="ro" data-rull="chips">' + q.rooms.map(function (x) { return '<button class="chip' + (x === r ? ' paa' : '') + (x.on ? ' tent' : '') + '"' + g('srom', x.id) + '>' + E(S.navnPaa(x)) + '</button>'; }).join('') + '</div><div class="rull unna" data-rull="rom-' + E(r.id) + '">' + rominn(r) + '</div>'; }
    return topp(f, t('Rom'), n) + '<div class="rls" data-rull="liste" style="height:' + (f.h - 84 - 76) + 'px">' + q.rooms.map(function (x) { return '<button class="rl' + (x === r ? ' paa' : '') + '"' + g('srom', x.id) + '><span class="gr el">' + E(S.navnPaa(x)) + '</span><b>' + (x.temp === null ? '' : grad(x.temp)) + '</b><i class="dt' + (x.on ? ' y' : '') + '">' + (x.on || '') + '</i></button>'; }).join('') + '</div><div class="ri0" data-rull="rom-' + E(r.id) + '" style="width:' + (f.w - 260) + 'px;height:' + (f.h - 84 - 76) + 'px">' + rominn(r) + '</div>';
  }
  function tom(f) { return topp(f, t('Rom'), '') + '<div class="tomside"><p>' + t('Ingen ting er valgt ennå.') + '</p><button class="kb"' + g('sside', 'rediger') + '>' + t('Velg hva som skal vises') + '</button></div>'; }

  // ---------- de andre sidene ----------
  function flyt(f, navn, midt, inn, id) { return topp(f, navn, midt) + '<div class="' + (f.bred ? 'inn0' : 'rull unna') + '" data-rull="' + id + '" style="' + (f.bred ? 'width:' + (f.w - 32) + 'px;height:' + (f.h - 84 - 76) + 'px' : '') + '">' + inn + '</div>'; }
  function to(a, b) { return '<div class="tospalt"><div>' + a + '</div><div>' + b + '</div></div>'; }
  var SKJEDDE = { las: { last: 'ble låst', ulast: 'ble låst opp', feil: 'satte seg fast' }, dor: { apen: 'ble åpnet', lukket: 'ble lukket' }, vindu: { apen: 'ble åpnet', lukket: 'ble lukket' }, port: { apen: 'ble åpnet', lukket: 'ble lukket' } };
  function sikkerhet(f) {
    var q = d(), a = aapne(), u = ulaste(), D = dorene().slice().sort(function (x, y) { var o = { las: 0, port: 1, dor: 2, vindu: 3 }; return o[x[0].kind] - o[y[0].kind]; }), n = T.naa(), al = alle('alarms'), bev = q.rooms.filter(function (r) { return r.motion !== null; });
    var h1 = q.events.map(function (e) { var x = new Date(e.at), i = T.iso(x) === T.iso(n); var her = dorene().filter(function (q0) { return q0[0].id === e.id; })[0]; return li(E(her ? fullt(her) : e.name) + ' <span class="mut">' + t(SKJEDDE[e.kind][e.state] || '') + '</span>', (i ? '' : t('I går') + ' ') + E(T.kl(e.at))); }).join('');
    var h2 = al.map(function (x) { return li(E(x[0].name) + (x[0].name.toLowerCase().indexOf(x[1].name.toLowerCase()) >= 0 ? '' : ' <span class="mut">' + E(S.navnPaa(x[1])) + '</span>'), t(!x[0].ok ? 'Uten kontakt' : x[0].on ? 'Varsler' : 'OK'), x[0].on ? 'bad' : x[0].ok ? 'ok' : 'warn'); }).join('') + (bev.length ? li(t('Bevegelse'), bev.filter(function (r) { return r.motion; }).map(function (r) { return E(S.navnPaa(r)); }).slice(0, 3).join(', ') || t('Ingen')) : '') + q.batteries.map(function (b) { return li(E(b.name) + ' <span class="mut">' + t('batteri') + '</span>', b.pct === null ? t('Lavt') : b.pct + ' %', 'warn'); }).join('');
    return flyt(f, t('Sikkerhet'), u.length ? t('Noe er ulåst') : a.length ? t('Noe er åpent') : t('Alt er lukket'), '<div class="siks">' + D.map(function (x) { return dor(x, true); }).join('') + '</div>' + to(h1 ? '<div class="fp">' + hode('clock', t('Siste hendelser')) + h1 + '</div>' : '', h2 ? '<div class="fp">' + hode('flame', t('Varslere')) + h2 + '</div>' : ''), 'sikk');
  }
  function kamerside(f) {
    var l = d().cameras, x = l.filter(function (c) { return c.id === kamera; })[0];
    if (!l.length) { return flyt(f, t('Kamera'), '', '<div class="tomside"><p>' + t('Logg inn i Home Assistant på denne skjermen for å se kameraene.') + '</p></div>', 'kam'); }
    if (x) { return '<button class="stortkam" aria-label="' + t('Tilbake') + '" style="height:' + (f.h - (f.bred ? 84 : 74)) + 'px"' + g('skam', '') + '>' + kamerabilde(x) + '</button>'; }
    return flyt(f, t('Kamera'), '', '<div class="kams k' + (f.bred ? Math.min(3, Math.ceil(Math.sqrt(l.length))) : 1) + '">' + l.map(function (c) { return '<button' + g('skam', c.id) + '>' + kamerabilde(c) + '</button>'; }).join('') + '</div>', 'kam');
  }
  function vaerside(f) {
    var st = T.st(), w = st.weather.now, n = T.naa(), H = st.weather.hours.filter(function (x) { return Date.parse(x.time) > n.getTime() - 1800000; }).slice(0, f.bred ? 12 : 10), D = (st.weather.days || []).slice(0, 7), ned = D.some(function (x) { return x.rain !== null && x.rain !== undefined; });
    return flyt(f, t('Vær'), t(vaer(w.condition)[1]), '<div class="fp stv">' + ic(vaer(w.condition)[0]) + '<b>' + grad(w.temperature) + '</b><div><strong>' + t(vaer(w.condition)[1]) + '</strong>' + (w.wind ? '<span>' + t('Vind ' + w.wind.speed + ' ' + w.wind.unit) + '</span>' : '') + '</div></div>' + (H.length ? '<div class="fp tm">' + H.map(function (x) { return '<div>' + E(T.to(new Date(x.time).getHours())) + ic(vaer(x.condition)[0]) + '<b>' + grad(x.temperature) + '</b><small>' + (x.rain ? tall(x.rain, 1) + ' mm' : '') + '</small></div>'; }).join('') + '</div>' : '') + '<div class="fp">' + D.map(function (x, i) { return '<div class="li"><span class="dg">' + t(i === 0 && x.date === T.iso(n) ? 'I dag' : T.stor(T.DAGER[T.fraIso(x.date).getDay()])) + '</span>' + ic(vaer(x.condition)[0]) + '<span class="gr el vt">' + t(vaer(x.condition)[1]) + '</span>' + (ned ? '<span class="mut mm">' + (x.rain ? tall(x.rain, 1) + ' mm' : '') + '</span>' : '') + '<b>' + (x.low === null ? '' : grad(x.low) + ' / ') + grad(x.high) + '</b></div>'; }).join('') + '</div>', 'vaer');
  }
  function stromside(f) {
    var p = d().power, G = p.bars, mx = 1000, n = T.naa(), w = f.bred ? f.w - 32 - 36 : f.w - 24 - 28, H = f.bred ? 330 : 220, b, o = '', i, kvart = Math.floor(n.getTime() / 900000) * 900000, snitt, l = G.filter(function (x) { return x !== null; });
    l.forEach(function (x) { mx = Math.max(mx, x); }); mx = Math.ceil(mx / 1000) * 1000; b = (w - 44) / 48; snitt = l.length ? l.reduce(function (a, x) { return a + x; }, 0) / l.length : null;
    for (i = 0; i <= mx / 1000; i += Math.max(1, Math.round(mx / 4000))) { var y = 10 + (H - 40) * (1 - i * 1000 / mx); o += '<path d="M44 ' + y + 'H' + w + '" stroke="#9beeff" stroke-opacity=".25"/><text x="0" y="' + (y + 6) + '">' + i + ' kW</text>'; }
    G.forEach(function (x, j) { var at = new Date(kvart - (47 - j) * 900000), X = 44 + j * b; if (x !== null) { var h = Math.max(1, (H - 40) * Math.max(0, x) / mx); o += '<rect x="' + (X + 1).toFixed(1) + '" y="' + (10 + H - 40 - h).toFixed(1) + '" width="' + (b - 2).toFixed(1) + '" height="' + h.toFixed(1) + '" fill="' + (x > mx * .66 ? '#ffd27a' : '#86f4ff') + '"/>'; } if (!at.getMinutes() && at.getHours() % (f.bred ? 2 : 3) === 0) { o += '<text x="' + X.toFixed(1) + '" y="' + (H - 6) + '">' + E(T.to(at.getHours())) + '</text>'; } });
    return flyt(f, t('Strøm'), '', '<div class="sts">' + (p.now === null ? '' : '<div class="st"><span>' + t('Nå') + '</span><b class="pow">' + kw(p.now) + '</b></div>') + (p.today === null ? '' : '<div class="st"><span>' + t('I dag') + '</span><b>' + tall(p.today, 1) + '<small>kWh</small></b></div>') + (snitt === null ? '' : '<div class="st"><span>' + t('Snitt 12 timer') + '</span><b>' + kw(Math.round(snitt)) + '</b></div>') + '</div>' + (l.length ? '<div class="fp">' + hode('bolt', t('Siste tolv timer')) + '<svg class="graf" width="' + w + '" height="' + H + '">' + o + '</svg></div>' : '<p class="tomt">' + t('Grafen kommer når Home Assistant har lagret noen timer med strøm.') + '</p>'), 'strom');
  }
  function musikkside(f) { return flyt(f, t('Musikk'), '', alle('media').map(function (x) { return musikk(x, true); }).join(''), 'mus'); }
  function kalenderside(f) {
    var n = T.naa(), o = '', i;
    for (i = 0; i < 7; i += 1) { var dag = T.pluss(n, i), l = T.videre(T.iso(dag), i === 0), m = T.st().dinners[T.iso(dag)]; o += '<div class="fp kald"><div class="kd"><b>' + t(i === 0 ? 'I dag' : i === 1 ? 'I morgen' : T.stor(T.DAGER[dag.getDay()])) + '</b><span>' + t(dag.getDate() + '. ' + T.MND[dag.getMonth()]) + '</span></div><div class="gr">' + l.map(function (e) { return '<div class="ke"><em>' + (e.all_day ? t('Hele dagen') : E(T.kl(e.start))) + '</em><span class="gr el">' + E(e.title) + '</span><b class="el">' + hvem(e) + '</b></div>'; }).join('') + (m && m.name ? '<div class="ke mid"><em>' + ic('mat') + '</em><span class="gr el">' + E(m.name) + '</span></div>' : '') + (!l.length && !(m && m.name) ? '<div class="ke mut">' + t('Ingen planer') + '</div>' : '') + '</div></div>'; }
    return flyt(f, t('Kalender'), dato(n), o, 'kal');
  }
  function merside(f) { return flyt(f, t('Mer'), '', '<div class="mers">' + sider().slice(3).concat([['rediger', 'Rediger', 'penn']]).map(function (x) { return '<button class="mer1"' + g('sside', x[0]) + '>' + ic(x[2]) + '<span>' + t(x[1]) + '</span>' + ic('right') + '</button>'; }).join('') + '</div>', 'mer'); }

  // ---------- den delte Velgeren ----------
  var DEL = { huset: ['Fredoka', '#c4342d', '#fff', '#fffdf5', '#c4342d'], kjoleskapet: ['Lapp', '#f8dd72', '#24443f', '#d8e8e4', ''], fargene: ['Bricolage', '#ffc928', '#14110f', '#fff', '#14110f'], dognet: ['RedHat', '#2c2f63', '#fff', '#1a1c45', '#fff'], linja: ['Familjen', '#cfdfdf', '#13282d', '#f4f8f8', '#13282d'] }, NAVN = { familien: 'Familien', styring: 'Styring', sentral: 'Hjemmesentral' };
  function klipp(f, a, b, c, e, k) { k = k || 1; a *= k; b *= k; c *= k; e *= k; var p = 'polygon(' + (f.bred ? a + 'px 0,' + b + 'px 0,' + c + 'px 100%,' + e + 'px 100%' : '0 ' + a + 'px,100% ' + b + 'px,100% ' + c + 'px,0 ' + e + 'px') + ')'; return p; }
  function velger(rot, v, valg, igjen, familie, styring) {
    var f = flate(), Q = DEL[T.drakt], bh = f.bred ? Math.round(f.h * .323) : 0, n = valg.length, o = '', kl = T.klokka(T.naa()).split(':'), skjult = S.laast(), q = d(), strek = '', lag = [], mini = [];
    function tekst(hv) {
      var l = hv === 'familien' ? [t(v.plan), v.husk ? t(v.husk) : ''] : hv === 'styring' ? S.eget() ? [t('Styring'), ''] : [t('Lys, varme og musikk'), t('for hele familien')] : skjult ? [t('Krever PIN'), ''] : q ? [lysPaa(q.on), aapne().length ? t('Åpent') + ': ' + E(aapne().length > 1 ? String(aapne().length) : fullt(aapne()[0])) : ulaste().length ? t('Noe er ulåst') : q.temp !== null ? t(S.gr(q.temp) + ' inne') : ''] : [t('Laster …'), ''];
      return '<b' + (hv === 'styring' && S.eget() ? ' class="egetnavn">' + E(S.eget().name) : '>' + t(NAVN[hv])) + '</b><span class="el">' + l[0] + '</span><span class="el">' + l[1] + '</span>' + (igjen !== null && v.v === hv ? '<em class="ned"><i style="-webkit-transform:none;transform:none;width:' + (10 - igjen) * 10 + '%"></i></em><small class="igjen">' + t(S.nedtekst(igjen)) + '</small>' : '');
    }
    function navn(hv) { return hv === 'styring' && S.eget() ? E(S.eget().name) + ', ' + t('Styring') : t(NAVN[hv]); }
    function farger(hv) { return hv === 'sentral' ? 'background:#1d4863;color:#fff' : hv === 'styring' ? 'background:#2e5a52;color:#fff;font-family:' + Q[0] : 'background:' + Q[1] + ';color:' + Q[2] + ';font-family:' + Q[0]; }
    valg.forEach(function (hv, i) {
      var W = f.w, H = f.h, a, b, K, bunn, bx = 0, by = 0;
      if (f.bred) {
        a = n === 2 ? [0, .535, .441, 0] : [0, .376, .298, 0]; if (i === 1) { a = n === 2 ? [.535, 1, 1, .441] : [.376, .727, .648, .298]; } if (i === 2) { a = [.727, 1, 1, .648]; }
        K = [a[0] * W, a[1] * W, a[2] * W, a[3] * W]; b = i === 0 ? 42 : a[0] * W - (n === 2 ? 14 : 8);
        bunn = 'left:0;right:0;bottom:0;height:' + bh + 'px;padding:' + (n === 2 ? 30 : 26) + 'px ' + (W - a[2] * W + 14) + 'px 0 ' + (i === 0 && n === 3 ? 30 : b) + 'px';
        bx = n === 3 && i ? Math.round(a[0] * W + 4) : 0;
        if (i) { strek += '<path d="M' + a[0] * W + ' 0L' + a[3] * W + ' ' + H + '" stroke="#0d2b3a" stroke-width="3"/>'; }
      } else {
        // Smal skjerm: et rent felt til hver, med hele dashbordet som en liten telefon ved siden av navnet
        var y0 = Math.round(i * H / n), sone = Math.round((i + 1) * H / n) - y0, mw = Math.round(Math.min(W * .37, sone * .8)), mx = W - mw - 22, my = y0 + Math.min(24, Math.round(sone * .13));
        o += '<div role="button" tabindex="0" class="del band til-' + hv + '" style="top:' + y0 + 'px;height:' + sone + 'px;' + farger(hv) + '"' + g('velg', hv) + ' aria-label="' + navn(hv) + '"><span class="bunn" style="right:' + (mw + 36) + 'px">' + tekst(hv) + '</span></div>';
        mini.push({ hv: hv, x: mx, y: my, w: mw, h: y0 + sone - my }); return;
      }
      var pk = klipp(f, K[0], K[1], K[2], K[3]);
      if (hv !== 'sentral') { lag.push({ hv: hv, x: bx, y: by, klipp: klipp(f, K[0], K[1], K[2], K[3], f.s) }); }
      o += '<div role="button" tabindex="0" class="del til-' + hv + '" style="-webkit-clip-path:' + pk + ';clip-path:' + pk + '"' + g('velg', hv) + ' aria-label="' + navn(hv) + '"><span class="bilde">' + (hv === 'sentral' ? '<span class="bak">' + (q && !skjult && S.kart() === 'sentral' ? '<span class="hjemb">' + hjem(f, true) + '</span>' : '<span class="ringp" style="left:' + (f.bred ? f.w / 2 - 216 : f.w / 2 - 150) + 'px;top:22px">' + (f.bred ? ring(null) : '') + '</span>') + '</span>' : '') + '</span><span class="bunn" style="' + bunn + ';' + farger(hv) + '">' + tekst(hv) + '</span></div>';
    });
    o += '<svg class="strek" width="' + f.w + '" height="' + f.h + '">' + strek + '</svg>';
    if (n === 2 && f.bred) {  // klokka i midten: timene i stilen til den ene, minuttene i stilen til den andre
      var forst = valg[0] === 'sentral' ? ['#143a56', '#fff', 'Raj'] : [Q[3], Q[4], Q[0]], C = f.bred ? 290 : 176, cx = f.bred ? f.w * .5035 : f.w - 104, cy = f.bred ? 239 : f.h / 2 - 8, min = T.drakt === 'kjoleskapet' ? '<span style="color:#c98a16;-webkit-transform:rotate(-4deg);transform:rotate(-4deg)">' + kl[1].charAt(0) + '</span><span style="color:#2f8049;-webkit-transform:rotate(5deg);transform:rotate(5deg)">' + kl[1].charAt(1) + '</span>' : kl[1].slice(0, 2), sf = T.drakt === 'kjoleskapet' ? 'Fredoka' : Q[0], pol = f.bred ? 'polygon(57.500% 0,100% 0,100% 100%,44.500% 100%)' : 'polygon(0 56%,100% 40%,100% 100%,0 100%)';
      o += '<span class="ur" id="klokke" style="width:' + C + 'px;height:' + C + 'px;left:' + (cx - C / 2) + 'px;top:' + (cy - C / 2) + 'px"><i style="background:' + forst[0] + '"></i><i style="background:' + Q[3] + ';-webkit-clip-path:' + pol + ';clip-path:' + pol + '"></i><b class="t1" style="color:' + forst[1] + ';font-family:' + forst[2] + '">' + kl[0] + '</b><b class="t2" style="color:' + Q[4] + ';font-family:' + sf + '">' + min + '</b></span>';
    }
    rot.innerHTML = ramme(f, o, 'delt n' + n);
    function pynt(e0) {  // ingenting inni bildene kan trykkes på eller nås med tastaturet
      e0.setAttribute('aria-hidden', 'true');
      [].forEach.call(e0.querySelectorAll('[id]'), function (e) { if (!e.closest('svg')) { e.removeAttribute('id'); } });
      [].forEach.call(e0.querySelectorAll('button,a,input,[tabindex]'), function (e) { e.setAttribute('tabindex', '-1'); });
      ['data-gjor', 'data-dra', 'data-rull', 'data-kam', 'data-hold'].forEach(function (k) { [].forEach.call(e0.querySelectorAll('[' + k + ']'), function (e) { e.removeAttribute(k); }); });
    }
    var hb = rot.querySelector('.hjemb'); if (hb) { pynt(hb); }
    mini.forEach(function (x) {
      var lager = x.hv === 'familien' ? familie : x.hv === 'styring' ? styring : null, el = document.createElement('div'), inni = document.createElement('div'), k = x.w * f.s / innerWidth, hoy = Math.max(innerHeight, Math.round(innerWidth * 1.75));
      el.className = 'lomme'; el.style.left = x.x * f.s + 'px'; el.style.top = x.y * f.s + 'px'; el.style.width = x.w * f.s + 'px'; el.style.height = x.h * f.s + 'px';
      inni.style.width = innerWidth + 'px'; inni.style.height = hoy + 'px'; inni.style.webkitTransform = inni.style.transform = 'scale(' + k + ')';
      if (lager) { inni.className = 'ekte'; inni.appendChild(lager(f.bred)); } else if (x.hv === 'sentral') { inni.innerHTML = ramme({ bred: f.bred, w: f.w, h: hoy / f.s, s: f.s }, '<div class="bak"></div>' + (q && !skjult ? hjem({ bred: f.bred, w: f.w, h: hoy / f.s, s: f.s }, true) : '')); }
      pynt(inni); el.appendChild(inni); rot.appendChild(el);
    });
    // Ekte utgaver av de andre sidene, i et eget lag bak. Der gjelder stilen til familien, ikke den til Hjemmesentral
    lag.forEach(function (x) {
      var lager = x.hv === 'familien' ? familie : styring, el, inni; if (!lager) { return; }
      el = document.createElement('div'); el.className = 'ekte'; el.style.webkitClipPath = el.style.clipPath = x.klipp;
      inni = document.createElement('div'); inni.style.left = x.x * f.s + 'px'; inni.style.top = x.y * f.s + 'px'; inni.style.width = innerWidth + 'px'; inni.style.height = innerHeight + 'px';
      inni.appendChild(lager(f.bred)); pynt(inni);
      if (x.x) {  // bildet begynner litt inn på feltet. Den ytterste kanten strekkes ut, så det ikke blir en tom stripe
        var kant = document.createElement('div'), kopi = inni.cloneNode(true), b = Math.ceil(100 * f.s);
        kant.style.left = x.x * f.s - b + 'px'; kant.style.top = '0'; kant.style.width = b + 1 + 'px'; kant.style.height = '100%';
        kopi.style.left = '0'; kopi.style.position = 'absolute'; kopi.style.webkitTransformOrigin = kopi.style.transformOrigin = '0 0'; kopi.style.webkitTransform = kopi.style.transform = 'scaleX(' + b + ')';
        kant.appendChild(kopi); el.appendChild(kant);
      }
      el.appendChild(inni); rot.insertBefore(el, rot.firstChild);
    });
  }

  // ---------- tegn og trykk ----------
  var rotEl = null;
  function tegn(rot, feil) {
    if (holder) { return; }
    var f = flate(), rull = {}, q = d(), l; rotEl = rot;
    [].forEach.call(rot.querySelectorAll('[data-rull]'), function (e) { rull[e.getAttribute('data-rull')] = [e.scrollTop, e.scrollLeft]; });
    if (!q) { rot.innerHTML = ramme(f, '<div class="bak"></div><div class="tomside"><p>' + t(feil || 'Laster …') + '</p><button class="kb"' + g('velger') + '>' + t('Tilbake') + '</button></div>'); return; }
    l = sider().map(function (x) { return x[0]; }).concat(f.bred ? [] : ['mer']); if (l.indexOf(side) < 0) { side = 'hjem'; }
    if (!q.rooms.length && (side === 'hjem' || side === 'rom')) { side = 'rom'; }
    rot.innerHTML = ramme(f, '<div class="bak"></div>' + { hjem: hjem, rom: romside, sikkerhet: sikkerhet, kamera: kamerside, vaer: vaerside, strom: stromside, musikk: musikkside, kalender: kalenderside, mer: merside }[side](f) + meny(f));
    [].forEach.call(rot.querySelectorAll('[data-rull]'), function (e) { var r = rull[e.getAttribute('data-rull')]; if (r) { e.scrollTop = r[0]; e.scrollLeft = r[1]; } });
    kameraer();
  }
  function kameraer() {  // ett bilde om gangen for hvert kamera som er på skjermen
    if (!rotEl || document.hidden) { return; }
    [].forEach.call(rotEl.querySelectorAll('[data-kam]'), function (el) {
      var id = el.getAttribute('data-kam'), b = bilder[id] = bilder[id] || { url: '', at: 0 };
      if (henter[id] || Date.now() - b.at < (side === 'hjem' ? 10000 : 3000)) { return; }
      henter[id] = true;
      T.hentBilde('kamera/' + id, S.nokkel()).then(function (url) { var g0 = b.url; b.url = url; b.feil = false; vis(); if (g0) { setTimeout(function () { URL.revokeObjectURL(g0); }, 2000); } }, function () { b.feil = !b.url; vis(); });
      function vis() { b.at = Date.now(); henter[id] = false; var e = rotEl.querySelector('[data-kam="' + id + '"]'), i = e && e.querySelector('img'), p = e && e.querySelector('p'); if (!e) { return; } if (b.url && i) { i.src = b.url; } else if (b.url) { i = document.createElement('img'); i.alt = ''; i.src = b.url; e.insertBefore(i, e.firstChild); if (p) { e.removeChild(p); } } else if (p) { p.textContent = T.t('Får ikke bilde fra kameraet'); } }
    });
  }
  function utfor(do_, id) {
    var x;
    if (do_ === 'sside') { if (id === 'rediger') { window.FORELDRE.vis('sentral'); T.bytt('foreldre'); return true; } side = id; kamera = null; rull0(); T.tegn(); return true; }
    if (do_ === 'srom') { rom = id; side = 'rom'; lampe = null; T.tegn(); return true; }
    if (do_ === 'slampe') { lampe = lampe === id ? null : id; T.tegn(); return true; }
    if (do_ === 'skam') { kamera = id || null; T.tegn(); return true; }
    if (do_ === 'sfarge') { x = id.split('|'); S.endre(x[0], { on: true, color: x[1], pct: S.finn(x[0]).pct || 100 }); T.tegn(); S.send('farge', x[0], x[1]); return true; }
    if (do_ === 'snatt') { if (!natt) { T.si('Hold knappen inne for å slå av lys og musikk.'); } return true; }
    return false;
  }
  function rull0() { if (rotEl) { [].forEach.call(rotEl.querySelectorAll('[data-rull]'), function (e) { e.scrollTop = 0; }); } }
  function hold(e) {
    var el = e.target.closest && e.target.closest('[data-hold]'); if (!el || holder || natt || (e.type === 'mousedown' && e.button)) { return; }
    el.classList.add('go');
    holder = { el: el, tid: setTimeout(function () {
      holder = null; natt = 'Slår av …'; T.tegn();
      S.send('god_natt').then(function (ok) { natt = ok ? 'Sov godt' : 'Prøv igjen'; T.tegn(); setTimeout(function () { natt = ''; T.tegn(); }, 5000); });
    }, 1200) };
  }
  function slipp() { if (holder) { clearTimeout(holder.tid); holder.el.classList.remove('go'); holder = null; } }

  return {
    start: function (s, t0) { S = s; T = t0; ['touchstart', 'mousedown'].forEach(function (x) { document.addEventListener(x, hold, { passive: true }); }); ['touchend', 'touchcancel', 'mouseup'].forEach(function (x) { document.addEventListener(x, slipp); }); document.addEventListener('contextmenu', function (e) { if (e.target.closest && e.target.closest('[data-hold]')) { e.preventDefault(); } }); setInterval(function () { if (S.vises()) { kameraer(); } }, 1000); },
    tegn: tegn, velger: velger, utfor: utfor, opptatt: function () { return !!holder; },
    forfra: function () { side = 'hjem'; rom = lampe = kamera = null; },
    /* Forbruket endrer seg hele tiden. Da byttes bare tallet, ikke hele siden */
    strom: function (w) { if (rotEl) { [].forEach.call(rotEl.querySelectorAll('.pow'), function (e) { e.innerHTML = kw(w); }); } }
  };
})();
