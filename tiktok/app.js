/* Basan Co TikTok tool: sign-in (/tiktok/), post screen (/tiktok/post/) and My videos (/tiktok/videos/).
   The access token lives only in this browser tab (sessionStorage) and is never saved by Basan Co.
   Calls that need the client secret, or that TikTok does not allow from a browser, go through the
   Basan Co helper (Google Apps Script), which passes them straight to TikTok. */
(function () {
  "use strict";
  var CFG = window.BASANCO_TIKTOK || {};
  var SESSION_KEY = "basanco_tiktok_session";
  var STATE_KEY = "basanco_tiktok_state";
  var CHUNK = 10000000; // 10 MB parts (TikTok allows 5 MB to 64 MB per part)
  var PRIVACY_LABELS = {
    PUBLIC_TO_EVERYONE: "Everyone",
    MUTUAL_FOLLOW_FRIENDS: "Friends",
    FOLLOWER_OF_CREATOR: "Followers",
    SELF_ONLY: "Only me"
  };
  var MUSIC_URL = "https://www.tiktok.com/legal/page/global/music-usage-confirmation/en";
  var BC_URL = "https://www.tiktok.com/legal/page/global/bc-policy/en";
  var NEED_DISCLOSURE = "You need to indicate if your content promotes yourself, a third party, or both.";
  var BC_NOT_PRIVATE = "Branded content visibility cannot be set to private.";

  function $(id) { return document.getElementById(id); }
  function show(el, on) {
    if (!el) return;
    el.style.display = on ? "" : "none";
    // Some parts are hidden by the stylesheet until shown, so give them a visible display.
    if (on && window.getComputedStyle(el).display === "none") el.style.display = "block";
  }
  function msg(el, text, kind) { if (!el) return; el.textContent = text || ""; el.className = "tt-msg" + (kind ? " " + kind : ""); }

  function getSession() { try { return JSON.parse(sessionStorage.getItem(SESSION_KEY) || "null"); } catch (e) { return null; } }
  function isValid(s) { return !!(s && s.access_token && s.expires_at > Date.now() + 60000); }
  function hasScope(s, sc) { return String(s.scope || "").split(",").map(function (x) { return x.trim(); }).indexOf(sc) >= 0; }
  function configured() { return !!(CFG.clientKey && CFG.helperUrl); }

  function helper(action, payload, signal) {
    var body = JSON.stringify(Object.assign({ action: action }, payload || {}));
    // A plain-text POST keeps this a "simple" request, which Apps Script web apps accept from any site.
    return fetch(CFG.helperUrl, { method: "POST", body: body, signal: signal }).then(function (res) {
      if (!res.ok) throw new Error("The Basan Co helper did not answer (HTTP " + res.status + "). Please try again.");
      return res.json();
    }).then(function (out) {
      if (!out.ok) { var e = new Error(out.message || "Something went wrong."); e.code = out.code; throw e; }
      return out.data;
    });
  }

  function friendly(err) {
    var c = err && err.code;
    if (c === "access_token_invalid" || c === "no_token") return "Your TikTok sign-in has ended. Please sign in again.";
    if (c === "scope_not_authorized") return "TikTok didn't give Basan Co permission for this. Sign out, sign in again and allow everything Basan Co asks for.";
    if (c === "rate_limit_exceeded") return "TikTok asked us to slow down. Please wait a minute and try again.";
    if (c === "spam_risk_too_many_posts") return "TikTok says this account has posted too many times today. Please try again tomorrow.";
    if (c === "spam_risk_too_many_pending_share") return "TikTok allows 5 drafts waiting in your inbox at a time. Finish or delete one in the TikTok app, then try again.";
    if (c === "spam_risk_user_banned_from_posting") return "TikTok isn't letting this account post right now.";
    if (c === "reached_active_user_cap") return "Basan Co has reached TikTok's daily limit of creators. Please try again tomorrow.";
    if (c === "unaudited_client_can_only_post_to_private_accounts") return "Until TikTok approves Basan Co, it can only post to accounts set to private. Set your account to private in the TikTok app, or use Send to TikTok drafts below.";
    if (c === "privacy_level_option_mismatch") return "That audience isn't available for this account. Please choose another.";
    return (err && err.message) || "Something went wrong. Please try again.";
  }

  /* ---------- Sign-in page (/tiktok/) ---------- */
  function initSignIn() {
    var btn = $("tt-login"), out = $("tt-msg");
    var params = new URLSearchParams(location.search);
    if (params.has("code") || params.has("error")) { handleCallback(params, out, btn); return; }
    if (isValid(getSession())) { location.replace("/tiktok/post/"); return; }
    if (!configured()) { btn.disabled = true; msg(out, "TikTok sign-in isn't switched on yet. Please check back soon."); return; }
    btn.addEventListener("click", function () {
      var a = new Uint8Array(16); crypto.getRandomValues(a);
      var state = Array.prototype.map.call(a, function (b) { return ("0" + b.toString(16)).slice(-2); }).join("");
      sessionStorage.setItem(STATE_KEY, state);
      var q = new URLSearchParams({ client_key: CFG.clientKey, response_type: "code", scope: CFG.scopes,
        redirect_uri: CFG.redirectUri, state: state });
      location.href = "https://www.tiktok.com/v2/auth/authorize/?" + q.toString();
    });
  }

  function handleCallback(params, out, btn) {
    history.replaceState(null, "", location.pathname); // take the one-time code out of the address bar
    var expected = sessionStorage.getItem(STATE_KEY);
    sessionStorage.removeItem(STATE_KEY);
    btn.disabled = true;
    function again() { btn.disabled = !configured(); btn.addEventListener("click", function () { location.reload(); }, { once: true }); }
    if (params.get("error")) { msg(out, "TikTok sign-in didn't finish: " + (params.get("error_description") || params.get("error")) + ". You can try again.", "err"); again(); return; }
    if (!expected || params.get("state") !== expected) { msg(out, "We couldn't confirm this sign-in came from this page, so we stopped. Please try again.", "err"); again(); return; }
    msg(out, "Connecting your TikTok account...");
    helper("exchange", { code: params.get("code") }).then(function (t) {
      sessionStorage.setItem(SESSION_KEY, JSON.stringify({ access_token: t.access_token, open_id: t.open_id,
        scope: t.scope || "", expires_at: Date.now() + Number(t.expires_in || 0) * 1000 }));
      location.replace("/tiktok/post/");
    }).catch(function (e) { msg(out, friendly(e), "err"); again(); });
  }

  /* ---------- Post screen (/tiktok/post/) ---------- */
  function initPost() {
    var s = getSession();
    if (!isValid(s) || !configured()) { sessionStorage.removeItem(SESSION_KEY); location.replace("/tiktok/"); return; }
    var token = s.access_token;
    var canDirect = hasScope(s, "video.publish"), canInbox = hasScope(s, "video.upload");
    var creator = null, busy = false, durationOk = true, sizeOk = true;

    var el = {
      avatar: $("tt-avatar"), name: $("tt-name"), handle: $("tt-handle"), logout: $("tt-logout"), top: $("tt-top-msg"),
      form: $("tt-form"), file: $("tt-file"), preview: $("tt-preview"), fileMsg: $("tt-file-msg"),
      caption: $("tt-caption"), count: $("tt-count"), privacy: $("tt-privacy"),
      comment: $("tt-comment"), duet: $("tt-duet"), stitch: $("tt-stitch"),
      disclose: $("tt-disclose"), discloseBox: $("tt-disclose-box"), yourBrand: $("tt-your-brand"), branded: $("tt-branded"),
      label: $("tt-label"), bcNote: $("tt-bc-note"), declare: $("tt-declare"), post: $("tt-post"), postWrap: $("tt-post-wrap"),
      direct: $("tt-direct"), inbox: $("tt-inbox"), inboxBtn: $("tt-inbox-btn"), progress: $("tt-progress"), bar: $("tt-bar"), status: $("tt-status"),
      cancel: $("tt-cancel"), stop: $("tt-stop")
    };
    var stopUpload = null; // set while a video is uploading
    var creepTimer = null;
    // Progress bar: moves in steps as parts finish, and creeps forward while a part is on its way,
    // so a one-part upload still shows movement.
    function setBar(p) { el.bar.style.width = Math.min(100, p) + "%"; }
    function creepTo(target) {
      clearInterval(creepTimer);
      creepTimer = setInterval(function () {
        var cur = parseFloat(el.bar.style.width) || 0;
        if (cur < target - 0.3) setBar(cur + (target - cur) * 0.06);
      }, 400);
    }
    function showBar(on) {
      if (!on) clearInterval(creepTimer);
      el.progress.style.display = on ? "block" : "none"; // the stylesheet hides it by default
    }

    el.logout.addEventListener("click", function () {
      el.logout.disabled = true;
      helper("revoke", { token: token }).catch(function () {}).then(function () {
        sessionStorage.removeItem(SESSION_KEY); location.replace("/tiktok/");
      });
    });

    show(el.direct, canDirect);
    show(el.inbox, canInbox);
    // Cancel sits beside the main button: Post, or Send to TikTok drafts when posting isn't allowed.
    if (!canDirect && canInbox) el.inboxBtn.parentNode.insertBefore(el.cancel, el.inboxBtn.nextSibling);
    show(el.stop, false);
    if (!canDirect && !canInbox) msg(el.top, "TikTok didn't give Basan Co permission to upload. Sign out, sign in again and allow uploads.", "err");

    // Always read the creator's latest info when the screen opens.
    var load = canDirect ? helper("creator_info", { token: token }).then(function (d) {
      creator = d;
      setWho(d.creator_avatar_url, d.creator_nickname, d.creator_username);
      fillPrivacy(d.privacy_level_options || []);
      setToggle(el.comment, d.comment_disabled, "Comments are turned off in your TikTok settings.");
      setToggle(el.duet, d.duet_disabled, "Duet is turned off for this account in TikTok.");
      setToggle(el.stitch, d.stitch_disabled, "Stitch is turned off for this account in TikTok.");
    }) : helper("user_info", { token: token }).then(function (d) {
      var u = (d && d.user) || {};
      setWho(u.avatar_url, u.display_name, u.username);
    });
    load.catch(function (e) {
      if (e.code === "access_token_invalid") { sessionStorage.removeItem(SESSION_KEY); location.replace("/tiktok/"); return; }
      msg(el.top, friendly(e) + (canDirect ? " Posting is paused until this is fixed." : ""), "err");
      if (canDirect) { creator = null; el.post.dataset.blocked = "1"; }
    }).then(update);

    function setWho(avatar, name, handle) {
      if (avatar) el.avatar.src = avatar;
      el.name.textContent = name || "Your TikTok account";
      el.handle.textContent = handle ? "@" + handle : "";
    }
    function fillPrivacy(opts) {
      opts.forEach(function (o) {
        var op = document.createElement("option");
        op.value = o; op.textContent = PRIVACY_LABELS[o] || o;
        el.privacy.appendChild(op);
      });
    }
    function setToggle(box, disabled, why) {
      box.checked = false;
      box.disabled = !!disabled;
      box.parentNode.classList.toggle("off", !!disabled);
      if (disabled) box.parentNode.title = why;
    }

    el.file.addEventListener("change", function () {
      var f = el.file.files[0];
      durationOk = true; sizeOk = true; msg(el.fileMsg, "");
      if (!f) { show(el.preview, false); update(); return; }
      if (["video/mp4", "video/quicktime", "video/webm"].indexOf(f.type) < 0) {
        msg(el.fileMsg, "Please choose an MP4, MOV or WebM video.", "err"); el.file.value = ""; show(el.preview, false); update(); return;
      }
      el.preview.src = URL.createObjectURL(f) + "#t=0.1"; // #t shows the first frame on iPhone
      show(el.preview, true);
      el.preview.onloadedmetadata = function () {
        // TikTok refuses videos whose width or height is outside 360 to 4096 pixels (picture_size_check_failed),
        // so stop them here before they use up one of the day's posts. 0 means the browser couldn't tell.
        var w = el.preview.videoWidth, h = el.preview.videoHeight;
        if (w && h && (Math.min(w, h) < 360 || Math.max(w, h) > 4096)) {
          sizeOk = false;
          msg(el.fileMsg, "This video is " + w + " x " + h + " pixels. TikTok only takes videos between 360 and 4096 pixels on each side, so please export it at 1080p and choose it again.", "err");
          update();
          return;
        }
        var max = creator && creator.max_video_post_duration_sec;
        if (max && el.preview.duration > max) {
          durationOk = false;
          msg(el.fileMsg, "This video is " + Math.round(el.preview.duration) + " seconds long. TikTok lets this account post up to " + max + " seconds.", "err");
        }
        update();
      };
      update();
    });
    el.caption.addEventListener("input", function () { el.count.textContent = el.caption.value.length + " / 2200"; });
    [el.privacy, el.comment, el.duet, el.stitch, el.yourBrand, el.branded].forEach(function (x) { x.addEventListener("change", update); });
    el.disclose.addEventListener("change", function () {
      if (!el.disclose.checked) { el.yourBrand.checked = false; el.branded.checked = false; }
      update();
    });

    function update() {
      var on = el.disclose.checked, yb = el.yourBrand.checked, bc = el.branded.checked;
      var priv = el.privacy.value;
      show(el.discloseBox, on);

      // Branded content can't be private ("Only me").
      var selfOpt = el.privacy.querySelector('option[value="SELF_ONLY"]');
      if (selfOpt) { selfOpt.disabled = on && bc; selfOpt.title = on && bc ? BC_NOT_PRIVATE : ""; }
      el.branded.disabled = priv === "SELF_ONLY";
      el.branded.parentNode.classList.toggle("off", priv === "SELF_ONLY");
      el.branded.parentNode.title = priv === "SELF_ONLY" ? BC_NOT_PRIVATE : "";
      el.bcNote.textContent = priv === "SELF_ONLY" ? "Branded content can't be private. Choose another audience to mark a paid partnership." : "";

      // What TikTok will label the post.
      var label = "";
      if (on && bc) label = "Your video will be labeled as 'Paid partnership'";
      else if (on && yb) label = "Your video will be labeled as 'Promotional content'";
      el.label.textContent = label;

      // Consent line shown right above the button.
      el.declare.innerHTML = "";
      el.declare.appendChild(document.createTextNode("By posting, you agree to TikTok's "));
      if (on && bc) {
        el.declare.appendChild(link(BC_URL, "Branded Content Policy"));
        el.declare.appendChild(document.createTextNode(" and "));
      }
      el.declare.appendChild(link(MUSIC_URL, "Music Usage Confirmation"));
      el.declare.appendChild(document.createTextNode("."));

      var file = el.file.files[0];
      var needDisclosure = on && !yb && !bc;
      var ready = !busy && canDirect && creator && !el.post.dataset.blocked && file && durationOk && sizeOk && priv &&
        !needDisclosure && !(on && bc && priv === "SELF_ONLY");
      el.post.disabled = !ready;
      el.postWrap.title = needDisclosure ? NEED_DISCLOSURE : "";
      el.inboxBtn.disabled = busy || !canInbox || !file || !sizeOk;
    }
    function link(href, text) { var a = document.createElement("a"); a.href = href; a.target = "_blank"; a.rel = "noopener"; a.textContent = text; return a; }

    el.form.addEventListener("submit", function (e) { e.preventDefault(); });
    el.post.addEventListener("click", function () {
      var on = el.disclose.checked;
      send("direct", {
        title: el.caption.value,
        privacy_level: el.privacy.value,
        disable_comment: !el.comment.checked,
        disable_duet: !el.duet.checked,
        disable_stitch: !el.stitch.checked,
        brand_organic_toggle: on && el.yourBrand.checked,
        brand_content_toggle: on && el.branded.checked
      });
    });
    el.inboxBtn.addEventListener("click", function () { send("inbox", null); });

    // Cancel: clear the screen before posting. Nothing has gone to TikTok yet, so nothing counts.
    el.cancel.addEventListener("click", function () {
      if (busy) return;
      durationOk = true; sizeOk = true;
      msg(el.fileMsg, ""); msg(el.status, ""); showBar(false);
      el.preview.removeAttribute("src");
      done(true);
      msg(el.status, "Cleared. Nothing was sent to TikTok.");
    });
    // Stop upload: stop sending the rest of the video. TikTok never posts an unfinished upload.
    el.stop.addEventListener("click", function () { if (stopUpload) stopUpload(); });

    function readPart(blob) {
      return new Promise(function (resolve, reject) {
        var r = new FileReader();
        r.onload = function () { resolve(String(r.result).split(",")[1] || ""); };
        r.onerror = function () { reject(new Error("We couldn't read the video file.")); };
        r.readAsDataURL(blob);
      });
    }

    function send(mode, postInfo) {
      var f = el.file.files[0];
      if (!f) return;
      busy = true; update();
      Array.prototype.forEach.call(el.form.elements, function (x) { x.disabled = true; });
      showBar(true); setBar(2); creepTo(10);
      var size = f.size, chunkSize = size <= CHUNK ? size : CHUNK, count = size <= CHUNK ? 1 : Math.floor(size / CHUNK);
      msg(el.status, "Starting the upload to TikTok...");
      var req = { token: token, mode: mode, video_size: size, chunk_size: chunkSize, total_chunk_count: count };
      if (postInfo) req.post_info = postInfo;
      var ctrl = window.AbortController ? new AbortController() : null, stopped = false;
      stopUpload = function () {
        stopped = true; el.stop.disabled = true;
        msg(el.status, "Stopping the upload...");
        if (ctrl) ctrl.abort();
      };
      el.stop.disabled = false; show(el.stop, true);
      var sig = ctrl ? ctrl.signal : undefined;
      helper("init", req, sig).then(function (init) {
        var i = 0;
        function next() {
          if (stopped) throw new Error("stopped");
          if (i >= count) return init;
          setBar(10 + 80 * i / count); creepTo(10 + 80 * (i + 1) / count - 1);
          if (i === 0) msg(el.status, "Uploading your video...");
          var start = i * chunkSize, end = (i === count - 1) ? size : start + chunkSize;
          return readPart(f.slice(start, end)).then(function (b64) {
            return helper("chunk", { upload_url: init.upload_url, start: start, end: end - 1, total: size, mime: f.type, data: b64 }, sig);
          }).then(function () {
            i++;
            if (i < count) msg(el.status, "Uploading your video... " + Math.round((i / count) * 100) + "%");
            return next();
          });
        }
        return next();
      }).then(function (init) {
        stopUpload = null; show(el.stop, false); // TikTok has the whole video now
        setBar(90); creepTo(99);
        msg(el.status, "Uploaded. TikTok is processing your video, which can take a few minutes. You can keep this page open to see when it's done.");
        poll(init.publish_id, 0);
      }).catch(function (e) {
        if (stopped) msg(el.status, "Upload stopped. Nothing was posted. A stopped upload may still count toward this account's 10 posts a day.");
        else msg(el.status, friendly(e), "err");
        done();
      });
    }

    function poll(id, n) {
      helper("status", { token: token, publish_id: id }).then(function (d) {
        var st = d && d.status;
        if (st === "PUBLISH_COMPLETE" || st === "SEND_TO_USER_INBOX") setBar(100);
        if (st === "PUBLISH_COMPLETE") { msg(el.status, "Posted to TikTok. It can take a few minutes to show on your profile.", "ok"); done(true); return; }
        if (st === "SEND_TO_USER_INBOX") { msg(el.status, "Sent to your TikTok inbox. Open the TikTok app and tap the notification to add your caption and post it.", "ok"); done(true); return; }
        if (st === "FAILED") { msg(el.status, "TikTok couldn't finish this post (" + (d.fail_reason || "no reason given") + ").", "err"); done(); return; }
        if (n >= 60) { msg(el.status, "TikTok is still processing your video. It will appear on your account when it's done."); done(true); return; }
        setTimeout(function () { poll(id, n + 1); }, 5000);
      }).catch(function (e) {
        if (n < 3) { setTimeout(function () { poll(id, n + 1); }, 5000); return; }
        msg(el.status, "Your video was sent. We couldn't check its progress (" + friendly(e) + "), so look for it in the TikTok app.");
        done(true);
      });
    }

    function done(finished) {
      busy = false;
      stopUpload = null; show(el.stop, false);
      if (finished) { clearInterval(creepTimer); setTimeout(function () { if (!busy) showBar(false); }, 1500); }
      else showBar(false);
      Array.prototype.forEach.call(el.form.elements, function (x) { x.disabled = false; });
      // put back the switches TikTok has turned off for this account
      if (creator) {
        setToggle(el.comment, creator.comment_disabled, el.comment.parentNode.title);
        setToggle(el.duet, creator.duet_disabled, el.duet.parentNode.title);
        setToggle(el.stitch, creator.stitch_disabled, el.stitch.parentNode.title);
      }
      if (finished) {
        el.form.reset(); show(el.preview, false); el.count.textContent = "0 / 2200";
        el.privacy.selectedIndex = 0;
      }
      update();
    }
  }

  /* ---------- My videos page (/tiktok/videos/) ---------- */
  function initVideos() {
    var s = getSession();
    if (!isValid(s) || !configured()) { sessionStorage.removeItem(SESSION_KEY); location.replace("/tiktok/"); return; }
    var token = s.access_token;
    var el = {
      avatar: $("tt-avatar"), name: $("tt-name"), handle: $("tt-handle"), logout: $("tt-logout"), top: $("tt-top-msg"),
      followers: $("tt-followers"), likes: $("tt-likes"), vcount: $("tt-vcount"),
      list: $("tt-vlist"), more: $("tt-more"), refresh: $("tt-refresh"), vmsg: $("tt-vmsg")
    };
    var cursor = null, loading = false;

    el.logout.addEventListener("click", function () {
      el.logout.disabled = true;
      helper("revoke", { token: token }).catch(function () {}).then(function () {
        sessionStorage.removeItem(SESSION_KEY); location.replace("/tiktok/");
      });
    });
    function num(n) { return typeof n === "number" ? n.toLocaleString() : "\u2013"; }
    function ended(e) {
      if (e && e.code === "access_token_invalid") { sessionStorage.removeItem(SESSION_KEY); location.replace("/tiktok/"); return true; }
      return false;
    }

    var canStats = hasScope(s, "user.info.stats"), canList = hasScope(s, "video.list");
    if (!canStats || !canList) {
      msg(el.top, "TikTok didn't give Basan Co permission to read your videos and counts. Sign out, sign in again and allow them.", "err");
    }

    function loadStats() {
      return helper(canStats ? "stats" : "user_info", { token: token }).then(function (d) {
        var u = (d && d.user) || {};
        if (u.avatar_url) el.avatar.src = u.avatar_url;
        el.name.textContent = u.display_name || "Your TikTok account";
        el.handle.textContent = u.username ? "@" + u.username : "";
        el.followers.textContent = num(u.follower_count);
        el.likes.textContent = num(u.likes_count);
        el.vcount.textContent = num(u.video_count);
      }).catch(function (e) { if (!ended(e)) msg(el.top, friendly(e), "err"); });
    }

    function row(v) {
      var a = document.createElement("a");
      a.className = "tt-video"; a.href = v.share_url || "#"; a.target = "_blank"; a.rel = "noopener";
      var img = document.createElement("img"); img.alt = ""; img.loading = "lazy";
      if (v.cover_image_url) img.src = v.cover_image_url;
      var body = document.createElement("div"); body.className = "tt-vbody";
      var t = document.createElement("div"); t.className = "tt-vtitle";
      t.textContent = v.title || v.video_description || "Untitled video";
      var d = document.createElement("div"); d.className = "tt-hint";
      d.textContent = v.create_time ? new Date(v.create_time * 1000).toLocaleDateString(undefined, { year: "numeric", month: "short", day: "numeric" }) : "";
      var c = document.createElement("div"); c.className = "tt-vcounts";
      [["Views", v.view_count], ["Likes", v.like_count], ["Comments", v.comment_count], ["Shares", v.share_count]].forEach(function (p) {
        var sp = document.createElement("span"); var b = document.createElement("strong");
        b.textContent = num(p[1]); sp.appendChild(b); sp.appendChild(document.createTextNode(" " + p[0])); c.appendChild(sp);
      });
      body.appendChild(t); body.appendChild(d); body.appendChild(c);
      a.appendChild(img); a.appendChild(body);
      return a;
    }

    function loadVideos(reset) {
      if (loading || !canList) return;
      loading = true; el.more.disabled = true; el.refresh.disabled = true;
      if (reset) { cursor = null; el.list.textContent = ""; }
      msg(el.vmsg, "Loading your videos...");
      var req = { token: token };
      if (cursor !== null) req.cursor = cursor;
      helper("videos", req).then(function (d) {
        var vids = (d && d.videos) || [];
        vids.forEach(function (v) { el.list.appendChild(row(v)); });
        cursor = d && d.cursor;
        show(el.more, !!(d && d.has_more));
        msg(el.vmsg, el.list.children.length ? "" : "No public videos yet.");
      }).catch(function (e) { if (!ended(e)) msg(el.vmsg, friendly(e), "err"); })
        .then(function () { loading = false; el.more.disabled = false; el.refresh.disabled = false; });
    }

    el.more.addEventListener("click", function () { loadVideos(false); });
    el.refresh.addEventListener("click", function () { loadStats(); loadVideos(true); });
    loadStats();
    loadVideos(true);
  }

  document.addEventListener("DOMContentLoaded", function () {
    var page = document.body.getAttribute("data-tt");
    if (page === "signin") initSignIn();
    if (page === "post") initPost();
    if (page === "videos") initVideos();
  });
})();
