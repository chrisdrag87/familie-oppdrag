/* Familie-oppdrag: foreldreside i Home Assistant. Ingen eksterne bibliotek. Alt går via innlogget HA-bruker. */
(function () {
  var bevis = function (x) { return x.image ? "<img src='" + esc(x.image) + "' alt='' style='display:block;max-width:100%;max-height:300px;border-radius:14px;margin-top:10px'>" : ""; };
  var esc = function (s) { return String(s == null ? "" : s).replace(/[&<>"']/g, function (c) { return ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" })[c]; }); };
  var CSS = ":host{display:block;background:var(--primary-background-color);color:var(--primary-text-color);min-height:100%;font-family:var(--paper-font-body1_-_font-family,sans-serif)}" +
    ".wrap{max-width:760px;margin:0 auto;padding:12px 14px 40px}h1{font-size:22px;margin:8px 0 2px}.sub{color:var(--secondary-text-color);font-size:14px;margin-bottom:10px}" +
    ".chips{display:flex;flex-wrap:wrap;margin:8px -4px}.chip{background:var(--card-background-color);border-radius:12px;padding:8px 12px;margin:4px;box-shadow:var(--ha-card-box-shadow,none);border:1px solid var(--divider-color)}.chip b{display:block;font-size:20px}.chip span{font-size:12px;color:var(--secondary-text-color)}" +
    ".kids{display:flex;flex-wrap:wrap;gap:8px;margin:4px 0 12px}.kid{border:2px solid var(--divider-color);background:var(--card-background-color);color:var(--primary-text-color);border-radius:99px;padding:10px 18px;font-size:16px;font-weight:700;cursor:pointer;font-family:inherit}.kid.on{border-color:var(--primary-color);color:var(--primary-color)}" +
    ".tabs{display:flex;border-bottom:1px solid var(--divider-color);margin:10px 0}.tab{flex:1;text-align:center;padding:12px 4px;font-weight:600;color:var(--secondary-text-color);cursor:pointer;border-bottom:3px solid transparent}.tab.on{color:var(--primary-color);border-color:var(--primary-color)}" +
    ".badge{background:var(--error-color);color:#fff;border-radius:99px;font-size:12px;padding:1px 7px;margin-left:6px}" +
    ".card{background:var(--card-background-color);border:1px solid var(--divider-color);border-radius:14px;padding:14px;margin:10px 0}.name{font-weight:700;font-size:17px}.meta{color:var(--secondary-text-color);font-size:14px;margin:4px 0 8px}" +
    ".row{display:flex;flex-wrap:wrap;align-items:center}.btn{border:0;border-radius:12px;padding:12px 18px;font-size:16px;font-weight:700;background:var(--primary-color);color:#fff;margin:6px 8px 0 0;cursor:pointer}.btn.alt{background:transparent;color:var(--primary-color);border:2px solid var(--primary-color)}.btn.red{background:transparent;color:var(--error-color);border:2px solid var(--error-color)}" +
    "label{display:block;font-size:13px;color:var(--secondary-text-color);margin:10px 0 3px}input[type=text],input[type=number],select{width:100%;box-sizing:border-box;font-size:16px;padding:10px;border-radius:8px;border:1px solid var(--divider-color);background:var(--primary-background-color);color:var(--primary-text-color)}" +
    ".msg{padding:10px 12px;border-radius:10px;margin:8px 0;font-size:14px}.msg.bad{background:rgba(219,68,55,.15)}.msg.good{background:rgba(67,160,71,.15)}.msg.warn{background:rgba(255,152,0,.18)}" +
    ".h{display:flex;padding:8px 0;border-bottom:1px solid var(--divider-color);font-size:14px}.h .t{min-width:92px;color:var(--secondary-text-color)}.lvl{display:inline-block;font-size:12px;font-weight:700;padding:2px 8px;border-radius:99px;background:rgba(255,152,0,.2)}.code{font-size:34px;letter-spacing:6px;text-align:center;font-weight:800;margin:10px 0}" +
    ".gate{min-height:calc(100vh - 70px);display:flex;align-items:center;justify-content:center;padding:20px 16px;box-sizing:border-box;background:radial-gradient(120% 80% at 50% 0%,color-mix(in srgb,var(--primary-color) 16%,transparent),transparent 70%)}" +
    ".pad{width:100%;max-width:340px;text-align:center}.lock{width:84px;height:84px;margin:0 auto 14px;border-radius:50%;display:flex;align-items:center;justify-content:center;background:var(--primary-color);color:#fff;box-shadow:0 8px 24px color-mix(in srgb,var(--primary-color) 40%,transparent)}.lock svg{width:42px;height:42px}" +
    ".pad h2{font-size:26px;margin:0 0 4px}.pad .hint{color:var(--secondary-text-color);font-size:15px;min-height:22px;margin-bottom:18px}" +
    ".dots{display:flex;justify-content:center;gap:14px;height:20px;margin:0 0 8px}.dot{width:16px;height:16px;border-radius:50%;border:2px solid var(--secondary-text-color);box-sizing:border-box;transition:transform .12s,background .12s}.dot.on{background:var(--primary-color);border-color:var(--primary-color);transform:scale(1.15)}" +
    ".perr{color:var(--error-color);font-weight:600;font-size:15px;min-height:22px;margin:6px 0 14px}.shake{animation:shake .4s}@keyframes shake{20%,60%{transform:translateX(-10px)}40%,80%{transform:translateX(10px)}}" +
    ".keys{display:grid;grid-template-columns:repeat(3,1fr);gap:12px}.key{aspect-ratio:1/0.82;min-height:62px;border-radius:18px;border:1px solid var(--divider-color);background:var(--card-background-color);color:var(--primary-text-color);font-size:30px;font-weight:600;cursor:pointer;font-family:inherit;box-shadow:var(--ha-card-box-shadow,0 1px 3px rgba(0,0,0,.15));-webkit-tap-highlight-color:transparent;touch-action:manipulation;user-select:none}.key:active{transform:scale(.94);background:color-mix(in srgb,var(--primary-color) 22%,var(--card-background-color))}.key.fn{background:transparent;border-color:transparent;box-shadow:none;font-size:26px;color:var(--secondary-text-color)}.key.ok{background:var(--primary-color);border-color:var(--primary-color);color:#fff}.key[disabled]{opacity:.35}" +
    "@media (min-width:700px){.pad{max-width:400px}.key{font-size:34px;min-height:74px}}@media (max-height:620px){.lock{width:56px;height:56px;margin-bottom:8px}.lock svg{width:28px;height:28px}.pad .hint{margin-bottom:8px}.key{min-height:48px;aspect-ratio:auto;height:52px}}";

  var MAPPE = window.FO_MAPPE || "/familie_oppdrag_static/", lastet = null;
  // Språkfila lastes når Home Assistant har sagt hvilket språk familien bruker
  function sprak(j) {
    if (!j || !j.lang) { return Promise.resolve(j); }
    lastet = lastet || (window.FOSprak ? Promise.resolve() : new Promise(function (ok) { var x = document.createElement("script"); x.src = MAPPE + "sprak.js?v=" + (j.version || ""); x.onload = x.onerror = ok; document.head.appendChild(x); }));
    return lastet.then(function () { return window.FOSprak ? window.FOSprak.klar(j, MAPPE) : j; });
  }
  function norsk() { return !window.FOSprak || window.FOSprak.lang === "nb"; }
  // De fire utseendene. Uten valg følger siden fargene i Home Assistant, som før.
  var FARGER = {
    huset: "--bak:#d9ecdf;--flate:#fffcf5;--blekk:#26363b;--svak:#55676c;--strek:#e6e0d2;--valgt:#bb3b28;--paa:#fff;--gul:#ffc53d;--feil:#b3261e;--rund:26px;--knapp:27px;--skrift:Fredoka",
    kjoleskapet: "--bak:#c3ddd7;--flate:#fffef9;--blekk:#26343a;--svak:#4a5a60;--strek:#d3dfe3;--valgt:#2e4f4a;--paa:#fff;--gul:#f0a512;--feil:#b0301f;--rund:6px;--knapp:27px;--skrift:Fredoka",
    fargene: "--bak:#f4f1ea;--flate:#fff;--blekk:#16130f;--svak:#5d574e;--strek:#ddd7cb;--valgt:#16130f;--paa:#fff;--gul:#ffc928;--feil:#b3261e;--rund:8px 8px 26px 8px;--knapp:27px;--skrift:Bricolage",
    dognet: "--bak:#14162b;--flate:#1f2243;--blekk:#f3f1ff;--svak:#b3b5d8;--strek:#373b68;--valgt:#f3f1ff;--paa:#14162b;--gul:#ffc857;--feil:#ff9b90;--rund:26px;--knapp:27px;--skrift:RedHat",
    linja: "--bak:#d5e2e3;--flate:#fff;--blekk:#12282d;--svak:#4d656b;--strek:#c4d3d5;--valgt:#12282d;--paa:#fff;--gul:#ffd45c;--feil:#b3261e;--rund:12px;--knapp:12px;--skrift:Familjen",
    linja_mork: "--bak:#0f1d21;--flate:#18292e;--blekk:#e9f1f1;--svak:#9db2b6;--strek:#2d4248;--valgt:#e9f1f1;--paa:#12282d;--gul:#e0b23c;--feil:#ff9b90;--rund:12px;--knapp:12px;--skrift:Familjen"
  }, SKRIFT = { huset: ["Fredoka", "fredoka", "300 700"], kjoleskapet: ["Fredoka", "fredoka", "300 700"], fargene: ["Bricolage", "bricolage-grotesque", "200 800"], dognet: ["RedHat", "red-hat-display", "300 900"], linja: ["Familjen", "familjen-grotesk", "400 700"] };
  var FJELL = "url(\"data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 1000 120' preserveAspectRatio='none'%3E%3Cpath d='M0 104L120 66L210 98L330 56L470 104L620 70L720 98L850 58L1000 104V120H0z' fill='%239db9cf'/%3E%3Cpath d='M0 106C200 86 340 116 520 104S860 86 1000 106V120H0z' fill='%23d9ecdf'/%3E%3C/svg%3E\")";
  var PEN = ":host{background:var(--bak);color:var(--blekk);font-family:var(--skrift),Arial,sans-serif;min-height:100vh}button,input{font-family:inherit}button:focus-visible,input:focus-visible,summary:focus-visible{outline:3px solid var(--valgt);outline-offset:2px}svg{display:block;width:100%;height:100%}" +
    ".topp{padding:18px 20px 16px;background:var(--flate)}.d-huset .topp{background:#a9d9ea " + FJELL + " bottom/100% 100% no-repeat;padding-bottom:34px}.d-kjoleskapet .topp{background:#aecfc8;border-bottom:8px solid #5f8780}.d-kjoleskapet .topp .sub,.d-kjoleskapet .tab:not(.on){color:#26343a}.d-kjoleskapet .linje .hodet{box-shadow:0 0 0 4px #fff,0 6px 8px rgba(11,45,42,.4);margin:0 4px}.d-kjoleskapet .card,.d-kjoleskapet .chip,.d-kjoleskapet .tomt{border-radius:5px;box-shadow:0 6px 12px rgba(11,45,42,.2)}.d-kjoleskapet .pill,.d-kjoleskapet .btn.alt,.d-kjoleskapet .btn.red:not(.sikker),.d-kjoleskapet .tall button:not(.on){background:#e4eeec}.d-kjoleskapet .pill.kr{background:var(--gul)}.d-fargene .topp{background:var(--farge,#16130f);color:#fff}.d-dognet .topp{background:var(--bak)}.inni{max-width:900px;margin:0 auto}" +
    ".linje{display:flex;align-items:center;gap:14px}.linje h1{font-size:32px;line-height:1.05;margin:0;font-weight:600}.linje .sub{margin:3px 0 0;font-size:16px;color:var(--svak)}.d-huset .linje .sub{color:#26363b}.d-fargene .linje .sub{color:#fff}.vekst{flex:1;min-width:0}" +
    ".hodet{display:block;flex:none;border-radius:50%;overflow:hidden;width:76px;height:76px}.d-huset .linje .hodet{border:4px solid #fffcf5;box-sizing:border-box;width:84px;height:84px}.d-fargene .linje .hodet{background:rgba(255,255,255,.24)!important}.d-dognet .linje .hodet{box-shadow:0 0 0 4px var(--bak),0 0 0 7px #ff9b90}.d-linja .hodet{border-radius:20px}" +
    ".rund{flex:none;width:48px;height:48px;padding:12px;box-sizing:border-box;border:0;border-radius:50%;background:var(--flate);color:var(--blekk);cursor:pointer}.d-linja .rund{background:var(--bak)}" +
    ".kids{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 14px}.kid{display:flex;align-items:center;gap:8px;border:0;background:var(--flate);color:var(--blekk);border-radius:99px;padding:5px 16px 5px 5px;font-size:17px;font-weight:600;cursor:pointer;min-height:46px}.kid .hodet,.d-linja .kid .hodet{width:38px;height:38px;border-radius:50%}.kid.on{background:var(--valgt);color:var(--paa)}.d-fargene .kid.on{background:#fff;color:#16130f}.d-fargene .kid:not(.on){background:rgba(255,255,255,.22);color:#fff}.d-linja .kid:not(.on){background:var(--bak)}" +
    ".chips{display:flex;gap:8px;margin:14px 0 0}.chip{flex:1;min-width:0;background:var(--flate);color:var(--blekk);border-radius:18px;padding:10px 14px 12px}.d-linja .chip{background:var(--bak);border-radius:12px}.chip b{display:block;font-size:22px;line-height:1.1;font-weight:600;white-space:nowrap}.chip span{font-size:14px;color:var(--svak)}.maaler{display:block;height:6px;border-radius:3px;background:var(--strek);margin-top:8px;overflow:hidden}.maaler i{display:block;height:100%;border-radius:3px;background:var(--gul)}.chip:first-child .maaler i{background:var(--valgt)}.d-dognet .chip:first-child .maaler i{background:#ff9b90}" +
    ".wrap{max-width:900px;margin:0 auto;padding:14px 20px 40px}.tabs{display:flex;gap:4px;border:0;margin:0 0 14px}.tab{flex:none;display:flex;align-items:center;gap:8px;border:0;background:none;color:var(--svak);font-size:18px;font-weight:600;padding:0 18px;min-height:50px;border-radius:var(--knapp);cursor:pointer}.tab .ik{width:24px;height:24px}.tab.on{background:var(--valgt);color:var(--paa)}.badge{background:var(--gul);color:#26363b;border-radius:99px;min-width:22px;height:22px;line-height:22px;padding:0 6px;box-sizing:border-box;font-size:14px;font-weight:600;text-align:center;margin:0}" +
    ".card,.chip{border:0;box-shadow:none}.chip{margin:0}.d-dognet .linje .hodet{margin:0 4px 0 7px}.card{background:var(--flate);border-radius:var(--rund);padding:18px;margin:0 0 12px}.name{font-size:21px;line-height:1.2;font-weight:600}.meta{color:var(--svak);font-size:16px;line-height:1.35;margin:3px 0 0}.sak{display:flex;gap:14px;align-items:flex-start}.mat{flex:none;width:60px;height:60px;display:block}.pills{display:flex;flex-wrap:wrap;gap:6px;margin-top:8px}.pill{background:var(--bak);border-radius:99px;padding:4px 12px;font-size:16px;font-weight:600}.d-dognet .pill{background:var(--strek)}.pill.kr{background:var(--gul);color:#26363b}.boble{background:var(--bak);border-radius:16px 16px 16px 4px;padding:10px 14px;margin-top:10px;font-size:17px}.d-dognet .boble{background:var(--strek)}" +
    ".row{display:flex;flex-wrap:wrap;gap:8px;margin-top:14px}.btn{border:0;border-radius:var(--knapp);min-height:50px;padding:0 24px;font-size:18px;font-weight:600;background:var(--valgt);color:var(--paa);cursor:pointer;margin:0}.sak~.row .btn{flex:1}.btn.alt,.btn.red{background:var(--bak);color:var(--blekk);border:0}.d-dognet .btn.alt,.d-dognet .btn.red{background:var(--strek)}.btn.red.sikker{background:var(--feil);color:#fff}.d-dognet .btn.red.sikker{color:#14162b}.over{display:flex;align-items:center;justify-content:space-between;gap:10px;margin:0 4px 12px}.over .btn{flex:none;white-space:nowrap}.over h2{font-size:23px;font-weight:600;margin:0}" +
    ".tall{display:flex;flex-wrap:wrap;gap:8px}.tall button{flex:1;min-width:56px;min-height:48px;border:0;border-radius:var(--knapp);background:var(--bak);color:var(--blekk);font-size:18px;font-weight:600;cursor:pointer}.d-dognet .tall button{background:var(--strek)}.tall button.on,.d-dognet .tall button.on{background:var(--valgt);color:var(--paa)}" +
    "label{display:block;font-size:16px;color:var(--svak);margin:14px 0 6px}input[type=text],input[type=number]{width:100%;box-sizing:border-box;font-size:18px;padding:13px 16px;border:2px solid var(--strek);border-radius:16px;background:var(--bak);color:var(--blekk)}.d-linja input{border-radius:10px}.tre{display:grid;grid-template-columns:repeat(auto-fit,minmax(110px,1fr));gap:10px}.hak{display:flex;align-items:center;gap:12px;font-size:18px;color:var(--blekk)}.hak input{width:26px;height:26px;margin:0;accent-color:var(--valgt)}.d-dognet .hak input{accent-color:#ff9b90}" +
    ".msg{border-radius:18px;padding:13px 18px;margin:0 0 12px;font-size:17px;line-height:1.35;background:var(--flate)}.msg.good{background:#2f8a55;color:#fff}.msg.warn{background:var(--gul);color:#26363b}.msg.bad{background:var(--feil);color:#fff}.d-dognet .msg.bad{color:#14162b}.tomt{display:flex;align-items:center;gap:16px;background:var(--flate);border-radius:var(--rund);padding:20px;margin-bottom:12px}.tomt b{display:block;font-size:22px;font-weight:600}.tomt .mat{width:66px;height:66px}" +
    ".oppg{display:flex;align-items:center;gap:14px;width:100%;box-sizing:border-box;text-align:left;border:0;background:none;color:var(--blekk);padding:11px 0;cursor:pointer;font-size:16px}.oppg+.oppg{border-top:1px solid var(--strek)}.oppg .mat{width:46px;height:46px}.oppg b{display:block;font-size:19px;font-weight:600;line-height:1.2}.oppg span.vekst>span{color:var(--svak)}.oppg.av{opacity:.55}.pil{flex:none;width:22px;height:22px;color:var(--svak)}.liste{padding:6px 18px}" +
    ".stort{font-size:46px;font-weight:600;line-height:1;margin:6px 0 2px}.h{display:flex;gap:12px;padding:11px 0;border:0;border-top:1px solid var(--strek);font-size:17px}.h:first-of-type{border-top:0}.h .t{min-width:96px;color:var(--svak);font-size:15px;line-height:1.5}.lvl{background:var(--bak);color:var(--svak);border-radius:99px;padding:3px 11px;font-size:15px;font-weight:600}.d-dognet .lvl{background:var(--strek)}details summary{cursor:pointer;font-size:18px;font-weight:600;color:var(--svak);padding:6px 4px}details .card{margin-top:8px}" +
    ".drakter{display:grid;grid-template-columns:1fr 1fr;gap:12px}.drakt{border:3px solid transparent;border-radius:22px;background:var(--flate);color:var(--blekk);padding:8px 8px 12px;text-align:left;cursor:pointer;font-size:16px}.drakt img{display:block;width:100%;border-radius:15px;margin-bottom:10px}.drakt b{display:block;font-size:20px;font-weight:600;padding:0 6px}.drakt span{color:var(--svak);padding:0 6px;display:block}.drakt.on{border-color:var(--valgt)}.drakt.enkel{grid-column:1/-1;padding:14px 10px}" +
    ".gate{min-height:100vh;background:var(--bak)}.d-huset .gate{background:" + FJELL + " 50% 22vh/max(100%,760px) 16vh no-repeat,linear-gradient(#a9d9ea,#a9d9ea) top/100% 37vh no-repeat,var(--bak)}.d-fargene .gate{background:var(--bak)}.lock{background:var(--valgt);color:var(--paa);box-shadow:none}.d-huset .lock{border:5px solid #fffcf5;box-sizing:content-box}.pad h2{font-weight:600;font-size:30px}.pad .hint{color:var(--svak);font-size:17px}.d-huset .pad .hint{color:#26363b}.dot{border-color:var(--svak)}.dot.on{background:var(--valgt);border-color:var(--valgt)}.perr{color:var(--feil)}.key{border:0;background:var(--flate);color:var(--blekk);box-shadow:none;border-radius:24px}.d-linja .key{border-radius:12px}.key:active{background:var(--strek)}.key.fn{background:none;color:var(--svak)}.key.ok{background:var(--valgt);color:var(--paa)}" +
    "@media(max-width:700px){.topp{padding:12px 14px 14px}.d-huset .topp{padding-bottom:26px;background-size:760px 96px;background-position:50% 100%}.over h2{font-size:20px}.over .btn{padding:0 16px;font-size:16px;min-height:46px}.wrap{padding:12px 12px calc(96px + env(safe-area-inset-bottom))}.linje{gap:10px}.linje h1{font-size:25px}.linje .sub{font-size:15px;line-height:1.25}.linje .hodet,.d-huset .linje .hodet{width:58px;height:58px}.chip{padding:9px 11px 11px;border-radius:16px}.chip b{font-size:18px}.chip span{font-size:13px;line-height:1.2;display:block}" +
    ".tabs{position:fixed;z-index:3;left:0;right:0;bottom:0;margin:0;gap:2px;padding:6px 6px calc(6px + env(safe-area-inset-bottom));background:var(--flate);border-top:1px solid var(--strek)}.tab{flex:1;min-width:0;flex-direction:column;justify-content:center;gap:2px;font-size:12.5px;padding:5px 1px;min-height:54px;border-radius:18px;position:relative}.d-linja .tab{border-radius:12px}.tab .badge{position:absolute;top:2px;left:54%;min-width:20px;height:20px;line-height:20px;font-size:12px}.card{padding:16px}.mat{width:52px;height:52px}.drakt b{font-size:18px}.drakt span{font-size:14px}.stort{font-size:40px}}";
  var IK = { godkjenn: "<path d='M5 12.500l4.500 4.500L19 7.500'/>", oppdrag: "<path d='M12 3l2.700 5.600 6.100.8-4.500 4.200 1.100 6.100L12 16.800 6.600 19.700l1.100-6.100L3.200 9.400l6.100-.8z'/>", uke: "<path d='M4 6.500h16V20H4zM4 10.500h16M8 3.500v5M16 3.500v5'/>", enheter: "<rect x='3' y='5' width='18' height='12' rx='2'/><path d='M8 20.500h8'/>",
    utseende: "<path d='M12 3.500a8.500 8.500 0 1 0 0 17c1.800 0 2-1.500 1.300-2.500-.8-1.200 0-2.700 1.500-2.700h2.200c2 0 3.500-1.500 3.500-3.500 0-4.700-3.800-8.300-8.500-8.300z'/><path d='M7.500 12v.1M9.500 8v.1M14.500 8v.1'/>", las: "<rect x='5' y='11' width='14' height='9.500' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/>", meny: "<path d='M4 7h16M4 12h16M4 17h16'/>", pil: "<path d='M9 5l7 7-7 7'/>" };
  function ik(n, kl) { return "<span class='" + (kl || "ik") + "'><svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round' aria-hidden='true'>" + IK[n] + "</svg></span>"; }
  function mat(n) { return "<span class='mat'>" + window.FOTegn.gjor(n) + "</span>"; }
  var tegner = null, skrifter = {};
  // Tegningene og skriften hentes bare når familien har valgt et utseende
  function pynt(look, v) {
    if (!FARGER[look]) { return Promise.resolve(); }
    var s = SKRIFT[look], q = v ? "?v=" + v : "";
    if (!skrifter[look]) { skrifter[look] = true; var f = document.createElement("style"); f.textContent = "@font-face{font-family:" + s[0] + ";src:url(" + MAPPE + "tavle/" + s[1] + ".woff2) format('woff2');font-weight:" + s[2] + ";font-display:swap}"; document.head.appendChild(f); }
    tegner = tegner || (window.FOTegn ? Promise.resolve() : new Promise(function (ok) { var x = document.createElement("script"); x.src = MAPPE + "tavle/tegninger.js" + q; x.onload = x.onerror = ok; document.head.appendChild(x); }));
    return tegner;
  }
  function oversett(rot) { if (window.FOSprak) { window.FOSprak.tre(rot); } }

  class Panel extends HTMLElement {
    constructor() { super(); this.attachShadow({ mode: "open" }); this.tab = "godkjenn"; this.data = null; this.msg = null; this.edit = null; this.confirmDel = null; this.confirmReset = false; this.gate = null; this.pinMsg = null; this.pinBuf = ""; this.pinFirst = null; this.pinBusy = false; this.pinShake = false; this.barn = null; this.look = ""; this.dark = false; this.bonusMin = 15; this.why = ""; }
    set hass(h) { this._hass = h; if (!this._started) { this._started = true; this.start(); this._t = setInterval(this.load.bind(this, true), 15000); } }
    set narrow(v) { var ny = v !== this._smal; this._smal = v; if (ny && this.look && this.gate) { this.render(); } } set panel(v) {} set route(v) {}
    disconnectedCallback() { clearInterval(this._t); this._started = false; if (this._kd) { window.removeEventListener("keydown", this._kd); this._kd = null; } }
    ws(type, extra) { return this._hass.callWS(Object.assign({ type: "familie_oppdrag/" + type }, this.barn && type.indexOf("pin_") ? { barn: this.barn } : {}, extra || {})).then(sprak); }
    pen() { return !!(this.look && window.FOTegn); }
    // Farger, skrift og ramme rundt siden
    drakt(d) { this.look = FARGER[d.look] ? d.look : ""; this.dark = !!d.dark; return pynt(this.look, d.version); }
    skall(inn) {
      if (!this.pen()) { return "<style>" + CSS + "</style>" + inn; }
      var f = this.farge(), k = this.look === "linja" && this.dark ? "linja_mork" : this.look;
      return "<style>" + CSS + ":host{" + FARGER[k] + "}" + PEN + "</style><div class='d-" + this.look + "' style='--farge:" + esc(f) + "'>" + inn + "</div>";
    }
    meg() { var d = this.data, n = 0, c = d ? d.children.filter(function (x, i) { if (x.id === d.child_id) { n = i; return true; } return false; })[0] : null; return c ? [c, n] : [{}, 0]; }
    farge() { return /^#[0-9a-f]{6}$/i.test(this.meg()[0].color || "") ? this.meg()[0].color : "#16130f"; }
    hode(c, n) { return "<span class='hodet' style='background:" + (/^#[0-9a-f]{6}$/i.test(c.color || "") ? c.color : "#1c8a55") + "'>" + window.FOTegn.dyr(c.avatar, n) + "</span>"; }
    start() { var s = this; return this.ws("pin_status").then(function (g) { return s.drakt(g).then(function () { return g; }); }).then(function (g) { s.gate = g.has_pin ? (g.unlocked ? "open" : "unlock") : "setup"; if (s.gate === "open") { return s.load(); } s.render(); }, function (e) { s.msg = { c: "bad", t: (e && e.message) || "Får ikke kontakt med Home Assistant." }; s.render(); }); }
    vGate() {
      var setup = this.gate === "setup", again = setup && this.pinFirst, n = this.pinBuf.length, dots = "", k;
      for (k = 0; k < Math.max(4, n); k++) { dots += "<div class='dot" + (k < n ? " on" : "") + "'></div>"; }
      var title = setup ? (again ? "Skriv PIN igjen" : "Velg en PIN") : "Skriv PIN";
      var hint = setup ? (again ? "Bare for å være sikker på at den ble riktig." : "4 til 8 siffer. Brukes hver gang voksne åpner Foreldre.") : "Låser opp godkjenning og innstillinger.";
      var icon = "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='11' width='16' height='10' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/></svg>";
      var keys = "";
      for (k = 1; k <= 9; k++) { keys += "<button class='key' data-k='" + k + "'>" + k + "</button>"; }
      keys += "<button class='key fn' data-k='back' aria-label='Slett'" + (n ? "" : " disabled") + ">⌫</button><button class='key' data-k='0'>0</button><button class='key ok' data-k='ok' aria-label='OK'" + (n >= 4 ? "" : " disabled") + ">✓</button>";
      return "<div class='gate'><div class='pad'><div class='lock'>" + icon + "</div><h2>" + title + "</h2><div class='hint'>" + hint + "</div>" +
        "<div class='dots" + (this.pinShake ? " shake" : "") + "'>" + dots + "</div><div class='perr'>" + esc(this.pinMsg || "") + "</div><div class='keys'>" + keys + "</div></div></div>";
    }
    bindGate() {
      var s = this;
      [].forEach.call(s.shadowRoot.querySelectorAll("[data-k]"), function (el) { el.addEventListener("click", function () { s.pinKey(el.getAttribute("data-k")); }); });
      if (!s._kd) { s._kd = function (ev) { if (s.gate !== "setup" && s.gate !== "unlock") { return; } if (/^[0-9]$/.test(ev.key)) { s.pinKey(ev.key); } else if (ev.key === "Backspace") { s.pinKey("back"); } else if (ev.key === "Enter") { s.pinKey("ok"); } }; window.addEventListener("keydown", s._kd); }
      if (s.pinShake) { s.pinShake = false; }
    }
    pinFail(msg) { var s = this; s.pinMsg = msg; s.pinBuf = ""; s.pinShake = true; s.render(); }
    pinKey(k) {
      var s = this;
      if (s.pinBusy) { return; }
      if (k === "back") { s.pinBuf = s.pinBuf.slice(0, -1); s.pinMsg = null; s.render(); return; }
      if (k === "ok") { if (s.pinBuf.length >= 4) { s.pinSubmit(); } return; }
      if (s.pinBuf.length >= 8) { return; }
      s.pinBuf += k; s.pinMsg = null; s.render();
      if (s.pinBuf.length === 8) { s.pinSubmit(); }
    }
    pinSubmit() {
      var s = this, pin = s.pinBuf;
      if (s.gate === "setup" && !s.pinFirst) { s.pinFirst = pin; s.pinBuf = ""; s.pinMsg = null; s.render(); return; }
      if (s.gate === "setup" && s.pinFirst !== pin) { s.pinFirst = null; s.pinFail("De to PIN-ene var ikke like. Prøv igjen."); return; }
      s.pinBusy = true;
      s.ws(s.gate === "setup" ? "pin_setup" : "pin_unlock", { pin: pin }).then(function () {
        s.pinBusy = false; s.pinBuf = ""; s.pinFirst = null; s.pinMsg = null; s.gate = "open";
        if (s._kd) { window.removeEventListener("keydown", s._kd); s._kd = null; }
        s.load();
      }, function (e) { s.pinBusy = false; s.pinFirst = null; s.pinFail((e && e.message) || "Det gikk ikke."); });
    }
    load(poll) { var s = this; if (s.gate !== "open") { return Promise.resolve(); } var forBarn = s.barn; return this.ws("state").then(function (d) { if (forBarn !== s.barn) { return; } s.data = d; if (d.look !== undefined && (d.look !== s.look || d.dark !== s.dark)) { s.drakt(d).then(function () { s.render(); }); } if (poll && (s.edit || (s.shadowRoot.activeElement && ["INPUT", "SELECT"].indexOf(s.shadowRoot.activeElement.tagName) >= 0))) { return; } s.render(); }, function (e) { if (e && e.code === "pin_kreves") { s.gate = "unlock"; s.data = null; s.pinMsg = "Låst etter en stund uten bruk. Skriv PIN igjen."; s.render(); return; } s.msg = { c: "bad", t: (e && e.message) || "Får ikke kontakt med Home Assistant." }; s.render(); }); }
    run(type, extra, okText) {
      var s = this; s.msg = null;
      return this.ws(type, extra).then(function (r) { if (okText) { s.msg = { c: "good", t: okText }; } return s.load().then(function () { return r; }); },
        function (e) { if (e && e.code === "pin_kreves") { s.gate = "unlock"; s.data = null; s.pinMsg = "Låst etter en stund uten bruk. Skriv PIN igjen."; s.render(); return; } s.msg = { c: "bad", t: (e && e.message) || "Det gikk ikke." }; s.render(); });
    }
    render() {
      var d = this.data, sr = this.shadowRoot, scroll = this.scrollTop;
      if (this.gate === "setup" || this.gate === "unlock") { sr.innerHTML = this.skall(this.vGate()); oversett(sr); this.bindGate(); return; }
      if (!d) { sr.innerHTML = this.skall("<div class='wrap'>" + (this.msg ? "<div class='msg bad'>" + esc(this.msg.t) + "</div>" : "Laster …") + "</div>"); oversett(sr); return; }
      var sm = d.summary, pending = d.submissions.filter(function (x) { return x.status === "venter"; }),
        carries = d.carries.filter(function (x) { return x.status === "venter"; }), books = d.books.filter(function (x) { return x.status === "venter"; }),
        n = pending.length + carries.length + books.length;
      if (this.pen()) { this.finRender(pending, carries, books, n); this.scrollTop = scroll; return; }
      var h = "<style>" + CSS + "</style><div class='wrap'><h1>Foreldre – " + esc(d.child) + "</h1><div class='sub'>Godkjenn, rediger oppdrag og se uka. <a href='#' data-lock='1' style='color:var(--primary-color)'>Lås</a> · <a href='#' data-tab='utseende' style='color:var(--primary-color)'>Utseende</a></div>";
      h += "<div class='chips'>" + (this.tid() ? "<div class='chip'><b>" + sm.remaining_minutes + " min</b><span>skjermtid igjen i dag</span></div>" : "") + "<div class='chip'><b>" + sm.kr_today + " / " + sm.money_day_cap + " kr</b><span>i dag</span></div><div class='chip'><b>" + sm.kr_week_total + " kr</b><span>denne uka</span></div></div>";
      if (d.children && d.children.length > 1) { h = h.replace("<h1>", "<div class='kids'>" + d.children.map(function (c) { var w = d.waiting[c.id]; return "<button class='kid" + (c.id === d.child_id ? " on" : "") + "' data-kid='" + esc(c.id) + "'>" + esc(c.name) + (w ? "<span class='badge'>" + w + "</span>" : "") + "</button>"; }).join("") + "</div><h1>"); }
      if (sm.active_session) { h += "<div class='msg warn'>Økt i gang: " + esc((d.device_info[sm.active_session.device] || {}).name || sm.active_session.device) + ", " + sm.active_session.minutes + " min.</div>"; }
      if (this.msg) { h += "<div class='msg " + this.msg.c + "'>" + esc(this.msg.t) + "</div>"; }
      var tabs = [["godkjenn", "Godkjenn" + (n ? "<span class='badge'>" + n + "</span>" : "")], ["oppdrag", "Oppdrag"], ["uke", "Uke"], ["enheter", "Skjermer"]].filter(function (t) { return t[0] !== "enheter" || this.tid(); }, this);
      if (this.tab === "enheter" && !this.tid()) { this.tab = "godkjenn"; }
      h += "<div class='tabs'>" + tabs.map(function (t) { return "<div class='tab" + (this.tab === t[0] ? " on" : "") + "' data-tab='" + t[0] + "'>" + t[1] + "</div>"; }, this).join("") + "</div>";
      h += this.tab === "godkjenn" ? this.vApprove(pending, carries, books) : this.tab === "oppdrag" ? this.vTasks() : this.tab === "uke" ? this.vWeek() : this.tab === "utseende" ? this.vLook() : this.vDevices();
      sr.innerHTML = h + "</div>"; oversett(sr); this.bind(); this.scrollTop = scroll;
    }
    // ---------- siden i ett av de fire utseendene ----------
    finRender(p, c, b, n) {
      var s = this, d = this.data, sm = d.summary, sr = this.shadowRoot, m = this.meg(), flere = d.children.length > 1;
      if (this.tab === "enheter" && !this.tid()) { this.tab = "godkjenn"; }
      function maaler(a, t) { return "<i class='maaler'><i style='width:" + Math.max(0, Math.min(100, Math.round(100 * a / Math.max(1, t)))) + "%'></i></i>"; }
      function chip(b_, t, a, av) { return "<div class='chip'><b>" + b_ + "</b><span>" + t + "</span>" + maaler(a, av) + "</div>"; }
      var h = "<header class='topp'><div class='inni'>" + (flere ? "<div class='kids'>" + d.children.map(function (x, i) { var w = d.waiting[x.id]; return "<button class='kid" + (x.id === d.child_id ? " on" : "") + "' aria-pressed='" + (x.id === d.child_id) + "' data-kid='" + esc(x.id) + "'>" + s.hode(x, i) + "<span>" + esc(x.name) + "</span>" + (w ? "<span class='badge'>" + w + "</span>" : "") + "</button>"; }).join("") + "</div>" : "") +
        "<div class='linje'>" + (this._smal ? "<button class='rund' data-meny='1' aria-label='Meny'>" + ik("meny", "") + "</button>" : "") + this.hode(m[0], m[1]) + "<div class='vekst'><h1>" + esc(d.child) + "</h1><div class='sub'>" + (n ? n + " venter på godkjenning" : "Alt er godkjent") + "</div></div><button class='rund' data-lock='1' aria-label='Lås'>" + ik("las", "") + "</button></div>" +
        "<div class='chips'>" + (this.tid() ? chip(sm.remaining_minutes + " min", "skjermtid igjen i dag", sm.remaining_minutes, sm.allowed_minutes) : "") + chip(sm.kr_today + " / " + sm.money_day_cap + " kr", "i dag", sm.kr_today, sm.money_day_cap) + chip(sm.kr_week_total + " kr", "denne uka", sm.kr_week_total, sm.money_week_cap) + "</div></div></header><div class='wrap'><nav class='tabs'>" +
        [["godkjenn", "Godkjenn"], ["oppdrag", "Oppdrag"], ["uke", "Uke"], ["enheter", "Skjermer"], ["utseende", "Utseende"]].filter(function (t) { return t[0] !== "enheter" || s.tid(); }).map(function (t) { return "<button class='tab" + (s.tab === t[0] ? " on" : "") + "' aria-pressed='" + (s.tab === t[0]) + "' data-tab='" + t[0] + "'>" + ik(t[0]) + "<span>" + t[1] + "</span>" + (t[0] === "godkjenn" && n ? "<span class='badge'>" + n + "</span>" : "") + "</button>"; }).join("") + "</nav>";
      if (sm.active_session) { h += "<div class='msg warn'>Økt i gang: " + esc((d.device_info[sm.active_session.device] || {}).name || sm.active_session.device) + ", " + sm.active_session.minutes + " min.</div>"; }
      if (this.msg) { h += "<div class='msg " + this.msg.c + "' role='status'>" + esc(this.msg.t) + "</div>"; }
      h += this.tab === "godkjenn" ? this.fGodkjenn(p, c, b) : this.tab === "oppdrag" ? this.fOppdrag() : this.tab === "uke" ? this.fUke() : this.tab === "utseende" ? this.vLook() : this.fSkjermer();
      sr.innerHTML = this.skall(h + "</div>"); oversett(sr); this.bind();
    }
    pilles(m, kr) { return "<div class='pills'>" + (this.tid() ? "<span class='pill'>+" + m + " min</span>" : "") + "<span class='pill kr'>+" + kr + " kr</span></div>"; }
    sak(tegn, tittel, meta, resten, ja, nei) {
      function kn(x, kl) { return "<button class='btn" + kl + "' data-run='" + x[0] + "' data-p='" + esc(JSON.stringify(x[1])) + "' data-ok='" + x[2] + "'>" + x[3] + "</button>"; }
      return "<div class='card'><div class='sak'>" + tegn + "<div class='vekst'><div class='name'>" + tittel + "</div><div class='meta'>" + meta + "</div>" + resten + "</div></div><div class='row'>" + kn(ja, "") + kn(nei, " red") + "</div></div>";
    }
    fGodkjenn(p, c, b) {
      var h = "", s = this, alle = p.length + c.length + b.filter(function (x) { return !x.duplicate; }).length;
      if (!p.length && !c.length && !b.length) { h += "<div class='tomt'><span class='mat'>" + window.FOTegn.svg(window.FOTegn.STJERNE) + "</span><div><b>Alt er godkjent</b><span>Når noen melder et oppdrag ferdig, kommer det her.</span></div></div>"; }
      else { h += "<div class='over'><h2>Venter på dere</h2>" + (alle > 1 ? "<button class='btn' data-alle='1'>Godkjenn alle (" + alle + ")</button>" : "") + "</div>"; }
      p.forEach(function (x) { h += s.sak(mat(x.task_name), esc(x.task_name), "Meldt " + s.when(x.ts), s.pilles(x.minutes, x.kr) + (x.message ? "<div class='boble'>" + esc(x.message) + "</div>" : "") + bevis(x), ["approve", { sid: x.sid }, "Godkjent.", "Godkjenn"], ["reject", { sid: x.sid, reason: "Ikke ferdig" }, "Sendt tilbake.", "Ikke ferdig"]); });
      c.forEach(function (x) { h += s.sak("<span class='mat'>" + window.FOTegn.skjerm("") + "</span>", "Spare " + x.minutes + " min til i morgen", "Bedt om " + s.when(x.ts), "", ["carry_decide", { rid: x.rid, approve: true }, "Godkjent.", "Godkjenn"], ["carry_decide", { rid: x.rid, approve: false }, "Avslått.", "Avslå"]); });
      b.forEach(function (x) { h += s.sak(mat("bok"), "Bok: «" + esc(x.title) + "»", "Meldt " + s.when(x.ts), x.duplicate ? "<div class='boble'><b>Boka er registrert før.</b> Godkjenn bare hvis det er en ny lesing.</div>" : "", ["book_decide", { bid: x.bid, approve: true, override: !!x.duplicate }, "Godkjent.", x.duplicate ? "Godkjenn likevel" : "Godkjenn"], ["book_decide", { bid: x.bid, approve: false }, "Avslått.", "Avslå"]); });
      if (this.tid()) {
        h += "<div class='card'><div class='name'>Gi bonustid</div><div class='meta'>Ekstra skjermtid i dag, utenom dagsmaksen. Følger ikke med til i morgen.</div><div class='tall' style='margin:14px 0 10px'>" + [5, 10, 15, 30, 45, 60].map(function (m) { return "<button data-min='" + m + "' aria-pressed='" + (m === s.bonusMin) + "' class='" + (m === s.bonusMin ? "on" : "") + "'>" + m + "</button>"; }).join("") + "</div>" +
          "<input type='text' id='bonusreason' maxlength='100' aria-label='Hvorfor (valgfritt)' placeholder='Hvorfor (valgfritt)' value='" + esc(this.why) + "'><div class='row'><button class='btn' data-bonus='1'>Gi " + s.bonusMin + " min ekstra</button></div></div>";
      }
      return h;
    }
    fOppdrag() {
      var s = this, d = this.data, h = "<div class='over'><h2>Oppdragene til " + esc(d.child) + "</h2><button class='btn' data-new='1'>+ Nytt oppdrag</button></div>";
      if (this.edit) { h += this.fSkjema(this.edit); if (!this.edit.id) { return h; } }
      h += "<div class='card liste'>" + d.all_tasks.filter(function (t) { return !s.edit || s.edit.id !== t.id; }).map(function (t) {
        return "<button class='oppg" + (t.active ? "" : " av") + "' data-edit='" + esc(t.id) + "'>" + mat(t.name) + "<span class='vekst'><b>" + esc(t.name) + "</b><span>" + (t.active ? s.belonning(t.minutes, t.kr) + (t.max_per_day > 1 ? " · maks " + t.max_per_day + " per dag" : "") : "Skjult") + "</span></span>" + ik("pil", "pil") + "</button>"; }).join("") + "</div>";
      return h;
    }
    fSkjema(t) {
      var tid = this.tid(), sikker = this.confirmDel === t.id && t.id;
      return "<div class='card'><div class='sak'>" + mat(t.name) + "<div class='vekst'><div class='name'>" + (t.id ? "Rediger oppdrag" : "Nytt oppdrag") + "</div></div></div>" +
        "<label for='f_name'>Navn</label><input type='text' id='f_name' value='" + esc(t.name) + "'><label for='f_desc'>Beskrivelse</label><input type='text' id='f_desc' value='" + esc(t.description) + "'><label for='f_cat'>Kategori</label><input type='text' id='f_cat' value='" + esc(t.category) + "'>" +
        "<div class='tre'><div" + (tid ? "" : " hidden") + "><label for='f_min'>Minutter</label><input type='number' id='f_min' value='" + esc(t.minutes) + "' min='0' step='5'></div><div><label for='f_kr'>Kroner</label><input type='number' id='f_kr' value='" + esc(t.kr) + "' min='0'></div><div><label for='f_max'>Ganger per dag</label><input type='number' id='f_max' value='" + esc(t.max_per_day) + "' min='1'></div></div>" +
        "<label class='hak'><input type='checkbox' id='f_wd'" + (t.weekdays_only ? " checked" : "") + "><span>Bare hverdager</span></label><label class='hak'><input type='checkbox' id='f_act'" + (t.active ? " checked" : "") + "><span>Vises for " + esc(this.data.child) + "</span></label><label class='hak'><input type='checkbox' id='f_foto'" + (t.photo ? " checked" : "") + "><span>Be om bilde når det er gjort</span></label>" +
        "<div class='row'><button class='btn' data-save='1'>Lagre</button><button class='btn alt' data-cancel='1'>Avbryt</button>" + (t.id ? "<button class='btn red" + (sikker ? " sikker" : "") + "' data-del='" + esc(t.id) + "'>" + (sikker ? "Trykk igjen for å slette" : "Slett") + "</button>" : "") + "</div></div>";
    }
    fUke() {
      var d = this.data, sm = d.summary, owed = sm.kr_week_total - sm.kr_paid_out_week, l = this.hendelser();
      return "<div class='card'><div class='name'>Å betale ut</div><div class='stort'>" + owed + " kr</div><div class='meta'>Oppdrag: " + sm.kr_week_tasks + " kr (maks " + sm.money_week_cap + ") · Bøker: " + sm.kr_week_books + " kr · Utbetalt: " + sm.kr_paid_out_week + " kr</div>" +
        (owed > 0 ? "<div class='row'><button class='btn' data-run='payout' data-p='{}' data-ok='Markert som utbetalt.'>Marker " + owed + " kr som utbetalt</button></div>" : "") + "<div class='meta' style='margin-top:12px'>Dette bare markerer utbetalingen. Du gir pengene selv.</div></div>" +
        "<div class='over'><h2>Siste hendelser</h2></div><div class='card liste'>" + (l || "<div class='h'>Ingenting ennå.</div>") + "</div>" +
        "<details" + (this.confirmReset ? " open" : "") + "><summary>Nullstill " + esc(d.child) + "</summary><div class='card'><div class='meta'>Setter alt regnskap og alt som venter til null. En økt som pågår avsluttes. Historikken beholdes, men dette kan ikke angres.</div><div class='row'><button class='btn red" + (this.confirmReset ? " sikker" : "") + "' data-reset='1'>" + (this.confirmReset ? "Trykk igjen for å nullstille" : "Nullstill alt") + "</button></div></div></details>";
    }
    fSkjermer() {
      var h = "", l = this.data.screens;
      l.forEach(function (x) {
        h += "<div class='card'><div class='sak'><span class='mat'>" + window.FOTegn.skjerm(x.name) + "</span><div class='vekst'><div class='name'>" + esc(x.name) + "</div><div class='pills'><span class='lvl'>" + (x.level === "automatisk" ? "Stoppes automatisk" : "Barnet stopper selv") + "</span></div></div></div>" +
          (x.failed ? "<div class='msg bad' style='margin:12px 0 0'>Den stoppet ikke sist. Se etter at den er på nett, og stopp den selv.</div>" : "") + (x.adult ? "<div class='msg warn' style='margin:12px 0 0'>En voksen bruker den. Den stoppes ikke før du er ferdig.</div>" : "") +
          (x.controlled ? "<div class='row'><button class='btn" + (x.adult ? "" : " alt") + "' data-run='adult' data-p='" + esc(JSON.stringify({ screen: x.id, on: !x.adult })) + "' data-ok='" + (x.adult ? "Barnas regler gjelder igjen." : "Skjermen er din.") + "'>" + (x.adult ? "Jeg er ferdig" : "Jeg skal bruke den") + "</button></div>" : "") + "</div>";
      });
      return (h || "<div class='msg'>Ingen skjermer er lagt inn ennå.</div>") + "<div class='meta' style='padding:0 6px'>Skjermer legges til og endres under Innstillinger → Enheter og tjenester → Familie-oppdrag.</div>";
    }
    // Valget av utseende. Finnes også når siden er enkel, så alle kan prøve
    vLook() {
      var na = this.data.look || "", q = this.data.version ? "?v=" + this.data.version : "", pen = this.pen();
      var stil = pen ? "" : "<style>.drakter{display:grid;grid-template-columns:1fr 1fr;gap:12px}.drakt{border:2px solid var(--divider-color);border-radius:14px;background:var(--card-background-color);color:var(--primary-text-color);padding:8px 8px 12px;text-align:left;cursor:pointer;font:inherit}.drakt img{display:block;width:100%;border-radius:8px;margin-bottom:8px}.drakt b,.drakt span{display:block;padding:0 6px}.drakt span{color:var(--secondary-text-color);font-size:14px}.drakt.on{border-color:var(--primary-color)}.drakt.enkel{grid-column:1/-1}</style>";
      return stil + (pen ? "<div class='over'><h2>Velg utseende</h2></div>" : "") + "<div class='meta' style='padding:0 4px 12px'>Gjelder familietavla, barnas sider og denne siden. Barna kan velge sitt eget på siden sin.</div><div class='drakter'>" +
        [["huset", "Huset", "Familien i det røde huset"], ["kjoleskapet", "Kjøleskapet", "Lapper, bilder og bokstavmagneter"], ["fargene", "Fargene", "En farge til hver, lett å lese på avstand"], ["dognet", "Døgnet", "Mørkt og rolig, dagen som en klokke"], ["linja", "Tidslinja", "Alle på samme tidslinje"], ["", "Enkel", "Følger fargene i Home Assistant. Tavla endres ikke."]].map(function (x) {
          return "<button class='drakt" + (x[0] ? "" : " enkel") + (na === x[0] ? " on" : "") + "' aria-pressed='" + (na === x[0]) + "' data-look='" + x[0] + "'>" + (x[0] ? "<img alt='' src='" + MAPPE + "tavle/vis-" + x[0] + ".jpg" + q + "'>" : "") + "<b>" + x[1] + "</b><span>" + x[2] + "</span></button>"; }).join("") + "</div>";
    }
    tid() { return this.data.settings.screen_time !== false; }
    belonning(minutes, kr) { return (this.tid() ? "+" + minutes + " min, " : "") + "+" + kr + " kr"; }
    when(ts) { var x = new Date(ts); return x.toLocaleString(norsk() ? "nb-NO" : window.FOSprak.sted(), { weekday: "short", hour: "2-digit", minute: "2-digit" }); }
    vApprove(p, c, b) {
      var h = !this.tid() ? "" : "<div class='card'><div class='name'>Gi bonustid</div><div class='meta'>Ekstra skjermtid i dag, utenom dagsmaksen. Følger ikke med til i morgen.</div>" +
        "<label>Minutter</label><select id='bonusmin'>" + [5, 10, 15, 20, 30, 45, 60].map(function (m) { return "<option value='" + m + "'" + (m === 15 ? " selected" : "") + ">" + m + " min</option>"; }).join("") + "</select>" +
        "<label>Hvorfor (valgfritt)</label><input type='text' id='bonusreason' maxlength='100' placeholder='F.eks. hjalp til med oppvasken'>" +
        "<div class='row'><button class='btn' data-bonus='1'>Gi bonustid</button></div></div>";
      if (!p.length && !c.length && !b.length) { return h + "<div class='msg good'>Ingenting venter på godkjenning.</div>"; }
      var alle = p.length + c.length + b.filter(function (x) { return !x.duplicate; }).length;
      if (alle > 1) { h += "<div class='row'><button class='btn' data-alle='1'>Godkjenn alle (" + alle + ")</button></div>"; }
      p.forEach(function (x) { h += "<div class='card'><div class='name'>" + esc(x.task_name) + "</div><div class='meta'>Meldt " + this.when(x.ts) + " · " + this.belonning(x.minutes, x.kr) + (x.message ? "<br>" + esc(this.data.child) + " skriver: «" + esc(x.message) + "»" : "") + bevis(x) + "</div><div class='row'><button class='btn' data-run='approve' data-p='" + esc(JSON.stringify({ sid: x.sid })) + "' data-ok='Godkjent.'>Godkjenn</button><button class='btn red' data-run='reject' data-p='" + esc(JSON.stringify({ sid: x.sid, reason: "Ikke ferdig" })) + "' data-ok='Sendt tilbake.'>Ikke ferdig</button></div></div>"; }, this);
      c.forEach(function (x) { h += "<div class='card'><div class='name'>Spare " + x.minutes + " min til i morgen</div><div class='meta'>Bedt om " + this.when(x.ts) + "</div><div class='row'><button class='btn' data-run='carry_decide' data-p='" + esc(JSON.stringify({ rid: x.rid, approve: true })) + "' data-ok='Godkjent.'>Godkjenn</button><button class='btn red' data-run='carry_decide' data-p='" + esc(JSON.stringify({ rid: x.rid, approve: false })) + "' data-ok='Avslått.'>Avslå</button></div></div>"; }, this);
      b.forEach(function (x) { h += "<div class='card'><div class='name'>Bok: «" + esc(x.title) + "»</div><div class='meta'>Meldt " + this.when(x.ts) + (x.duplicate ? "<br><b>Boka er registrert før.</b> Godkjenn bare hvis det er en ny lesing." : "") + "</div><div class='row'><button class='btn' data-run='book_decide' data-p='" + esc(JSON.stringify({ bid: x.bid, approve: true, override: !!x.duplicate })) + "' data-ok='Godkjent.'>" + (x.duplicate ? "Godkjenn likevel" : "Godkjenn") + "</button><button class='btn red' data-run='book_decide' data-p='" + esc(JSON.stringify({ bid: x.bid, approve: false })) + "' data-ok='Avslått.'>Avslå</button></div></div>"; }, this);
      return h;
    }
    vTasks() {
      var d = this.data, h = "<div class='row'><button class='btn' data-new='1'>+ Nytt oppdrag</button></div>";
      if (this.edit) { h += this.vForm(this.edit); }
      d.all_tasks.forEach(function (t) {
        h += "<div class='card'><div class='name'>" + esc(t.name) + (t.active ? "" : " <span class='lvl'>av</span>") + "</div><div class='meta'>" + esc(t.category || "") + " · " + this.belonning(t.minutes, t.kr) + (t.max_per_day > 1 ? " · maks " + t.max_per_day + " per dag" : "") + "</div><div class='row'>" +
          "<button class='btn alt' data-edit='" + esc(t.id) + "'>Rediger</button>" +
          "<button class='btn alt' data-run='task_save' data-p='" + esc(JSON.stringify({ task: { id: t.id, name: t.name, active: !t.active } })) + "' data-ok='" + (t.active ? "Slått av." : "Slått på.") + "'>" + (t.active ? "Slå av" : "Slå på") + "</button>" +
          "<button class='btn red' data-del='" + esc(t.id) + "'>" + (this.confirmDel === t.id ? "Trykk igjen for å slette" : "Slett") + "</button></div></div>";
      }, this);
      return h;
    }
    vForm(t) {
      return "<div class='card'><div class='name'>" + (t.id ? "Rediger oppdrag" : "Nytt oppdrag") + "</div>" +
        "<label>Navn</label><input type='text' id='f_name' value='" + esc(t.name) + "'>" +
        "<label>Beskrivelse</label><input type='text' id='f_desc' value='" + esc(t.description) + "'>" +
        "<label>Kategori</label><input type='text' id='f_cat' value='" + esc(t.category) + "'>" +
        "<label" + (this.tid() ? "" : " hidden style='display:none'") + ">Minutter</label><input" + (this.tid() ? "" : " hidden style='display:none'") + " type='number' id='f_min' value='" + esc(t.minutes) + "' min='0' step='5'>" +
        "<label>Kroner</label><input type='number' id='f_kr' value='" + esc(t.kr) + "' min='0'>" +
        "<label>Maks ganger per dag</label><input type='number' id='f_max' value='" + esc(t.max_per_day) + "' min='1'>" +
        "<label><input type='checkbox' id='f_wd'" + (t.weekdays_only ? " checked" : "") + "> Bare hverdager</label>" +
        "<label><input type='checkbox' id='f_act'" + (t.active ? " checked" : "") + "> Aktiv</label><label><input type='checkbox' id='f_foto'" + (t.photo ? " checked" : "") + "> Be om bilde når det er gjort</label>" +
        "<div class='row'><button class='btn' data-save='1'>Lagre</button><button class='btn alt' data-cancel='1'>Avbryt</button></div></div>";
    }
    vWeek() {
      var d = this.data, sm = d.summary, owed = sm.kr_week_total - sm.kr_paid_out_week, h = "";
      h += "<div class='card'><div class='name'>Uke fra " + esc(sm.week_start) + "</div><div class='meta'>Oppdrag: " + sm.kr_week_tasks + " kr (maks " + sm.money_week_cap + ") · Bøker: " + sm.kr_week_books + " kr · Utbetalt: " + sm.kr_paid_out_week + " kr</div><div class='name'>Å betale ut: " + owed + " kr</div>" +
        (owed > 0 ? "<div class='row'><button class='btn' data-run='payout' data-p='{}' data-ok='Markert som utbetalt.'>Marker " + owed + " kr som utbetalt</button></div>" : "") +
        "<div class='meta'>Dette bare markerer utbetalingen. Du gir pengene selv.</div></div>";
      h += "<div class='card'><div class='name'>Nullstill " + esc(d.child) + "</div><div class='meta'>Setter alt regnskap og alt som venter til null. En økt som pågår avsluttes. Historikken beholdes, men dette kan ikke angres.</div><div class='row'><button class='btn red' data-reset='1'>" + (this.confirmReset ? "Trykk igjen for å nullstille" : "Nullstill alt") + "</button></div></div>";
      h += "<div class='name' style='margin-top:14px'>Siste hendelser</div>" + this.hendelser();
      return h;
    }
    hendelser() {
      var d = this.data, h = "";
      var names = {}; d.submissions.forEach(function (s) { names[s.sid] = s.task_name; });
      d.history.slice(0, 40).forEach(function (e) {
        var t = e.type, nm = names[e.sid] || "oppdrag", x = null;
        if (t === "task_submitted") { x = "Meldt: " + e.task_name; } else if (t === "task_approved") { x = "Godkjent av " + e.by + ": " + nm + " (" + (e.minutes ? "+" + e.minutes + " min, " : "") + "+" + e.kr_paid + " kr)"; } else if (t === "task_rejected") { x = "Ikke godkjent av " + e.by + ": " + nm; }
        else if (t === "session_started") { x = "Startet " + (e.device_name || (d.device_info[e.device] || {}).name || e.device) + " " + e.minutes + " min"; } else if (t === "session_ended") { x = "Økt ferdig, " + e.used_minutes + " min brukt"; }
        else if (t === "carry_approved") { x = "Sparing godkjent av " + e.by + ": " + e.minutes + " min"; } else if (t === "book_approved") { x = "Bok godkjent av " + e.by + ": +" + e.kr + " kr"; } else if (t === "payout_marked") { x = "Utbetalt " + e.amount + " kr (" + e.by + ")"; } else if (t === "bonus_granted") { x = "Bonustid fra " + e.by + ": +" + e.minutes + " min" + (e.reason ? " (" + e.reason + ")" : ""); } else if (t === "nullstilt") { x = "Nullstilt av " + e.by; }
        if (x) { h += "<div class='h'><div class='t'>" + this.when(e.ts) + "</div><div>" + esc(x) + "</div></div>"; }
      }, this);
      return h;
    }
    vDevices() {
      var h = "<div class='meta'>Skjermer legges til og endres under Innstillinger → Enheter og tjenester → Familie-oppdrag.</div>";
      this.data.screens.forEach(function (x) {
        h += "<div class='card'><div class='name'>" + esc(x.name) + "</div><div class='meta'><span class='lvl'>" + (x.level === "automatisk" ? "Stoppes automatisk" : "Barnet stopper selv") + "</span></div>" +
          (x.failed ? "<div class='msg bad'>Den stoppet ikke sist. Se etter at den er på nett, og stopp den selv.</div>" : "") +
          (x.adult ? "<div class='msg warn'>En voksen bruker den. Den stoppes ikke før du er ferdig.</div>" : "") +
          (x.controlled ? "<div class='row'><button class='btn" + (x.adult ? "" : " alt") + "' data-run='adult' data-p='" + esc(JSON.stringify({ screen: x.id, on: !x.adult })) + "' data-ok='" + (x.adult ? "Barnas regler gjelder igjen." : "Skjermen er din.") + "'>" + (x.adult ? "Jeg er ferdig" : "Jeg skal bruke den") + "</button></div>" : "") + "</div>";
      });
      if (!this.data.screens.length) { h += "<div class='msg warn'>Ingen skjermer er lagt inn ennå.</div>"; }
      return h;
    }
    bind() {
      var s = this, q = function (sel, fn) { [].forEach.call(s.shadowRoot.querySelectorAll(sel), function (el) { el.addEventListener("click", function () { fn(el); }); }); };
      q("[data-lock]", function () { s.ws("pin_lock").then(function () { s.gate = "unlock"; s.data = null; s.pinMsg = null; s.render(); }); });
      [].forEach.call(s.shadowRoot.querySelectorAll("a[href='#']"), function (el) { el.addEventListener("click", function (ev) { ev.preventDefault(); }); });
      q("[data-tab]", function (el) { s.tab = el.getAttribute("data-tab"); s.msg = null; s.render(); });
      q("[data-kid]", function (el) { s.barn = el.getAttribute("data-kid"); s.msg = null; s.edit = null; s.confirmDel = null; s.confirmReset = false; s.load(); });
      q("[data-run]", function (el) { s.run(el.getAttribute("data-run"), JSON.parse(el.getAttribute("data-p") || "{}"), el.getAttribute("data-ok")); });
      q("[data-alle]", function () {  // en bok som er meldt før, må en voksen se på selv
        var d = s.data, v = function (x) { return x.status === "venter"; }, n = 0, l = d.submissions.filter(v).map(function (x) { return ["approve", { sid: x.sid }]; })
          .concat(d.carries.filter(v).map(function (x) { return ["carry_decide", { rid: x.rid, approve: true }]; }), d.books.filter(function (x) { return v(x) && !x.duplicate; }).map(function (x) { return ["book_decide", { bid: x.bid, approve: true, override: false }]; }));
        s.msg = null;
        (function neste() {
          var x = l.shift();
          if (!x) { s.msg = { c: "good", t: n + " godkjent." }; s.load(); return; }
          s.ws(x[0], x[1]).then(function () { n += 1; neste(); }, function (e) { s.msg = { c: "bad", t: (n ? n + " godkjent, men resten stoppet: " : "") + ((e && e.message) || "Det gikk ikke.") }; s.load(); });
        })();
      });
      q("[data-new]", function () { s.edit = { id: "", name: "", description: "", category: "", minutes: 10, kr: window.FOSprak ? window.FOSprak.belop() : 5, max_per_day: 1, weekdays_only: false, active: true }; s.render(); });
      q("[data-edit]", function (el) { var t = s.data.all_tasks.filter(function (x) { return x.id === el.getAttribute("data-edit"); })[0]; s.edit = Object.assign({}, t); s.confirmDel = null; s.render(); var f = s.pen() && s.shadowRoot.getElementById("f_name"); if (f) { f.closest(".card").scrollIntoView({ block: "center" }); } });
      q("[data-cancel]", function () { s.edit = null; s.render(); });
      q("[data-bonus]", function () {
        var valg = s.shadowRoot.getElementById("bonusmin"), m = valg ? Number(valg.value) : s.bonusMin; s.why = "";
        var r = s.shadowRoot.getElementById("bonusreason").value;
        s.run("bonus", { minutes: m, reason: r }, "Ga " + m + " min bonustid.");
      });
      q("[data-min]", function (el) { s.bonusMin = Number(el.getAttribute("data-min")); s.why = s.shadowRoot.getElementById("bonusreason").value; s.render(); });
      q("[data-look]", function (el) { s.run("look", { look: el.getAttribute("data-look") }, "Utseendet er lagret."); });
      q("[data-meny]", function () { s.dispatchEvent(new CustomEvent("hass-toggle-menu", { bubbles: true, composed: true })); });
      q("[data-reset]", function () { if (s.confirmReset) { s.confirmReset = false; s.run("reset", {}, "Alt er nullstilt."); } else { s.confirmReset = true; s.render(); } });
      q("[data-del]", function (el) { var id = el.getAttribute("data-del"); if (s.confirmDel === id) { s.confirmDel = null; s.run("task_delete", { id_oppdrag: id }, "Oppdraget er slettet."); } else { s.confirmDel = id; s.render(); } });
      q("[data-save]", function () {
        var g = function (id) { return s.shadowRoot.getElementById(id); };
        var t = { name: g("f_name").value, description: g("f_desc").value, category: g("f_cat").value, minutes: parseInt(g("f_min").value || "0", 10), kr: parseInt(g("f_kr").value || "0", 10), max_per_day: parseInt(g("f_max").value || "1", 10), weekdays_only: g("f_wd").checked, active: g("f_act").checked, photo: g("f_foto").checked };
        if (s.edit.id) { t.id = s.edit.id; }
        s.run("task_save", { task: t }, "Lagret.").then(function () { s.edit = null; s.render(); });
      });
    }
  }
  if (!customElements.get("familie-oppdrag-panel")) { customElements.define("familie-oppdrag-panel", Panel); }
})();
