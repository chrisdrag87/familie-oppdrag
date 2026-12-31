/* Vaskemaskin, tørketrommel og oppvaskmaskin i Styring: tegningen, teksten og raden på romsiden. ES5 for Safari 12. */
(function () {
  'use strict';
  var KLAER = '<path d="M-9 3c3-7 9-8 12-3s-3 9-7 8-6-2-5-5z" fill="#ffd16b"/><path d="M1-9c5-1 9 3 8 8s-6 3-8 0-3-7 0-8z" fill="#e8674d"/><path d="M-7-6c2-3 5-3 6 0s-2 5-4 4-3-2-2-4z" fill="#fff"/>';
  // Tegnet i en rute på 54 x 62, med bunnen i y = 0. kropp og list er fargene på selve maskinen
  function del(x, kropp, list) {
    var gaar = x.state === 'gaar', ferdig = x.state === 'ferdig', o = '<rect x="0" y="-62" width="54" height="62" rx="6" fill="' + (kropp || '#f8fbfc') + '" stroke="#b4c4c9" stroke-width="1.500"/><path d="M0 -50v-6a6 6 0 0 1 6 -6h42a6 6 0 0 1 6 6v6z" fill="' + (list || '#8fa5ab') + '"/><circle cx="9" cy="-56" r="2.600" fill="#fff"/><rect x="33" y="-58.500" width="14" height="5" rx="2.500" fill="' + (gaar ? '#8df0b0' : ferdig ? '#ffd44f' : '#5d7278') + '"/>';
    if (x.kind === 'oppvask') {
      o += '<rect x="7" y="-43" width="40" height="36" rx="5" fill="' + (gaar ? '#7fcbe6' : '#c9d6da') + '"/><g fill="none" stroke="#fff" stroke-width="3" stroke-linecap="round"><path d="M16 -13v-14M25 -13v-18M34 -13v-14"/></g>' + (gaar ? '<g fill="#fff"><circle cx="15" cy="-35" r="2.200"><animate attributeName="cy" values="-38;-12" dur="1.300s" repeatCount="indefinite"/></circle><circle cx="30" cy="-30" r="2.200"><animate attributeName="cy" values="-38;-12" dur="1.700s" repeatCount="indefinite"/></circle><circle cx="40" cy="-24" r="2.200"><animate attributeName="cy" values="-38;-12" dur="1.500s" repeatCount="indefinite"/></circle></g>' : '');
    } else {
      o += '<circle cx="27" cy="-25" r="19" fill="' + (list || '#8fa5ab') + '"/><circle cx="27" cy="-25" r="14" fill="' + (gaar ? (x.kind === 'tork' ? '#f7b267' : '#5fbfe4') : ferdig ? '#e9f1f3' : '#53676e') + '"/>';
      if (gaar) { o += '<g transform="translate(27 -25)"><g>' + KLAER + '<animateTransform attributeName="transform" type="rotate" from="0" to="360" dur="2.600s" repeatCount="indefinite"/></g></g>'; }
      if (ferdig) { o += '<path d="M15 -20c5-6 9 1 13-3s8-2 11 2a14 14 0 0 1 -24 1z" fill="#e8674d"/><path d="M19 -27c3-4 8-3 10 0s-7 5-10 0z" fill="#ffd16b"/>'; }
      if (x.kind === 'tork') { o += '<path d="M7 -5h12M24 -5h6" stroke="#a9bbc0" stroke-width="2.500" stroke-linecap="round"/>'; }
    }
    return o;
  }
  function egen(hele, nb) { var a = window.FOSprak.t(hele); return a === hele ? nb : a; }
  function hake(x, y, k) { return '<g transform="translate(' + x + ' ' + y + ') scale(' + k + ')"><circle r="11" fill="#1d8a54" stroke="#fff" stroke-width="3"/><path d="M-5 0l4 4 7-8" fill="none" stroke="#fff" stroke-width="3.200" stroke-linecap="round" stroke-linejoin="round"/></g>'; }
  window.MASKIN = {
    del: del,
    hake: hake,
    tegn: function (x, h, kropp, list) { return '<svg class="maskin" width="' + Math.round(h * .94) + '" height="' + h + '" viewBox="-4 -72 68 72" aria-hidden="true">' + del(x, kropp, list) + (x.state === 'ferdig' ? hake(50, -58, .95) : '') + '</svg>'; },
    // Den som venter på noen, går foran den som er i gang
    viktigst: function (r) { var l = (r.machines || []).slice().sort(function (a, b) { return (b.state === 'ferdig') - (a.state === 'ferdig') || (b.state === 'gaar') - (a.state === 'gaar'); }); return l.filter(function (x) { return x.state !== 'stille'; })[0]; },
    // «Ferdig» og «Tømt» skriver barna også i meldinger, og de skal stå som de ble skrevet. Derfor har maskinene egne setninger i språkfilene
    egen: egen,
    kort: function (x) { return x.state === 'ferdig' ? egen('Maskinen er ferdig', 'Ferdig') : x.left ? x.left + ' min' : 'I gang'; },
    lang: function (x, kl) { return !x.ok ? 'Uten kontakt' : x.state === 'ferdig' ? 'Ferdig kl. ' + kl(x.at) : x.state === 'gaar' ? (x.left ? 'I gang, ' + x.left + ' min igjen' : 'I gang siden kl. ' + kl(x.at)) : 'Står stille'; }
  };
})();
