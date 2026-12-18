/* Basan Co Pinterest tool: sign-in (/pinterest/), Pins and boards (/pinterest/post/), analytics (/pinterest/analytics/).
   Only Basan Co's own Pinterest accounts can connect (the helper checks the username).
   Two modes, each with its own sign-in token:
   - live: real Pinterest (api.pinterest.com). Reading and analytics work now; posting needs Standard access.
   - sandbox: Pinterest's test area (api-sandbox.pinterest.com). Pins and boards made here are visible only to you.
   Tokens live only in this browser tab (sessionStorage). Every Pinterest call goes through the Basan Co helper
   (Google Apps Script), which holds the app secret. */
(function () {
  "use strict";
  var CFG = window.BASANCO_PINTEREST || {};
  var SESSION_KEY = "basanco_pinterest_session";
  var STATE_KEY = "basanco_pinterest_state";
  var MODE_KEY = "basanco_pinterest_mode";
  var MAX_IMAGE = 10 * 1024 * 1024;

  function $(id) { return document.getElementById(id); }
  function show(el, on) {
    if (!el) return;
    el.style.display = on ? "" : "none";
    if (on && window.getComputedStyle(el).display === "none") el.style.display = "block";
  }
  function msg(el, text, kind) { if (!el) return; el.textContent = text || ""; el.className = "tt-msg" + (kind ? " " + kind : ""); }
  function configured() { return !!(CFG.appId && CFG.helperUrl); }

  function sessions() { try { return JSON.parse(sessionStorage.getItem(SESSION_KEY) || "{}") || {}; } catch (e) { return {}; } }
  function saveSessions(s) { sessionStorage.setItem(SESSION_KEY, JSON.stringify(s)); }
  function valid(s) { return !!(s && s.access_token && s.expires_at > Date.now() + 60000); }
  function session(env) { var s = sessions()[env]; return valid(s) ? s : null; }
  function dropSession(env) { var s = sessions(); delete s[env]; saveSessions(s); }
  function getMode() { var m = sessionStorage.getItem(MODE_KEY); return m === "live" ? "live" : (m === "sandbox" ? "sandbox" : null); }
  function setMode(m) { sessionStorage.setItem(MODE_KEY, m); }

  function helper(payload) {
    // A plain-text POST keeps this a "simple" request, which Apps Script web apps accept from any site.
    return fetch(CFG.helperUrl, { method: "POST", body: JSON.stringify(payload) }).then(function (res) {
      if (!res.ok) throw new Error("The Basan Co helper did not answer (HTTP " + res.status + "). Please try again.");
      return res.json();
    }).then(function (out) {
      if (!out.ok) { var e = new Error(out.message || "Something went wrong."); e.code = out.code; throw e; }
      return out.data;
    });
  }
  function api(env, op, params) {
    var s = session(env);
    if (!s) { var e = new Error("Please sign in again."); e.code = "no_token"; return Promise.reject(e); }
    return helper({ action: "api", env: env, token: s.access_token, op: op, params: params || {} });
  }

  function friendly(err, env) {
    var c = err && err.code;
    if (c === "token_invalid" || c === "no_token") return "Your Pinterest sign-in has ended. Please sign in again.";
    if (c === "rate_limit") return "Pinterest asked us to slow down. Please wait a minute and try again.";
    if (c === "forbidden" && env === "live") return "Pinterest refused this on the live site. Basan Co Pin Publisher has trial access, which can read and show analytics but can't post until Pinterest grants Standard access. Switch to Test mode to try posting. (Pinterest said: " + err.message + ")";
    if (c === "forbidden") return "Pinterest refused this: " + err.message;
    return (err && err.message) || "Something went wrong. Please try again.";
  }

  function startSignIn(env) {
    var a = new Uint8Array(16); crypto.getRandomValues(a);
    var state = Array.prototype.map.call(a, function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
    sessionStorage.setItem(STATE_KEY, JSON.stringify({ state: state, env: env }));
    var q = new URLSearchParams({ client_id: CFG.appId, redirect_uri: CFG.redirectUri, response_type: "code",
      scope: CFG.scopes, state: state });
    location.href = "https://www.pinterest.com/oauth/?" + q.toString();
  }

  function signOut(env) {
    // Pinterest has no sign-out call for this kind of token: removing it from this tab ends its use here.
    var s = sessions(); delete s[env]; saveSessions(s);
    if (!session("live") && !session("sandbox")) { sessionStorage.removeItem(MODE_KEY); location.replace("/pinterest/"); return; }
    location.reload();
  }

  function setWho(env) {
    var s = session(env) || session(env === "live" ? "sandbox" : "live");
    if (!s) return;
    if (s.profile_image) $("pn-avatar").src = s.profile_image;
    $("pn-name").textContent = s.business_name || s.username || "Your Pinterest account";
    $("pn-handle").textContent = s.username ? "@" + s.username : "";
  }

  /* ---------- Sign-in page (/pinterest/) ---------- */
  function initSignIn() {
    var btn = $("pn-login"), testBtn = $("pn-login-test"), out = $("pn-msg");
    var params = new URLSearchParams(location.search);
    if (params.has("code") || params.has("error")) { handleCallback(params, out, btn, testBtn); return; }
    if (session("live") || session("sandbox")) { location.replace("/pinterest/post/"); return; }
    if (!configured()) { btn.disabled = true; testBtn.disabled = true; msg(out, "Pinterest sign-in isn't switched on yet. Please check back soon."); return; }
    btn.addEventListener("click", function () { startSignIn("live"); });
    testBtn.addEventListener("click", function () { startSignIn("sandbox"); });
  }

  function handleCallback(params, out, btn, testBtn) {
    history.replaceState(null, "", location.pathname); // take the one-time code out of the address bar
    var saved = null;
    try { saved = JSON.parse(sessionStorage.getItem(STATE_KEY) || "null"); } catch (e) { saved = null; }
    sessionStorage.removeItem(STATE_KEY);
    btn.disabled = true; testBtn.disabled = true;
    function again() {
      btn.disabled = !configured(); testBtn.disabled = !configured();
      btn.addEventListener("click", function () { startSignIn("live"); });
      testBtn.addEventListener("click", function () { startSignIn("sandbox"); });
    }
    if (params.get("error")) { msg(out, "Pinterest sign-in didn't finish: " + (params.get("error_description") || params.get("error")) + ". You can try again.", "err"); again(); return; }
    if (!saved || params.get("state") !== saved.state) { msg(out, "We couldn't confirm this sign-in came from this page, so we stopped. Please try again.", "err"); again(); return; }
    var env = saved.env === "sandbox" ? "sandbox" : "live";
    msg(out, env === "sandbox" ? "Connecting your Pinterest account in Test mode..." : "Connecting your Pinterest account...");
    helper({ action: "exchange", env: env, code: params.get("code") }).then(function (t) {
      var s = sessions();
      s[env] = { access_token: t.access_token, scope: t.scope || "", username: t.username, business_name: t.business_name,
                 profile_image: t.profile_image, account_type: t.account_type,
                 expires_at: Date.now() + Number(t.expires_in || 0) * 1000 };
      saveSessions(s);
      setMode(env);
      location.replace("/pinterest/post/");
    }).catch(function (e) { msg(out, friendly(e, env), "err"); again(); });
  }

  /* ---------- Pins and boards (/pinterest/post/) ---------- */
  function initPost() {
    if (!configured() || (!session("live") && !session("sandbox"))) { location.replace("/pinterest/"); return; }
    var mode = getMode() || (session("sandbox") ? "sandbox" : "live");
    var el = {
      top: $("pn-top-msg"), modeLive: $("pn-mode-live"), modeTest: $("pn-mode-test"), modeNote: $("pn-mode-note"),
      connect: $("pn-connect"), connectBtn: $("pn-connect-btn"), work: $("pn-work"),
      board: $("pn-board"), boardMsg: $("pn-board-msg"), newName: $("pn-new-name"), newDesc: $("pn-new-desc"),
      newBtn: $("pn-new-btn"), file: $("pn-file"), url: $("pn-url"), preview: $("pn-preview"), fileMsg: $("pn-file-msg"),
      title: $("pn-title"), desc: $("pn-desc"), link: $("pn-link"), alt: $("pn-alt"), descCount: $("pn-desc-count"),
      post: $("pn-post"), cancel: $("pn-cancel"), status: $("pn-status"), pins: $("pn-pins"), morePins: $("pn-more-pins"),
      pinsMsg: $("pn-pins-msg"), logout: $("pn-logout")
    };
    var busy = false, imageData = null, imageType = "", pinsBookmark = null;

    el.logout.addEventListener("click", function () { signOut(mode); });
    el.modeLive.addEventListener("change", function () { if (el.modeLive.checked) switchMode("live"); });
    el.modeTest.addEventListener("change", function () { if (el.modeTest.checked) switchMode("sandbox"); });
    el.connectBtn.addEventListener("click", function () { startSignIn(mode); });

    function switchMode(m) {
      mode = m; setMode(m);
      el.modeLive.checked = m === "live"; el.modeTest.checked = m === "sandbox";
      el.modeNote.textContent = m === "live"
        ? "Live posts to your real Pinterest account. Until Pinterest grants Basan Co Pin Publisher Standard access, Pinterest refuses new Pins and boards here, so use Test mode to try posting."
        : "Test mode uses Pinterest's sandbox. Pins and boards made here are real Pins on your account but visible only to you, and they don't show analytics.";
      setWho(m);
      var has = !!session(m);
      show(el.connect, !has);
      show(el.work, has);
      el.connectBtn.textContent = m === "live" ? "Connect Pinterest" : "Connect Test mode";
      msg(el.top, ""); msg(el.status, "");
      if (has) { loadBoards(); loadPins(true); }
      update();
    }

    function loadBoards(selectId) {
      el.board.innerHTML = '<option value="" selected disabled>Loading your boards...</option>';
      if (!selectId) msg(el.boardMsg, "");
      var all = [];
      function page(bm) {
        return api(mode, "boards", { bookmark: bm || "" }).then(function (d) {
          all = all.concat(d.items || []);
          if (d.bookmark && all.length < 500) return page(d.bookmark);
        });
      }
      page("").then(function () {
        el.board.innerHTML = "";
        var first = document.createElement("option");
        first.value = ""; first.disabled = true; first.selected = !selectId;
        first.textContent = all.length ? "Choose a board" : "No boards yet. Create one below.";
        el.board.appendChild(first);
        all.forEach(function (b) {
          var o = document.createElement("option");
          o.value = b.id; o.textContent = b.name + (b.privacy && b.privacy !== "PUBLIC" ? " (" + b.privacy.toLowerCase() + ")" : "");
          if (selectId && b.id === selectId) o.selected = true;
          el.board.appendChild(o);
        });
        update();
      }).catch(function (e) { handleErr(e, el.boardMsg); });
    }

    el.newBtn.addEventListener("click", function () {
      var name = el.newName.value.trim();
      if (!name) { msg(el.boardMsg, "Please type a board name.", "err"); return; }
      el.newBtn.disabled = true; msg(el.boardMsg, "Creating the board...");
      api(mode, "board_create", { name: name, description: el.newDesc.value }).then(function (b) {
        el.newName.value = ""; el.newDesc.value = "";
        msg(el.boardMsg, "Board \u201c" + b.name + "\u201d created" + (mode === "sandbox" ? " in Test mode." : "."), "ok");
        loadBoards(b.id);
      }).catch(function (e) { handleErr(e, el.boardMsg); }).then(function () { el.newBtn.disabled = false; });
    });

    el.file.addEventListener("change", function () {
      var f = el.file.files[0];
      imageData = null; imageType = ""; msg(el.fileMsg, "");
      if (!f) { showPreview(""); update(); return; }
      if (["image/jpeg", "image/png"].indexOf(f.type) < 0) { msg(el.fileMsg, "Please choose a JPEG or PNG image.", "err"); el.file.value = ""; showPreview(""); update(); return; }
      if (f.size > MAX_IMAGE) { msg(el.fileMsg, "This image is " + (f.size / 1048576).toFixed(1) + " MB. Please use one under 10 MB.", "err"); el.file.value = ""; showPreview(""); update(); return; }
      el.url.value = "";
      var r = new FileReader();
      r.onload = function () {
        var s = String(r.result); imageData = s.slice(s.indexOf(",") + 1); imageType = f.type;
        showPreview(s); update();
      };
      r.readAsDataURL(f);
    });
    el.url.addEventListener("input", function () {
      if (el.url.value.trim()) { el.file.value = ""; imageData = null; imageType = ""; }
      var u = el.url.value.trim();
      showPreview(/^https:\/\//.test(u) ? u : "");
      msg(el.fileMsg, u && !/^https:\/\//.test(u) ? "The image address must start with https://" : "", u && !/^https:\/\//.test(u) ? "err" : "");
      update();
    });
    function showPreview(src) { if (src) el.preview.src = src; else el.preview.removeAttribute("src"); show(el.preview, !!src); }
    el.desc.addEventListener("input", function () { el.descCount.textContent = el.desc.value.length + " / 800"; });
    [el.board, el.title, el.link].forEach(function (x) { x.addEventListener("input", update); x.addEventListener("change", update); });

    function update() {
      var hasImage = !!imageData || /^https:\/\/\S+$/.test(el.url.value.trim());
      var linkOk = !el.link.value.trim() || /^https?:\/\/\S+$/.test(el.link.value.trim());
      el.post.disabled = busy || !session(mode) || !el.board.value || !hasImage || !linkOk;
      el.post.textContent = mode === "sandbox" ? "Post test Pin" : "Post Pin";
    }

    el.cancel.addEventListener("click", function () {
      el.file.value = ""; el.url.value = ""; imageData = null; imageType = ""; showPreview("");
      el.title.value = ""; el.desc.value = ""; el.link.value = ""; el.alt.value = ""; el.descCount.textContent = "0 / 800";
      msg(el.fileMsg, ""); msg(el.status, ""); update();
    });

    el.post.addEventListener("click", function () {
      busy = true; update(); msg(el.status, "Sending your Pin to Pinterest...");
      var p = { board_id: el.board.value, title: el.title.value, description: el.desc.value, link: el.link.value.trim(), alt_text: el.alt.value };
      if (imageData) { p.image_base64 = imageData; p.content_type = imageType; } else { p.image_url = el.url.value.trim(); }
      api(mode, "pin_create", p).then(function (pin) {
        el.status.className = "tt-msg ok";
        el.status.textContent = (mode === "sandbox" ? "Test Pin posted. Only you can see it. " : "Pin posted. ");
        if (pin && pin.id) {
          var a = document.createElement("a"); a.href = "https://www.pinterest.com/pin/" + pin.id + "/"; a.target = "_blank"; a.rel = "noopener";
          a.className = "u"; a.textContent = "Open it on Pinterest"; el.status.appendChild(a);
        }
        loadPins(true);
      }).catch(function (e) { handleErr(e, el.status); }).then(function () { busy = false; update(); });
    });

    var pinsGen = 0;
    function loadPins(reset) {
      if (reset) { pinsBookmark = null; el.pins.innerHTML = ""; pinsGen++; }
      var gen = pinsGen;
      msg(el.pinsMsg, "Loading your Pins...");
      api(mode, "pins", { bookmark: pinsBookmark || "" }).then(function (d) {
        if (gen !== pinsGen) return;
        var items = d.items || [];
        items.forEach(function (p) { el.pins.appendChild(pinRow(p)); });
        pinsBookmark = d.bookmark || null;
        show(el.morePins, !!pinsBookmark);
        msg(el.pinsMsg, !el.pins.children.length ? (mode === "sandbox" ? "No test Pins yet." : "No Pins yet.") : "");
      }).catch(function (e) { handleErr(e, el.pinsMsg); });
    }
    el.morePins.addEventListener("click", function () { loadPins(false); });

    function handleErr(e, where) {
      if (e.code === "token_invalid" || e.code === "no_token") { dropSession(mode); switchMode(mode); msg(el.top, friendly(e, mode), "err"); return; }
      msg(where, friendly(e, mode), "err");
    }

    switchMode(mode);
  }

  function pinRow(p) {
    var a = document.createElement("a");
    a.className = "tt-video"; a.href = "https://www.pinterest.com/pin/" + p.id + "/"; a.target = "_blank"; a.rel = "noopener";
    var img = document.createElement("img"); img.alt = ""; img.loading = "lazy";
    var imgs = (p.media && p.media.images) || {};
    var pick = imgs["150x150"] || imgs["400x300"] || imgs["600x"] || null;
    if (pick && pick.url) img.src = pick.url;
    var body = document.createElement("div"); body.className = "tt-vbody";
    var t = document.createElement("div"); t.className = "tt-vtitle"; t.textContent = p.title || p.description || "Untitled Pin";
    var c = document.createElement("div"); c.className = "tt-vcounts";
    var when = p.created_at ? new Date(p.created_at).toLocaleDateString() : "";
    c.textContent = when;
    body.appendChild(t); body.appendChild(c);
    a.appendChild(img); a.appendChild(body);
    return a;
  }

  /* ---------- Analytics (/pinterest/analytics/) ---------- */
  var METRICS = [["IMPRESSION", "Impressions"], ["SAVE", "Saves"], ["PIN_CLICK", "Pin clicks"], ["OUTBOUND_CLICK", "Link clicks"]];
  function ymd(d) { return d.getFullYear() + "-" + ("0" + (d.getMonth() + 1)).slice(-2) + "-" + ("0" + d.getDate()).slice(-2); }
  function fmt(n) { return n == null ? "\u2013" : Number(n).toLocaleString(); }

  function initAnalytics() {
    if (!configured() || (!session("live") && !session("sandbox"))) { location.replace("/pinterest/"); return; }
    var el = { top: $("pn-top-msg"), range: $("pn-range"), refresh: $("pn-refresh"), sum: $("pn-sum"), sumMsg: $("pn-sum-msg"),
      days: $("pn-days"), top10: $("pn-top"), topMsg: $("pn-top-msg2"), pins: $("pn-apins"), more: $("pn-amore"),
      pinsMsg: $("pn-apins-msg"), logout: $("pn-logout"), connect: $("pn-connect"), connectBtn: $("pn-connect-btn"), work: $("pn-work") };
    setWho("live");
    el.logout.addEventListener("click", function () { signOut("live"); });
    el.connectBtn.addEventListener("click", function () { startSignIn("live"); });
    var has = !!session("live");
    show(el.connect, !has); show(el.work, has);
    if (!has) return;
    var bookmark = null, gen = { sum: 0, top: 0, pins: 0 };

    function dates() {
      var days = Number(el.range.value) || 30, end = new Date(), start = new Date();
      start.setDate(end.getDate() - days + 1);
      return { start_date: ymd(start), end_date: ymd(end) };
    }
    function fail(e, where) {
      if (e.code === "token_invalid" || e.code === "no_token") { dropSession("live"); show(el.connect, true); show(el.work, false); msg(el.top, friendly(e, "live"), "err"); return; }
      msg(where, friendly(e, "live"), "err");
    }

    function loadSummary() {
      el.sum.innerHTML = ""; el.days.innerHTML = ""; msg(el.sumMsg, "Loading...");
      var g = ++gen.sum;
      api("live", "account_analytics", dates()).then(function (d) {
        if (g !== gen.sum) return;
        var all = d.all || d.ALL || {}, sm = all.summary_metrics || {};
        METRICS.concat([["ENGAGEMENT", "Engagements"]]).forEach(function (m) {
          var box = document.createElement("div");
          box.innerHTML = '<span class="num"></span><span class="lbl"></span>';
          box.firstChild.textContent = fmt(sm[m[0]]); box.lastChild.textContent = m[1];
          el.sum.appendChild(box);
        });
        var daily = (all.daily_metrics || []).filter(function (x) { return x.data_status === "READY"; });
        var max = 1; daily.forEach(function (x) { max = Math.max(max, Number((x.metrics || {}).IMPRESSION || 0)); });
        daily.forEach(function (x) {
          var row = document.createElement("div"); row.className = "pn-day";
          var v = Number((x.metrics || {}).IMPRESSION || 0);
          row.innerHTML = '<span class="d"></span><span class="bar"><i></i></span><span class="v"></span>';
          row.children[0].textContent = x.date; row.children[1].firstChild.style.width = (100 * v / max) + "%"; row.children[2].textContent = fmt(v);
          el.days.appendChild(row);
        });
        msg(el.sumMsg, daily.length ? "Impressions per day. Pinterest adds each day's numbers a day or two later." : "Pinterest has no daily numbers for this range yet.");
      }).catch(function (e) { fail(e, el.sumMsg); });
    }

    function loadTop() {
      el.top10.innerHTML = ""; msg(el.topMsg, "Loading...");
      var g = ++gen.top;
      api("live", "top_pins", Object.assign(dates(), { sort_by: "IMPRESSION" })).then(function (d) {
        if (g !== gen.top) return;
        var list = d.pins || [];
        list.forEach(function (x) {
          var row = document.createElement("a"); row.className = "pn-top"; row.target = "_blank"; row.rel = "noopener";
          row.href = "https://www.pinterest.com/pin/" + x.pin_id + "/";
          var m = x.metrics || {};
          row.textContent = "Pin " + x.pin_id + ": " + METRICS.map(function (k) { return fmt(m[k[0]]) + " " + k[1].toLowerCase(); }).join(", ");
          el.top10.appendChild(row);
        });
        msg(el.topMsg, list.length ? "" : "No top Pins for this range yet.");
      }).catch(function (e) { fail(e, el.topMsg); });
    }

    function loadPins(reset) {
      if (reset) { bookmark = null; el.pins.innerHTML = ""; gen.pins++; }
      var g = gen.pins;
      msg(el.pinsMsg, "Loading your Pins...");
      api("live", "pins", { bookmark: bookmark || "" }).then(function (d) {
        if (g !== gen.pins) return;
        (d.items || []).forEach(function (p) {
          var wrap = document.createElement("div"); wrap.className = "pn-apin";
          wrap.appendChild(pinRow(p));
          var btn = document.createElement("button"); btn.type = "button"; btn.className = "btn"; btn.textContent = "Show stats";
          var out = document.createElement("div"); out.className = "tt-vcounts";
          btn.addEventListener("click", function () {
            btn.disabled = true; out.textContent = "Loading...";
            api("live", "pin_analytics", Object.assign(dates(), { pin_id: p.id })).then(function (a) {
              var s = ((a.all || a.ALL || {}).summary_metrics) || {};
              out.textContent = METRICS.map(function (k) { return fmt(s[k[0]]) + " " + k[1].toLowerCase(); }).join(" \u00b7 ");
            }).catch(function (e) { out.textContent = friendly(e, "live"); }).then(function () { btn.disabled = false; });
          });
          wrap.appendChild(btn); wrap.appendChild(out);
          el.pins.appendChild(wrap);
        });
        bookmark = d.bookmark || null;
        show(el.more, !!bookmark);
        msg(el.pinsMsg, el.pins.children.length ? "" : "No Pins yet.");
      }).catch(function (e) { fail(e, el.pinsMsg); });
    }

    function all() { loadSummary(); loadTop(); loadPins(true); }
    el.range.addEventListener("change", all);
    el.refresh.addEventListener("click", all);
    el.more.addEventListener("click", function () { loadPins(false); });
    all();
  }

  document.addEventListener("DOMContentLoaded", function () {
    var page = document.body.getAttribute("data-pn");
    if (page === "signin") initSignIn();
    else if (page === "post") initPost();
    else if (page === "analytics") initAnalytics();
  });
})();
