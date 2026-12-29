/* Huset: familien bor i et rødt hus. De som er hjemme, står i vinduene. De som er ute, sitter i bussen. Himmelen følger klokka og været. */
window.DRAKT = (function () {
  'use strict';
  function bland(a, b, t) { function p(c, i) { return parseInt(c.substr(1 + 2 * i, 2), 16); } return '#' + [0, 1, 2].map(function (i) { return ('0' + Math.round(p(a, i) + (p(b, i) - p(a, i)) * t).toString(16)).slice(-2); }).join(''); }
  //            time, himmel øverst, himmel nederst, mørke
  var HIMMEL = [[0, '#101a3d', '#25356b', 1], [5, '#1b2857', '#5b5f97', .9], [6.5, '#6d8fc9', '#ffc9a3', .3], [8, '#8ccbe8', '#dff2ee', 0], [16, '#8ccbe8', '#e3f3ea', 0], [18.5, '#7fa8d6', '#ffd3a1', .1], [20, '#4a5490', '#f2996e', .5], [21.5, '#1b2857', '#6a5c98', .9], [24, '#101a3d', '#25356b', 1]];
  function himmel(t) { var i = 0, a, b, f; while (HIMMEL[i + 1][0] < t) { i += 1; } a = HIMMEL[i]; b = HIMMEL[i + 1]; f = (t - a[0]) / (b[0] - a[0]); return [bland(a[1], b[1], f), bland(a[2], b[2], f), a[3] + (b[3] - a[3]) * f]; }
  var AAR = [['#e9f1f4', '#d3e2e8', '#bfd3dc', '#7f9a8f'], ['#a9cf8d', '#7fb56c', '#5f9a58', '#4d8a4c'], ['#b5d487', '#86ba62', '#5f9d52', '#3f8148'], ['#dcc277', '#a8b062', '#7f9a55', '#d98a3a']];
  function arstid(m) { return m === 11 || m < 2 ? 0 : m < 5 ? 1 : m < 8 ? 2 : 3; }

  function scene(T, w, H, v) {
    var st = T.st(), n = T.naa(), t = v.imorgen ? 9 : n.getHours() + n.getMinutes() / 60, hm = himmel(t), natt = hm[2], s = arstid(n.getMonth()), f = AAR[s].map(function (c) { return bland(c, '#14213a', natt * .62); });
    var smal = w < 700, vaer = v.imorgen ? '' : (st.weather.now || {}).condition || '', graa = /cloud|rain|pour|snow|fog|light/.test(vaer) && vaer !== 'partlycloudy';
    var hjemme = st.people.filter(function (p) { return !T.borte(p, v.dag) && (v.imorgen || p.home !== false); }), ute = v.imorgen ? [] : st.people.filter(function (p) { return p.home === false && !T.borte(p, v.dag); });
    var o = '<svg width="' + w + '" height="' + H + '" viewBox="0 0 ' + w + ' ' + H + '" aria-hidden="true"><defs><linearGradient id="hi" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="' + (graa ? bland(hm[0], '#8c9aa6', .45) : hm[0]) + '"/><stop offset="1" stop-color="' + (graa ? bland(hm[1], '#c3ccd0', .45) : hm[1]) + '"/></linearGradient></defs><rect width="' + w + '" height="' + H + '" fill="url(#hi)"/>';
    var buss2 = smal && ute.length > 1, i, g = H - 66 - (buss2 ? 116 : 0), x;
    if (natt > .55) { for (i = 0; i < 46; i += 1) { o += '<circle cx="' + (i * 197 + 31) % w + '" cy="' + (i * 83 + 17) % (H * .55) + '" r="' + (1 + i % 3 * .6) + '" fill="#fff" opacity="' + (.35 + i % 4 * .16) + '"/>'; } }
    // sola går fra venstre til høyre gjennom dagen, månen om natta
    var dagslys = t > 6 && t < 20.5, a = dagslys ? (t - 6) / 14.5 : ((t + 3.5) % 24) / 9.5, sx = w * (smal ? .12 + .2 * a : .31 + .13 * a), sy = (smal ? 230 : 190) - Math.sin(Math.PI * Math.min(1, a)) * (smal ? 70 : 125);
    o += dagslys ? '<circle cx="' + sx + '" cy="' + sy + '" r="' + (smal ? 44 : 62) + '" fill="#fff3b8" opacity=".45"/><circle cx="' + sx + '" cy="' + sy + '" r="' + (smal ? 28 : 40) + '" fill="#ffd44f"/>' : '<circle cx="' + sx + '" cy="' + sy + '" r="26" fill="#f4efda"/><circle cx="' + (sx + 11) + '" cy="' + (sy - 7) + '" r="22" fill="' + hm[0] + '"/>';
    function sky(cx, cy, k, op) { return '<g fill="' + bland('#ffffff', '#5a678f', natt) + '" opacity="' + op + '" transform="translate(' + cx + ' ' + cy + ') scale(' + k + ')"><rect x="-60" y="-4" width="124" height="34" rx="17"/><circle cx="-22" cy="-4" r="26"/><circle cx="18" cy="-12" r="32"/></g>'; }
    if (vaer !== 'sunny' && vaer !== 'clear-night') { o += sky(w * (smal ? .3 : .42), smal ? 190 : 150, smal ? .6 : .8, .92) + sky(w * .9, smal ? 150 : 170, .7, .75); if (graa) { o += sky(w * .16, 170, 1.1, .85) + sky(w * .66, 90, 1.200, .8); } }
    // fjell, åser og bakke
    var fj = bland('#9db9cf', '#1f2d5a', natt * .8), sn = bland('#ffffff', '#8b9ac8', natt * .7);
    [[.13, 150, 210], [.34, 200, 260], [.93, 175, 240]].forEach(function (m) { var X = w * m[0], y = g - m[1] * (smal ? .72 : 1), b = m[2]; o += '<path d="M' + (X - b) + ' ' + g + 'L' + X + ' ' + y + 'L' + (X + b) + ' ' + g + 'z" fill="' + fj + '"/><path d="M' + X + ' ' + y + 'l' + b * .23 + ' ' + (g - y) * .23 + 'l-' + b * .1 + ' -6l-' + b * .09 + ' 16l-' + b * .1 + ' -14l-' + b * .1 + ' 8z" fill="' + sn + '"/>'; });
    o += '<path d="M0 ' + (g - 58) + 'C' + w * .2 + ' ' + (g - 120) + ' ' + w * .36 + ' ' + (g - 20) + ' ' + w * .56 + ' ' + (g - 66) + 'S' + w * .85 + ' ' + (g - 118) + ' ' + w + ' ' + (g - 62) + 'V' + H + 'H0z" fill="' + f[0] + '"/>';
    o += '<path d="M0 ' + (g - 18) + 'C' + w * .25 + ' ' + (g - 56) + ' ' + w * .5 + ' ' + (g + 6) + ' ' + w * .75 + ' ' + (g - 22) + 'S' + w * .95 + ' ' + (g - 40) + ' ' + w + ' ' + (g - 20) + 'V' + H + 'H0z" fill="' + f[1] + '"/>';
    function tre(X, Y, k, gran) { if (!gran && s === 0) { return '<g transform="translate(' + X + ' ' + Y + ') scale(' + k + ')" stroke="' + bland('#7a5a44', '#1c2340', natt * .6) + '" fill="none" stroke-linecap="round"><path d="M0 2V-46" stroke-width="8"/><path d="M0 -26L-20 -52M0 -34L20 -62M0 -44L-10 -78M0 -44L9 -84M-12 -42L-26 -44M12 -51L27 -54" stroke-width="4.500"/></g>'; } return '<g transform="translate(' + X + ' ' + Y + ') scale(' + k + ')"><rect x="-4" y="-22" width="8" height="24" fill="' + bland('#7a5a44', '#1c2340', natt * .6) + '"/>' + (gran ? '<path d="M0 -96l26 42H14l20 34h-68l20-34h-12z" fill="' + bland(s === 0 ? '#5f8576' : '#3b7560', '#14213a', natt * .6) + '"/>' : '<ellipse cx="0" cy="-54" rx="27" ry="36" fill="' + f[3] + '"/>') + '</g>'; }
    // Huset vokser med familien: to eller flere vinduer i bredden, dør nederst i midten og et loftsvindu når det trengs
    var ant = st.people.length, kol = ant <= 4 ? 2 : Math.ceil(ant / 2), plass = kol === 2 ? 4 : 2 * kol - 1, loft = ant > plass, rader = kol === 2 ? Math.max(1, Math.ceil(ant / 2)) : 2;
    var luft = smal ? 12 : 20, bred = smal ? w - 26 : w * .5, doer = kol === 2 ? (smal ? 64 : 92) : 0, K = smal ? 1 : T.trangt() && !loft ? Math.max(.6, Math.min(1.34, (H - 158 - rader * 36) / (rader * 70))) : Math.max(1, Math.min(1.34, (H - 158) / (rader * 106 + (loft ? 30 : 0)))), vw = Math.floor(Math.min(smal ? 74 : 104 * K, (bred - doer - luft * (kol + 1)) / kol)), vh = Math.min(smal ? 58 : 70 * K, vw * .8), rh = vh + (smal ? 30 : 36);
    var B = vw * kol + luft * (kol === 2 ? 2 : kol + 1) + doer, hx = smal ? w - B - 14 : w * (kol === 2 ? .47 : .425), tak = g + 14 - rader * rh - 22;
    function vindu(nr) {  // hvor person nummer nr bor
      if (loft && nr === ant - 1) { var L = smal ? 42 : 50; return { x: hx + B / 2 - L / 2, y: tak - L - (smal ? 16 : 18), w: L, h: L, loft: true }; }
      var oppe = nr < kol, k = oppe ? nr : nr - kol;
      if (kol > 2 && !oppe && k >= Math.floor(kol / 2)) { k += 1; }
      return { x: kol === 2 ? (k % 2 ? hx + B - vw - luft + 2 : hx + luft - 2) : hx + luft + k * (vw + luft), y: tak + 20 + (oppe ? 0 : rh), w: vw, h: vh };
    }
    o += tre(hx - 26, g + 8, smal ? .8 : 1.1, true) + tre(hx + B + 34, g + 4, 1.25, false) + tre(hx + B + 104, g + 14, 1, true);
    if (!smal) { o += tre(26, g + 2, .9, true) + tre(66, g + 10, 1.200, true) + (kol === 2 ? tre(w * .44, g - 4, .8, false) : ''); }
    var rod = bland('#cf4631', '#4a1f3a', natt * .55), hvit = bland('#fffaf0', '#a9a7c4', natt * .6), takh = loft ? (smal ? 72 : 92) : smal ? 52 : 72;
    o += '<rect x="' + (hx + B * .7) + '" y="' + (tak - takh + 4) + '" width="26" height="50" fill="' + bland('#8c5a4c', '#2a2038', natt * .6) + '"/>';
    if (natt > .2 || s === 0) { o += '<g fill="#fff" opacity=".4"><circle cx="' + (hx + B * .7 + 16) + '" cy="' + (tak - takh - 12) + '" r="8"/><circle cx="' + (hx + B * .7 + 28) + '" cy="' + (tak - takh - 32) + '" r="12"/></g>'; }
    o += '<rect x="' + hx + '" y="' + tak + '" width="' + B + '" height="' + (g + 14 - tak) + '" fill="' + rod + '"/>';
    for (x = hx + 13; x < hx + B; x += 13) { o += '<path d="M' + x + ' ' + tak + 'V' + (g + 14) + '" stroke="#000" opacity=".07" stroke-width="2"/>'; }
    o += '<path d="M' + (hx - 20) + ' ' + (tak + 4) + 'L' + (hx + 36) + ' ' + (tak - takh) + 'H' + (hx + B - 36) + 'L' + (hx + B + 20) + ' ' + (tak + 4) + 'z" fill="' + (s === 0 ? bland('#ffffff', '#8b9ac8', natt * .6) : bland('#3d4753', '#161a33', natt * .6)) + '"/><rect x="' + (hx - 14) + '" y="' + (tak + 2) + '" width="' + (B + 28) + '" height="8" rx="3" fill="' + hvit + '"/><path d="M' + (hx + 4) + ' ' + (tak + 8) + 'V' + (g + 14) + 'M' + (hx + B - 4) + ' ' + (tak + 8) + 'V' + (g + 14) + '" stroke="' + hvit + '" stroke-width="8"/>';
    var mid = kol === 2 ? hx + B / 2 : hx + luft + Math.floor(kol / 2) * (vw + luft) + vw / 2, dw = Math.min(smal ? 44 : 54 * K, vw - 4), dh = smal ? 72 : 88 * K;
    o += '<rect x="' + (mid - dw / 2 - 6) + '" y="' + (g + 8 - dh) + '" width="' + (dw + 12) + '" height="' + (dh + 6) + '" fill="' + hvit + '"/><rect x="' + (mid - dw / 2) + '" y="' + (g + 14 - dh) + '" width="' + dw + '" height="' + dh + '" fill="' + bland('#2f6f73', '#15304a', natt * .5) + '"/><circle cx="' + (mid + dw / 2 - 9) + '" cy="' + (g - dh / 2 + 18) + '" r="3.500" fill="#ffd44f"/>';
    st.people.forEach(function (p, nr) {
      var inne = hjemme.indexOf(p) >= 0, q = vindu(nr), X = q.x, Y = q.y, vw = q.w, vh = q.h, skrift = Math.min(smal ? 15 : 19, (vw + 14) / (p.name.length * .56));
      if (q.loft) { o += '<path d="M' + (X - 16) + ' ' + (Y + vh + 22) + 'V' + (Y + 6) + 'L' + (X + vw / 2) + ' ' + (Y - 18) + 'L' + (X + vw + 16) + ' ' + (Y + 6) + 'V' + (Y + vh + 22) + 'z" fill="' + rod + '" stroke="' + hvit + '" stroke-width="5" stroke-linejoin="round"/>'; }
      o += '<rect x="' + (X - 6) + '" y="' + (Y - 6) + '" width="' + (vw + 12) + '" height="' + (vh + 12) + '" rx="4" fill="' + hvit + '"/><rect x="' + X + '" y="' + Y + '" width="' + vw + '" height="' + vh + '" fill="' + (inne ? '#ffe08a' : bland('#7d97a6', '#1b2440', natt * .8)) + '"/>';
      if (inne) { o += '<g clip-path="url(#v' + nr + ')"><clipPath id="v' + nr + '"><rect x="' + X + '" y="' + Y + '" width="' + vw + '" height="' + vh + '"/></clipPath><circle cx="' + (X + vw / 2) + '" cy="' + (Y + vh + 12) + '" r="' + vh * .47 + '" fill="' + p.color + '"/><g transform="translate(' + (X + vw / 2 - vh * .43) + ' ' + (Y + 5) + ') scale(' + vh * .0086 + ')">' + T.dyr(p) + '</g></g>'; }
      else { o += '<path d="M' + X + ' ' + Y + 'h' + vw * .28 + 'q-4 ' + vh * .5 + ' -' + vw * .26 + ' ' + vh * .8 + 'zM' + (X + vw) + ' ' + Y + 'h-' + vw * .28 + 'q4 ' + vh * .5 + ' ' + vw * .26 + ' ' + vh * .8 + 'z" fill="' + hvit + '" opacity=".55"/>'; }
      o += '<text x="' + (X + vw / 2) + '" y="' + (Y + vh + (q.loft ? 18 : smal ? 21 : 25)) + '" text-anchor="middle" font-size="' + (q.loft ? Math.min(15, skrift) : skrift) + '" font-weight="600" fill="#fff">' + T.esc(p.name) + '</text>';
      if (T.borte(p, v.dag) && !q.loft) { o += '<text x="' + (X + vw / 2) + '" y="' + (Y + vh - 9) + '" text-anchor="middle" font-size="' + Math.min(15, (vw - 4) / (T.t(T.borte(p, v.dag)).length * .54)) + '" font-weight="600" fill="' + bland('#22333a', '#ffffff', natt) + '">' + T.esc(T.t(T.borte(p, v.dag))) + '</text>'; }
    });
    // forgrunn og vei
    o += '<path d="M0 ' + (g + 14) + 'H' + w + 'V' + H + 'H0z" fill="' + f[2] + '"/><path d="M0 ' + (H - 40) + 'H' + w + 'v24H0z" fill="' + bland('#6d7680', '#1d2340', natt * .7) + '"/><path d="M10 ' + (H - 28) + 'H' + w + '" stroke="#fff" opacity=".6" stroke-width="3" stroke-dasharray="26 22"/>';
    // dunkene står klare ved veien fra kvelden før
    var ut = v.imorgen ? [] : T.hentes().filter(function (a) { return a.idag ? t < 16 : t >= 12; })[0];
    if (ut && ut.dunker && w > 960) { ut.dunker.slice(0, 4).forEach(function (a, nr) { o += '<g transform="translate(' + (w - 66 - nr * 50) + ' ' + (H - 112) + ') scale(.66)">' + T.dunkSvg(a) + '</g>'; }); }
    if (ute.length) {
      var bw = Math.min(buss2 ? w - 24 : hx - 40, 74 + ute.length * (smal ? 82 : 104)), bx = smal ? (buss2 ? w / 2 - bw / 2 : 10) : Math.max(24, hx * .5 - bw / 2 - 10), by = H - 140, pl = (bw - 58) / ute.length;
      o += '<rect x="' + bx + '" y="' + by + '" width="' + bw + '" height="104" rx="18" fill="#ffc53d"/><rect x="' + bx + '" y="' + (by + 62) + '" width="' + bw + '" height="42" rx="12" fill="#ef9f1f"/><rect x="' + (bx + bw - 46) + '" y="' + (by + 14) + '" width="46" height="42" rx="8" fill="#cfe9f2"/><circle cx="' + (bx + bw - 6) + '" cy="' + (by + 76) + '" r="6" fill="#fff6cf"/>';
      ute.forEach(function (p, nr) {
        var X = bx + 10 + nr * pl, W = pl - 8;
        o += '<rect x="' + X + '" y="' + (by + 10) + '" width="' + W + '" height="48" rx="8" fill="#cfe9f2"/><clipPath id="b' + nr + '"><rect x="' + X + '" y="' + (by + 10) + '" width="' + W + '" height="48" rx="8"/></clipPath><g clip-path="url(#b' + nr + ')"><g transform="translate(' + (X + W / 2 - 23) + ' ' + (by + 14) + ') scale(.46)">' + T.dyr(p) + '</g></g><text x="' + (X + W / 2) + '" y="' + (by + 76) + '" text-anchor="middle" font-size="' + Math.min(smal ? 15 : 18, (W + 6) / (p.name.length * .56)) + '" font-weight="600" fill="#3a2500">' + T.esc(p.name) + '</text><text x="' + (X + W / 2) + '" y="' + (by + 89) + '" text-anchor="middle" font-size="' + (smal ? 13 : 15) + '" fill="#3a2500">' + T.esc(T.t(p.where || 'Ute')) + '</text>';
      });
      [.2, .78].forEach(function (q) { o += '<circle cx="' + (bx + bw * q) + '" cy="' + (by + 108) + '" r="' + (smal ? 11 : 15) + '" fill="#2b2f3a"/><circle cx="' + (bx + bw * q) + '" cy="' + (by + 106) + '" r="5" fill="#d8dde2"/>'; });
    }
    if (/rain|pour|light/.test(vaer)) { for (i = 0; i < 50; i += 1) { o += '<path d="M' + (i * 173 + 20) % w + ' ' + (i * 97 + 60) % (H - 90) + 'l-6 20" stroke="#5d8fc0" stroke-width="3" stroke-linecap="round" opacity=".6"/>'; } }
    if (/snow|hail/.test(vaer)) { for (i = 0; i < 60; i += 1) { o += '<circle cx="' + (i * 173 + 20) % w + '" cy="' + (i * 97 + 40) % (H - 70) + '" r="' + (2.500 + i % 3) + '" fill="#fff" opacity=".9"/>'; } }
    return { svg: o + '</svg>', natt: natt, bakke: f[2] };
  }

  function hoder(T, e) { return T.h('span', { 'class': 'flere' }, e.people.slice(0, 4).map(function (i) { var p = T.person(i); return p ? T.hode(p) : null; })); }

  return {
    ikoner: true, himmel: himmel, bland: bland, bakke: function (d) { return AAR[arstid(d.getMonth())]; }, vinter: function (d) { return arstid(d.getMonth()) === 0; },
    idag: function (T) {
      var h = T.h, st = T.st(), v = T.valgtDag(), n = T.naa(), w = window.innerWidth, hoy = window.innerHeight, smal = T.mobil(), bredt = w > 960, ute = v.imorgen ? 0 : st.people.filter(function (p) { return p.home === false && !T.borte(p, v.dag); }).length;
      var H = smal ? 420 + (st.weather.now ? 36 : 0) + (ute > 1 ? 116 : 0) + (st.people.length > 4 && st.people.length % 2 === 0 ? 24 : 0) : Math.max(hoy < 720 ? 320 : 370, Math.min(Math.max(520, Math.round(hoy * .44)), hoy - 370 - (st.stops.length ? (bredt ? 30 : 80) : T.hentes().length ? 14 : 0) - (T.posten().length ? 34 : 0)));
      if (T.trangt()) { H = Math.max(280, H - T.trangt() - 2); }
      var s = scene(T, w, H, v), v0 = st.weather.now, m = st.dinners[v.dag], husk = T.husk(v), ned = T.viktigst();
      // Plassen under huset deles: bussen tar det den trenger, og middagen får resten
      var plass = hoy - H - 76 - (hoy >= 850 ? 28 : 14), buss = T.busskort(plass, bredt ? 0 : smal ? 4 : 3);
      var mh = bredt ? plass - (buss ? buss.hoyde + 12 : 0) : buss ? 0 : 200, stor = mh >= 215, dm = T.iso(T.pluss(v.dato, 1)), mn = st.dinners[dm], bilde = Math.max(100, Math.min(250, mh - 130 - (mh > 330 && mn ? 34 : 0)));
      var liste = T.videre(v.dag, !v.imorgen), rader = bredt ? Math.max(3, Math.floor((plass - 56) / 50)) : 4, vis = liste.length <= rader ? liste : liste.slice(0, smal ? 8 : rader - 1);
      var ledig = bredt && !v.imorgen ? rader - vis.length - 1 : 0, imorgen = ledig >= 2 ? T.videre(dm, false) : [], visMorgen = imorgen.slice(0, ledig);
      function middagsbilde() { var x = T.rettbilde(m), foto = /opfoto/.test(x.className); if (stor) { x.style.height = bilde + 'px'; x.style.width = foto ? '100%' : bilde + 'px'; x.style.maxWidth = foto ? Math.round(bilde * 1.6) + 'px' : ''; } return x; }
      function hendelse(e) { return h('button', { 'class': 'hend', onclick: function () { T.visAvtale(e); } }, [h('span', { 'class': 'naar', text: e.all_day ? 'Hele' : T.kl(e.start) }), hoder(T, e), h('b', { text: e.title }), T.bil(e)]); }
      return h('div', { 'class': 'side huset', style: 'background:' + s.bakke }, [
        h('div', { 'class': 'scene' + (s.natt > .25 ? ' natt' : ''), style: 'height:' + H + 'px' }, [T.svg(s.svg),
          h('div', { 'class': 'oppe' }, [h('div', null, [h('div', { 'class': 'klokke', id: 'klokke', raa: T.klokka(n) }), h('div', { 'class': 'dato' }, [h('span', { text: T.stor(T.DAGER[n.getDay()]) + ' ' + n.getDate() + '. ' + T.MND[n.getMonth()] }), h('span', { 'class': 'ukenr', text: 'Uke ' + T.ukenr(n) })]), v0 ? window.VAERET.trykk(h('div', { 'class': 'grader' }, [T.ikon(v0.condition), h('b', { text: Math.round(v0.temperature) + '°' }), h('span', { text: T.stor(T.nedbor().replace(/^, /, '')) })])) : null]), h('div', { 'class': 'oppvalg' }, [window.PLAN.knapp(), T.bytter()])])]),
        h('div', { 'class': 'lapper' }, [
          h('section', { 'class': 'lapp bred' }, [h('h2', { text: v.imorgen ? 'I morgen' : vis.length ? 'Dette skjer videre' : T.avtaler(v.dag).length ? 'Ferdig for i dag' : 'I dag' })].concat(vis.length ? vis.map(hendelse) : [h('p', { text: v.imorgen || !T.avtaler(v.dag).length ? 'Ingen avtaler. Kos dere!' : 'Ingen flere avtaler. Kos dere!' })]).concat(liste.length > vis.length ? [h('button', { 'class': 'lenke', onclick: function () { T.bytt('kalender'); }, text: 'Og ' + (liste.length - vis.length) + ' til' })] : []).concat(visMorgen.length ? [h('h2', { 'class': 'neste', text: 'I morgen' })].concat(visMorgen.map(hendelse)) : [])),
          h('div', { 'class': 'midten' + (buss ? ' delt' : ''), style: bredt ? 'align-self:flex-start;height:' + Math.max(plass, buss ? buss.hoyde + 124 : 200) + 'px' : '' }, [h('button', { 'class': 'lapp middagen' + (stor ? ' stor' : ''), onclick: function () { T.velgMiddag(v.dag); } }, [h('h2', { text: 'Middag kl. ' + T.middagTid(v.dag) }), middagsbilde(), h('b', { text: m ? m.name : 'Velg middag' }), h('span', { text: m && m.cook ? m.cook + ' lager' : '' }), T.startTid(v.dag) ? h('span', { 'class': 'mstart', text: T.startTid(v.dag) }) : null, mh > 330 && mn ? h('span', { 'class': 'mneste', text: (v.imorgen ? 'Dagen etter: ' : 'I morgen: ') + mn.name }) : null]), buss]),

          h('section', { 'class': 'lapp huskelapp' }, [T.huskeTopp(v)].concat(T.huskeRader(v)).concat(husk.liste.length || st.house.length || T.infoer(ned).length ? [] : [h('p', { 'class': 'besk', text: 'Ingenting ennå. Trykk + for å legge til.' })]).concat(T.infoer(ned).reduce(function (l, x) { return l.concat(x.forst ? [h('p', { 'class': 'gledeover', text: 'Vi gleder oss til' })] : []).concat([T.info(x)]); }, [])).concat([T.klare()]))
        ])]);
    },
    kalender: function (T) {
      var h = T.h, start = T.pluss(T.mandag(T.naa()), T.uke() * 7), idag = T.iso(T.naa()), ruter = [], i;
      for (i = 0; i < 7; i += 1) {
        (function (d) {
          var dag = T.iso(d), l = T.avtaler(dag).slice().sort(function (a, b) { return a.all_day !== b.all_day ? (a.all_day ? -1 : 1) : a.start < b.start ? -1 : 1; });
          if (T.mobil() && dag < idag && !T.uke()) { return; }
          ruter.push(h('div', { 'class': 'rute1' + (dag === idag ? ' idag' : dag < idag ? ' forbi' : '') }, [h('button', { 'class': 'rtopp', 'aria-label': 'Ny avtale ' + T.DAGER[d.getDay()], onclick: function () { T.nyAvtale(dag); } }, [h('b', { text: T.stor(T.DAGER[d.getDay()]) }), h('span', { text: d.getDate() + '.' }), h('i', { text: '+' })])]
            .concat([T.avfallRad(dag, 'soppel')])
            .concat(l.map(function (e) { return h('button', { 'class': 'liten1', onclick: function () { T.visAvtale(e); } }, [h('span', { 'class': 'naar', text: e.all_day ? 'Hele' : T.kl(e.start) }), hoder(T, e), h('b', { text: e.title }), T.bil(e)]); }))));
        })(T.pluss(start, i));
      }
      ruter.push(h('button', { 'class': 'rute1 ny', onclick: function () { T.nyAvtale(); } }, [h('span', { text: '+' }), h('b', { text: 'Ny avtale' })]));
      return h('div', { 'class': 'side huset flate2' }, [h('div', { 'class': 'topp ktopp' }, [h('h1', { 'class': 'tittel', text: 'Uke ' + T.ukenr(start) }), T.ukevalg()]), h('div', { 'class': 'ruter' }, ruter)]);
    },
    middag: function (T) {
      var h = T.h, i, k = [];
      for (i = 0; i < 8; i += 1) {
        (function (d, nr) { var dag = T.iso(d), m = T.st().dinners[dag]; k.push(h('button', { 'class': 'tallerken' + (nr ? '' : ' idag') + (m ? '' : ' tom'), onclick: function () { T.velgMiddag(dag); } }, [h('span', { 'class': 'td', text: nr === 0 ? 'I dag' : nr === 1 ? 'I morgen' : T.stor(T.DAGER[d.getDay()]) }), window.OPPSKRIFT.bilde(m) || T.mat(m && m.name), h('b', { text: m ? m.name : 'Velg middag' }), T.annenTid(dag) ? h('span', { 'class': 'mtid', text: T.annenTid(dag) }) : null, h('span', { text: m && m.cook ? m.cook + ' lager' : '' })])); })(T.pluss(T.naa(), i), i);
      }
      return h('div', { 'class': 'side huset flate2' }, [h('div', { 'class': 'topp' }, [h('h1', { 'class': 'tittel', text: 'Ukas middager' }), h('div', { 'class': 'rad' }, [T.hentKnapp(), h('button', { 'class': 'knapp', onclick: T.visRetter, text: 'Rettene våre' }), h('button', { 'class': 'knapp sterk', onclick: T.varerTilLista, text: 'Legg varene på handlelista' })])]), h('div', { 'class': 'tallerkener' }, k)]);
    }
  };
})();
