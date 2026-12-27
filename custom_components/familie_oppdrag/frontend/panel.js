/* Familie-oppdrag: foreldreside i Home Assistant. Ingen eksterne bibliotek. Alt går via innlogget HA-bruker. */
(function () {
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
  function oversett(rot) { if (window.FOSprak) { window.FOSprak.tre(rot); } }

  class Panel extends HTMLElement {
    constructor() { super(); this.attachShadow({ mode: "open" }); this.tab = "godkjenn"; this.data = null; this.msg = null; this.edit = null; this.confirmDel = null; this.confirmReset = false; this.gate = null; this.pinMsg = null; this.pinBuf = ""; this.pinFirst = null; this.pinBusy = false; this.pinShake = false; this.barn = null; }
    set hass(h) { this._hass = h; if (!this._started) { this._started = true; this.start(); this._t = setInterval(this.load.bind(this, true), 15000); } }
    set narrow(v) {} set panel(v) {} set route(v) {}
    disconnectedCallback() { clearInterval(this._t); this._started = false; if (this._kd) { window.removeEventListener("keydown", this._kd); this._kd = null; } }
    ws(type, extra) { return this._hass.callWS(Object.assign({ type: "familie_oppdrag/" + type }, this.barn && type.indexOf("pin_") ? { barn: this.barn } : {}, extra || {})).then(sprak); }
    start() { var s = this; return this.ws("pin_status").then(function (g) { s.gate = g.has_pin ? (g.unlocked ? "open" : "unlock") : "setup"; if (s.gate === "open") { return s.load(); } s.render(); }, function (e) { s.msg = { c: "bad", t: (e && e.message) || "Får ikke kontakt med Home Assistant." }; s.render(); }); }
    vGate() {
      var setup = this.gate === "setup", again = setup && this.pinFirst, n = this.pinBuf.length, dots = "", k;
      for (k = 0; k < Math.max(4, n); k++) { dots += "<div class='dot" + (k < n ? " on" : "") + "'></div>"; }
      var title = setup ? (again ? "Skriv PIN igjen" : "Velg en PIN") : "Skriv PIN";
      var hint = setup ? (again ? "Bare for å være sikker på at den ble riktig." : "4 til 8 siffer. Brukes hver gang voksne åpner Foreldre.") : "Låser opp godkjenning og innstillinger.";
      var icon = "<svg viewBox='0 0 24 24' fill='none' stroke='currentColor' stroke-width='2' stroke-linecap='round' stroke-linejoin='round'><rect x='4' y='11' width='16' height='10' rx='2'/><path d='M8 11V8a4 4 0 0 1 8 0v3'/></svg>";
      var keys = "";
      for (k = 1; k <= 9; k++) { keys += "<button class='key' data-k='" + k + "'>" + k + "</button>"; }
      keys += "<button class='key fn' data-k='back' aria-label='Slett'" + (n ? "" : " disabled") + ">⌫</button><button class='key' data-k='0'>0</button><button class='key ok' data-k='ok' aria-label='OK'" + (n >= 4 ? "" : " disabled") + ">✓</button>";
      return "<style>" + CSS + "</style><div class='gate'><div class='pad'><div class='lock'>" + icon + "</div><h2>" + title + "</h2><div class='hint'>" + hint + "</div>" +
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
    load(poll) { var s = this; if (s.gate !== "open") { return Promise.resolve(); } var forBarn = s.barn; return this.ws("state").then(function (d) { if (forBarn !== s.barn) { return; } s.data = d; if (poll && (s.edit || (s.shadowRoot.activeElement && ["INPUT", "SELECT"].indexOf(s.shadowRoot.activeElement.tagName) >= 0))) { return; } s.render(); }, function (e) { if (e && e.code === "pin_kreves") { s.gate = "unlock"; s.data = null; s.pinMsg = "Låst etter en stund uten bruk. Skriv PIN igjen."; s.render(); return; } s.msg = { c: "bad", t: (e && e.message) || "Får ikke kontakt med Home Assistant." }; s.render(); }); }
    run(type, extra, okText) {
      var s = this; s.msg = null;
      return this.ws(type, extra).then(function (r) { if (okText) { s.msg = { c: "good", t: okText }; } return s.load().then(function () { return r; }); },
        function (e) { if (e && e.code === "pin_kreves") { s.gate = "unlock"; s.data = null; s.pinMsg = "Låst etter en stund uten bruk. Skriv PIN igjen."; s.render(); return; } s.msg = { c: "bad", t: (e && e.message) || "Det gikk ikke." }; s.render(); });
    }
    render() {
      var d = this.data, sr = this.shadowRoot, scroll = this.scrollTop;
      if (this.gate === "setup" || this.gate === "unlock") { sr.innerHTML = this.vGate(); oversett(sr); this.bindGate(); return; }
      if (!d) { sr.innerHTML = "<style>" + CSS + "</style><div class='wrap'>" + (this.msg ? "<div class='msg bad'>" + esc(this.msg.t) + "</div>" : "Laster …") + "</div>"; oversett(sr); return; }
      var sm = d.summary, pending = d.submissions.filter(function (x) { return x.status === "venter"; }),
        carries = d.carries.filter(function (x) { return x.status === "venter"; }), books = d.books.filter(function (x) { return x.status === "venter"; }),
        n = pending.length + carries.length + books.length;
      var h = "<style>" + CSS + "</style><div class='wrap'><h1>Foreldre – " + esc(d.child) + "</h1><div class='sub'>Godkjenn, rediger oppdrag og se uka. <a href='#' data-lock='1' style='color:var(--primary-color)'>Lås</a></div>";
      h += "<div class='chips'>" + (this.tid() ? "<div class='chip'><b>" + sm.remaining_minutes + " min</b><span>skjermtid igjen i dag</span></div>" : "") + "<div class='chip'><b>" + sm.kr_today + " / " + sm.money_day_cap + " kr</b><span>i dag</span></div><div class='chip'><b>" + sm.kr_week_total + " kr</b><span>denne uka</span></div></div>";
      if (d.children && d.children.length > 1) { h = h.replace("<h1>", "<div class='kids'>" + d.children.map(function (c) { var w = d.waiting[c.id]; return "<button class='kid" + (c.id === d.child_id ? " on" : "") + "' data-kid='" + esc(c.id) + "'>" + esc(c.name) + (w ? "<span class='badge'>" + w + "</span>" : "") + "</button>"; }).join("") + "</div><h1>"); }
      if (sm.active_session) { h += "<div class='msg warn'>Økt i gang: " + esc((d.device_info[sm.active_session.device] || {}).name || sm.active_session.device) + ", " + sm.active_session.minutes + " min.</div>"; }
      if (this.msg) { h += "<div class='msg " + this.msg.c + "'>" + esc(this.msg.t) + "</div>"; }
      var tabs = [["godkjenn", "Godkjenn" + (n ? "<span class='badge'>" + n + "</span>" : "")], ["oppdrag", "Oppdrag"], ["uke", "Uke"], ["enheter", "Skjermer"]].filter(function (t) { return t[0] !== "enheter" || this.tid(); }, this);
      if (this.tab === "enheter" && !this.tid()) { this.tab = "godkjenn"; }
      h += "<div class='tabs'>" + tabs.map(function (t) { return "<div class='tab" + (this.tab === t[0] ? " on" : "") + "' data-tab='" + t[0] + "'>" + t[1] + "</div>"; }, this).join("") + "</div>";
      h += this.tab === "godkjenn" ? this.vApprove(pending, carries, books) : this.tab === "oppdrag" ? this.vTasks() : this.tab === "uke" ? this.vWeek() : this.vDevices();
      sr.innerHTML = h + "</div>"; oversett(sr); this.bind(); this.scrollTop = scroll;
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
      p.forEach(function (x) { h += "<div class='card'><div class='name'>" + esc(x.task_name) + "</div><div class='meta'>Meldt " + this.when(x.ts) + " · " + this.belonning(x.minutes, x.kr) + (x.message ? "<br>" + esc(this.data.child) + " skriver: «" + esc(x.message) + "»" : "") + "</div><div class='row'><button class='btn' data-run='approve' data-p='" + esc(JSON.stringify({ sid: x.sid })) + "' data-ok='Godkjent.'>Godkjenn</button><button class='btn red' data-run='reject' data-p='" + esc(JSON.stringify({ sid: x.sid, reason: "Ikke ferdig" })) + "' data-ok='Sendt tilbake.'>Ikke ferdig</button></div></div>"; }, this);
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
        "<label><input type='checkbox' id='f_act'" + (t.active ? " checked" : "") + "> Aktiv</label>" +
        "<div class='row'><button class='btn' data-save='1'>Lagre</button><button class='btn alt' data-cancel='1'>Avbryt</button></div></div>";
    }
    vWeek() {
      var d = this.data, sm = d.summary, owed = sm.kr_week_total - sm.kr_paid_out_week, h = "";
      h += "<div class='card'><div class='name'>Uke fra " + esc(sm.week_start) + "</div><div class='meta'>Oppdrag: " + sm.kr_week_tasks + " kr (maks " + sm.money_week_cap + ") · Bøker: " + sm.kr_week_books + " kr · Utbetalt: " + sm.kr_paid_out_week + " kr</div><div class='name'>Å betale ut: " + owed + " kr</div>" +
        (owed > 0 ? "<div class='row'><button class='btn' data-run='payout' data-p='{}' data-ok='Markert som utbetalt.'>Marker " + owed + " kr som utbetalt</button></div>" : "") +
        "<div class='meta'>Dette bare markerer utbetalingen. Du gir pengene selv.</div></div>";
      h += "<div class='card'><div class='name'>Nullstill " + esc(d.child) + "</div><div class='meta'>Setter alt regnskap og alt som venter til null. En økt som pågår avsluttes. Historikken beholdes, men dette kan ikke angres.</div><div class='row'><button class='btn red' data-reset='1'>" + (this.confirmReset ? "Trykk igjen for å nullstille" : "Nullstill alt") + "</button></div></div>";
      var names = {}; d.submissions.forEach(function (s) { names[s.sid] = s.task_name; });
      h += "<div class='name' style='margin-top:14px'>Siste hendelser</div>";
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
      q("[data-edit]", function (el) { var t = s.data.all_tasks.filter(function (x) { return x.id === el.getAttribute("data-edit"); })[0]; s.edit = Object.assign({}, t); s.render(); });
      q("[data-cancel]", function () { s.edit = null; s.render(); });
      q("[data-bonus]", function () {
        var m = Number(s.shadowRoot.getElementById("bonusmin").value), r = s.shadowRoot.getElementById("bonusreason").value;
        s.run("bonus", { minutes: m, reason: r }, "Ga " + m + " min bonustid.");
      });
      q("[data-reset]", function () { if (s.confirmReset) { s.confirmReset = false; s.run("reset", {}, "Alt er nullstilt."); } else { s.confirmReset = true; s.render(); } });
      q("[data-del]", function (el) { var id = el.getAttribute("data-del"); if (s.confirmDel === id) { s.confirmDel = null; s.run("task_delete", { id_oppdrag: id }, "Oppdraget er slettet."); } else { s.confirmDel = id; s.render(); } });
      q("[data-save]", function () {
        var g = function (id) { return s.shadowRoot.getElementById(id); };
        var t = { name: g("f_name").value, description: g("f_desc").value, category: g("f_cat").value, minutes: parseInt(g("f_min").value || "0", 10), kr: parseInt(g("f_kr").value || "0", 10), max_per_day: parseInt(g("f_max").value || "1", 10), weekdays_only: g("f_wd").checked, active: g("f_act").checked };
        if (s.edit.id) { t.id = s.edit.id; }
        s.run("task_save", { task: t }, "Lagret.").then(function () { s.edit = null; s.render(); });
      });
    }
  }
  if (!customElements.get("familie-oppdrag-panel")) { customElements.define("familie-oppdrag-panel", Panel); }
})();
