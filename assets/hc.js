/* HANTANG 회원·찜·후기·게시판 — 모든 페이지에서 불러온다 (defer)
   문구와 경로는 페이지 안의 <script type="application/json" id="hcT"> 에서 읽는다.
   서버: /api/auth/*, /api/saved, /api/comments, /api/board, /api/config (Cloudflare Pages Functions + D1) */
(function () {
  'use strict';
  var tEl = document.getElementById('hcT');
  if (!tEl) return;
  var C = JSON.parse(tEl.textContent), S = {}, LANG = C.lang, ROOT = C.root, sP = null;
  // 화면 문구는 필요할 때 한 번만 받아 온다 (assets/hc.<언어>.json)
  function strings() {
    if (!sP) sP = fetch(ROOT + 'assets/hc.' + LANG + '.json?v=' + C.v).then(function (r) { return r.json(); }).then(function (j) { S = j; return S; }, function () { return S; });
    return sP;
  }
  var NICK_KEY = 'hantang.me', SAVED_KEY = 'hantang.saved.v1', SYNC_KEY = 'hantang.sync', LV_KEY = 'hantang.lv', CK_KEY = 'hantang.ck', GAIN_KEY = 'hantang.gain', MSG_KEY = 'hantang.msg';
  // 회원 등급 (서버 tools/fn/lib/community.js 의 LV_MIN·PT·BADGES 와 같아야 한다)
  var LV_E = ['🩴', '🧊', '🫧', '♨️', '🧖', '🔥', '🧽', '🥚', '🌋', '👑'];
  var LV_MIN = [0, 30, 100, 250, 500, 900, 1500, 2500, 4000, 6000];
  var BADGE_E = { welcome: '🎟️', founding: '🌱', first_post: '✍️', posts_10: '📜', first_comment: '💬', comments_50: '🗣️', first_review: '⭐', reviews_5: '🧾', reviews_20: '🏅', pioneer: '🚩',
    explorer_3: '🗺️', explorer_8: '🧭', saver_10: '💗', saver_50: '📚', liked_10: '❤️', liked_50: '🌟', helper_5: '🙋', streak_3: '📅', streak_7: '🔥', streak_30: '🏆', night_owl: '🦉', early_bird: '🌅', polyglot: '🌐' };
  var BADGES = Object.keys(BADGE_E);
  var HOW = [['join', 20, ''], ['daily', 2, 2], ['streak', '+10 / +30', ''], ['review', 15, 60], ['review_s', 8, 60], ['pioneer', 5, 60], ['post', 10, 40], ['post_s', 3, 40], ['comment', '2 / 1', 20], ['liked', 2, 30], ['replied', 1, 15], ['saved', 1, 10]];
  var REGION_RE = /\/baths\/(seoul|busan|incheon|daegu|daejeon|ulsan|sejong|gyeonggi|gangwon|chungbuk|chungnam|jeonbuk|jeonnam-gwangju|gyeongbuk|gyeongnam|jeju)\//;
  var GIS_LOC = { en: 'en', ja: 'ja', 'zh-Hant': 'zh-TW', 'zh-Hans': 'zh-CN', vi: 'vi', th: 'th', ru: 'ru', ko: 'ko' };
  var GTL = { en: 'en', ja: 'ja', 'zh-Hant': 'zh-TW', 'zh-Hans': 'zh-CN', vi: 'vi', th: 'th', ru: 'ru', ko: 'ko' };

  // ── 작은 도구 ──
  function $(sel, el) { return (el || document).querySelector(sel); }
  function h(tag, attrs, kids) {
    var e = document.createElement(tag);
    if (attrs) Object.keys(attrs).forEach(function (k) {
      var v = attrs[k];
      if (v == null || v === false) return;
      if (k === 'text') e.textContent = v; else if (k === 'html') e.innerHTML = v;
      else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), v); else e.setAttribute(k, v === true ? '' : v);
    });
    (kids || []).forEach(function (c) { if (c != null) e.appendChild(typeof c === 'string' ? document.createTextNode(c) : c); });
    return e;
  }
  function esc(s) { return String(s == null ? '' : s).replace(/[&<>"']/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]; }); }
  function fmt(s, o) { return String(s).replace(/\{(\w+)\}/g, function (m, k) { return o[k] != null ? o[k] : m; }); }
  function txt(k) { var d = document.createElement('textarea'); d.innerHTML = S[k] || k; return d.value; }
  function linkify(s) { return esc(s).replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" target="_blank" rel="nofollow ugc noopener">$1</a>'); }
  function store(k, v) { try { if (v == null) localStorage.removeItem(k); else localStorage.setItem(k, typeof v === 'string' ? v : JSON.stringify(v)); } catch (e) {} }
  function load(k, def) { try { var v = localStorage.getItem(k); return v == null ? def : (def && typeof def === 'object' ? JSON.parse(v) : v); } catch (e) { return def; } }
  function flag() { return /(?:^|;\s*)ht_in=1/.test(document.cookie); }
  function nick() { return flag() ? load(NICK_KEY, '') : ''; }
  var rtf = window.Intl && Intl.RelativeTimeFormat ? new Intl.RelativeTimeFormat(LANG, { numeric: 'auto' }) : null;
  function ago(sec) {
    var d = Date.now() / 1000 - sec;
    if (!rtf || d > 86400 * 30) return new Date(sec * 1000).toLocaleDateString(LANG);
    if (d < 60) return rtf.format(0, 'second');
    if (d < 3600) return rtf.format(-Math.floor(d / 60), 'minute');
    if (d < 86400) return rtf.format(-Math.floor(d / 3600), 'hour');
    return rtf.format(-Math.floor(d / 86400), 'day');
  }
  function translateUrl(s) { return 'https://translate.google.com/?sl=auto&tl=' + (GTL[LANG] || 'en') + '&op=translate&text=' + encodeURIComponent(String(s).slice(0, 1800)); }
  var cssDone = false;
  function css() { if (cssDone) return; cssDone = true; document.head.appendChild(h('link', { rel: 'stylesheet', href: ROOT + 'assets/hc.css?v=' + C.v })); }

  var ERR = { nick_taken: 'err_nick_taken', nick_bad: 'err_nick_bad', login: 'err_login', rate: 'err_rate', not_configured: 'err_off', code: 'err_code',
    short: 'err_short', links: 'err_links', banned: 'err_banned', rating: 'err_rating', agree: 'err_agree', captcha: 'err_rate', net: 'err_net',
    google: 'err_google', google_used: 'err_google_used', need_pw: 'err_need_pw', closed: 'err_closed',
    id_bad: 'err_id_bad', id_taken: 'err_id_taken', nick_wait: 'err_nick_wait' };
  function errText(code) { return txt(ERR[code] || 'err_net'); }

  function api(path, body, method) {
    var o = { method: method || (body ? 'POST' : 'GET'), credentials: 'same-origin', headers: {} };
    if (body) { o.headers['content-type'] = 'application/json'; o.body = JSON.stringify(body); }
    return fetch(ROOT + 'api/' + path, o).then(function (r) {
      return r.json().catch(function () { return { ok: false, error: 'net' }; }).then(function (j) {
        j._status = r.status;
        if (j.level && j.level.lv) store(LV_KEY, String(j.level.lv));
        if (j.gain) {
          if (j.gain.lv) store(LV_KEY, String(j.gain.lv));
          // 글을 올리고 바로 다른 페이지로 넘어가도 다음 페이지에서 알려 줄 수 있게 잠깐 맡겨 둔다
          try { sessionStorage.setItem(GAIN_KEY, JSON.stringify(j.gain)); } catch (e) {}
          strings().then(function () { setTimeout(function () { celebrate(j.gain); }, 250); });
        }
        return j;
      });
    }, function () { return { ok: false, error: 'net' }; });
  }

  // ── 비밀번호를 브라우저에서 늘린다 (서버에는 이 값만 간다) ──
  function deriveKey(n, pw) {
    var enc = new TextEncoder();
    return crypto.subtle.importKey('raw', enc.encode(pw), 'PBKDF2', false, ['deriveBits']).then(function (k) {
      return crypto.subtle.deriveBits({ name: 'PBKDF2', hash: 'SHA-256', salt: enc.encode('hantang|' + n.normalize('NFC').trim().toLowerCase()), iterations: 120000 }, k, 256);
    }).then(function (b) { return Array.prototype.map.call(new Uint8Array(b), function (x) { return ('0' + x.toString(16)).slice(-2); }).join(''); });
  }
  var NICK_RE = /^[\p{L}\p{M}\p{N}_.\-]{2,20}$/u, ID_RE = /^[a-z0-9][a-z0-9._-]{3,19}$/;

  // ── 상단 로그인 단추 ──
  function paintNav() {
    var n = nick(), lv = +load(LV_KEY, '0');
    document.querySelectorAll('[data-hc-me]').forEach(function (a) {
      if (!a.dataset.l) a.dataset.l = a.textContent;
      a.textContent = n ? (lv ? LV_E[lv - 1] + ' ' : '') + n : a.dataset.l;
      a.classList.toggle('in', !!n);
      a.href = C.me_url;
    });
  }

  // ── 대화상자 ──
  function dialog(title, wide) {
    css();
    var body = h('div', { class: 'hc' });
    var x = h('button', { type: 'button', class: 'hc-x', 'aria-label': 'close', text: '×' });
    var d = h('dialog', { class: 'hc-dlg' + (wide ? ' wide' : '') }, [h('div', { class: 'hc-in' }, [h('div', { class: 'hc-top' }, [h('h2', { text: title }), x]), body])]);
    document.body.appendChild(d);
    function close() { if (d.close) d.close(); d.remove(); }
    x.addEventListener('click', close);
    d.addEventListener('click', function (e) { if (e.target === d) close(); });
    d.addEventListener('cancel', function () { setTimeout(function () { d.remove(); }, 0); });
    if (d.showModal) d.showModal(); else d.setAttribute('open', '');
    return { el: body, close: close, dlg: d };
  }
  function busy(btn, on) { btn.disabled = on; if (on) { btn.dataset.t = btn.textContent; btn.textContent = txt('me_wait'); } else if (btn.dataset.t) btn.textContent = btn.dataset.t; }

  // ── 가입·로그인 ──
  var cfgP = null;
  function cfg() { if (!cfgP) cfgP = api('config').then(function (j) { return j && j.ok ? j : { ready: false }; }); return cfgP; }
  function loggedIn(n, quiet) {
    store(NICK_KEY, n); paintNav();
    syncSaved(true).then(function (added) { if (added && !quiet) toast(txt('me_sync')); });
    document.dispatchEvent(new CustomEvent('hc:login', { detail: { nick: n } }));
  }
  function toast(m) {
    css();
    var t = h('div', { class: 'hc', role: 'status', style: 'position:fixed;left:50%;bottom:90px;transform:translateX(-50%);background:#1B1A18;color:#fff;padding:12px 18px;border-radius:12px;z-index:9999;max-width:calc(100vw - 32px);font-size:14px', text: m });
    document.body.appendChild(t); setTimeout(function () { t.remove(); }, 3600);
  }
  function authForm(mode, done, host) {
    // host: 대화상자 안 또는 마이페이지 안. mode: login | signup | recover
    host.innerHTML = '';
    var inDlg = host.closest && host.closest('dialog'), dlgT = inDlg && inDlg.querySelector('.hc-top h2');
    if (dlgT) dlgT.textContent = txt(mode === 'signup' ? 'me_signup' : mode === 'recover' ? 'me_recover_h' : 'me_login');
    var tabs = h('div', { class: 'hc-tabs', role: 'tablist' });
    [['login', 'me_login'], ['signup', 'me_signup']].forEach(function (m) {
      tabs.appendChild(h('button', { type: 'button', class: mode === m[0] ? 'on' : '', text: txt(m[1]), onclick: function () { authForm(m[0], done, host); } }));
    });
    if (mode !== 'recover') host.appendChild(tabs); else if (!dlgT) host.appendChild(h('h3', { text: txt('me_recover_h'), style: 'font-size:17px;margin:6px 0 0' }));
    if (mode === 'signup') {
      var perks = h('p', { class: 'hc-perks', text: txt('me_perks') }); host.appendChild(perks);
      // 관리자가 새 가입을 잠시 멈춘 경우
      cfg().then(function (c) { if (c.signup === false) { perks.className = 'hc-perks off'; perks.textContent = txt('err_closed'); } });
    }
    // 구글로 계속하기 (GOOGLE_CLIENT_ID 가 있을 때만)
    var gbox = null;
    if (mode !== 'recover') {
      gbox = h('div', { class: 'hc-g', hidden: true }, [h('div', { class: 'hc-gbtn' }), h('div', { class: 'hc-or' }, [h('span', { text: txt('me_or') })])]);
      host.appendChild(gbox);
      cfg().then(function (c) {
        if (!c.google) return;
        gis(gbox.firstChild, c.google, mode === 'signup' ? 'signup_with' : 'continue_with', function (cred) { googleIn(cred, done, host); }, function () { gbox.hidden = false; });
      });
    }
    var f = h('form', { novalidate: true });
    var t0 = Date.now();
    // 로그인 아이디 (비밀번호와 함께 쓰고 다른 회원에게는 보이지 않음) + 닉네임 (글에 보이는 이름, 나중에 바꿀 수 있음)
    var idIn = h('input', { type: 'text', name: 'username', autocomplete: 'username', maxlength: mode === 'signup' ? '20' : '40', required: true, autocapitalize: 'off', spellcheck: 'false' });
    var idHint = mode === 'signup' ? h('small', { text: txt('me_id_hint') }) : null;
    f.appendChild(h('label', { class: 'hc-f' }, [h('span', { text: txt(mode === 'signup' ? 'me_id' : 'me_id_login') }), idIn, idHint]));
    var nk = null, nkHint = null;
    if (mode === 'signup') {
      idCheck(idIn, idHint);
      nk = h('input', { type: 'text', name: 'nickname', autocomplete: 'nickname', maxlength: '20', required: true, autocapitalize: 'off', spellcheck: 'false' });
      nkHint = h('small', { text: txt('me_nick_hint') });
      f.appendChild(h('label', { class: 'hc-f' }, [h('span', { text: txt('me_nick') }), nk, nkHint]));
      nickCheck(nk, nkHint);
    }
    var code = null;
    if (mode === 'recover') { code = h('input', { type: 'text', autocomplete: 'off', maxlength: '24', placeholder: 'XXXX-XXXX-XXXX-XXXX' }); f.appendChild(h('label', { class: 'hc-f' }, [h('span', { text: txt('me_code') }), code])); }
    var pw = h('input', { type: 'password', autocomplete: mode === 'login' ? 'current-password' : 'new-password', minlength: '8', maxlength: '200', required: true });
    f.appendChild(h('label', { class: 'hc-f' }, [h('span', { class: 'hc-pwl' }, [txt(mode === 'recover' ? 'me_newpw' : 'me_pw'), peek(pw)]), pw, mode !== 'login' ? h('small', { text: txt('me_pw_hint') }) : null]));
    var pw2 = null, agree = null, ts = null;
    if (mode !== 'login') { pw2 = h('input', { type: 'password', autocomplete: 'new-password', maxlength: '200' }); f.appendChild(h('label', { class: 'hc-f' }, [h('span', { text: txt('me_pw2') }), pw2])); }
    if (mode === 'signup') {
      agree = h('input', { type: 'checkbox' });
      f.appendChild(agreeBox(agree));
      ts = h('div', { style: 'margin-top:12px' }); f.appendChild(ts);
      cfg().then(function (c) { if (c.turnstile) turnstile(ts, c.turnstile); });
    }
    var hp = h('input', { type: 'text', name: 'website', tabindex: '-1', autocomplete: 'off', class: 'hc-hp', 'aria-hidden': 'true' });
    f.appendChild(hp);
    var err = h('div', { class: 'hc-err', role: 'alert' });
    var btn = h('button', { type: 'submit', class: 'hc-btn pri', style: 'width:100%;justify-content:center;margin-top:14px', text: txt(mode === 'login' ? 'me_login' : mode === 'signup' ? 'me_signup' : 'me_submit') });
    f.appendChild(err); f.appendChild(btn);
    if (mode === 'login') f.appendChild(h('div', { style: 'margin-top:12px;text-align:center' }, [h('button', { type: 'button', class: 'hc-link', text: txt('me_forgot'), onclick: function () { authForm('recover', done, host); } })]));
    else if (mode === 'recover') f.appendChild(h('div', { style: 'margin-top:12px;text-align:center' }, [h('button', { type: 'button', class: 'hc-link', text: '← ' + txt('me_login'), onclick: function () { authForm('login', done, host); } })]));
    host.appendChild(f);
    host.appendChild(h('p', { class: 'hc-why', text: txt('me_why') }));
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.textContent = '';
      var lid = idIn.value.normalize('NFC').trim(), n = nk ? nk.value.normalize('NFC').trim() : '';
      if (mode === 'signup') { lid = lid.toLowerCase(); if (!ID_RE.test(lid)) { err.textContent = txt('err_id_bad'); return; } if (!NICK_RE.test(n)) { err.textContent = txt('err_nick_bad'); return; } }
      else if (!lid) { err.textContent = txt('err_login'); return; }
      if (pw.value.length < 8) { err.textContent = txt('err_pw_short'); return; }
      if (pw2 && pw2.value !== pw.value) { err.textContent = txt('err_pw_match'); return; }
      if (agree && !agree.checked) { err.textContent = txt('err_agree'); return; }
      if (!window.crypto || !crypto.subtle) { err.textContent = txt('err_net'); return; }
      busy(btn, true);
      deriveKey(lid, pw.value).then(function (key) {
        var body = mode === 'signup' ? { id: lid, nick: n, key: key, agree: true, lang: LANG, hp: hp.value, t0: Date.now() - t0, ts: (ts && ts.dataset.token) || '' }
          : mode === 'login' ? { id: lid, key: key } : { id: lid, code: code.value, newkey: key };
        return api('auth/' + mode, body);
      }).then(function (j) {
        busy(btn, false);
        if (!j.ok) { err.textContent = errText(j.error); return; }
        loggedIn(j.nick);
        if (window.hxTrack && (mode === 'signup' || mode === 'login')) window.hxTrack(mode, LANG);
        if (j.recovery) { if (inDlg) { if (inDlg.close) inDlg.close(); inDlg.remove(); } showRecovery(j.recovery, done); } else done && done();
      });
    });
    setTimeout(function () { idIn.focus(); }, 50);
  }
  function agreeBox(cb) {
    return h('label', { class: 'hc-chk' }, [cb, h('span', { html: fmt(esc(txt('me_agree')), { terms: '<a href="' + C.terms_url + '" target="_blank">' + esc(txt('foot_terms')) + '</a>', privacy: '<a href="' + C.privacy_url + '" target="_blank">' + esc(txt('foot_privacy')) + '</a>' }) })]);
  }
  // 비밀번호 보기 단추
  function peek(input) {
    var b = h('button', { type: 'button', class: 'hc-peek', text: txt('me_pw_show'), 'aria-pressed': 'false' });
    b.addEventListener('click', function (e) { e.preventDefault(); var on = input.type === 'password'; input.type = on ? 'text' : 'password'; b.textContent = txt(on ? 'me_pw_hide' : 'me_pw_show'); b.setAttribute('aria-pressed', on); });
    return b;
  }
  // 닉네임 쓸 수 있는지 바로 알려 준다
  function nickCheck(input, hint) {
    var timer = null, base = hint.textContent;
    input.addEventListener('input', function () {
      clearTimeout(timer); hint.className = ''; hint.textContent = base;
      var n = input.value.normalize('NFC').trim();
      if (n.length < 2) return;
      if (!NICK_RE.test(n)) { hint.className = 'bad'; hint.textContent = txt('err_nick_bad'); return; }
      timer = setTimeout(function () {
        api('auth/nick?n=' + encodeURIComponent(n)).then(function (j) {
          if (!j.ok || input.value.normalize('NFC').trim() !== n) return;
          hint.className = j.free ? 'good' : 'bad';
          hint.textContent = j.free ? txt('me_nick_free') : txt(j.bad ? 'err_nick_bad' : 'err_nick_taken');
        });
      }, 400);
    });
  }
  // 아이디 쓸 수 있는지 바로 알려 준다 (대문자는 소문자로 바꿔 준다)
  function idCheck(input, hint) {
    var timer = null, base = hint.textContent;
    input.addEventListener('input', function () {
      clearTimeout(timer); hint.className = ''; hint.textContent = base;
      var v = input.value.trim().toLowerCase();
      if (v.length < 4) return;
      if (!ID_RE.test(v)) { hint.className = 'bad'; hint.textContent = txt('err_id_bad'); return; }
      timer = setTimeout(function () {
        api('auth/id?n=' + encodeURIComponent(v)).then(function (j) {
          if (!j.ok || input.value.trim().toLowerCase() !== v) return;
          hint.className = j.free ? 'good' : 'bad';
          hint.textContent = j.free ? txt('me_id_free') : txt(j.bad ? 'err_id_bad' : 'err_id_taken');
        });
      }, 400);
    });
  }
  // Google Identity Services 단추 (ID 토큰만 받는다)
  function gis(box, clientId, text, onCred, onReady) {
    function draw() {
      if (!document.body.contains(box) || !window.google || !window.google.accounts) return;
      if (onReady) onReady();
      window.google.accounts.id.initialize({ client_id: clientId, callback: function (r) { if (r && r.credential) onCred(r.credential); }, ux_mode: 'popup', auto_select: false, itp_support: true, use_fedcm_for_button: true });
      window.google.accounts.id.renderButton(box, { type: 'standard', theme: 'outline', size: 'large', shape: 'pill', text: text, logo_alignment: 'center', locale: GIS_LOC[LANG] || 'en', width: Math.max(220, Math.min(380, box.clientWidth || 320)) });
    }
    if (window.google && window.google.accounts && window.google.accounts.id) return draw();
    var have = document.querySelector('script[data-gis]');
    if (have) { have.addEventListener('load', draw); return; }
    var sc = h('script', { src: 'https://accounts.google.com/gsi/client', async: true, 'data-gis': '1' });
    sc.onload = draw; document.head.appendChild(sc);
  }
  function googleIn(cred, done, host) {
    var inDlg = host.closest && host.closest('dialog');
    api('auth/google', { credential: cred, lang: LANG }).then(function (j) {
      if (j.ok) { loggedIn(j.nick); if (window.hxTrack) window.hxTrack(j.created ? 'signup' : 'login', 'google'); done && done(); return; }
      if (j.error !== 'need_nick') { toast(errText(j.error)); return; }
      // 처음 오는 구글 계정: 닉네임만 정하면 가입 끝
      host.innerHTML = '';
      var dlgT = inDlg && inDlg.querySelector('.hc-top h2'); if (dlgT) dlgT.textContent = txt('me_signup');
      var nk = h('input', { type: 'text', autocomplete: 'username', maxlength: '20', autocapitalize: 'off', spellcheck: 'false' });
      var hint = h('small', { text: txt('me_nick_hint') }), agree = h('input', { type: 'checkbox' });
      var err = h('div', { class: 'hc-err', role: 'alert' }), btn = h('button', { type: 'submit', class: 'hc-btn pri', style: 'width:100%;justify-content:center;margin-top:14px', text: txt('me_signup') });
      var f = h('form', { novalidate: true }, [h('h3', { text: txt('me_g_nick_h'), style: 'font-size:18px;margin:4px 0 0' }), h('p', { class: 'hc-note', text: txt('me_g_nick_p') }),
        h('label', { class: 'hc-f' }, [h('span', { text: txt('me_nick') }), nk, hint]), agreeBox(agree), err, btn]);
      nickCheck(nk, hint);
      f.addEventListener('submit', function (e) {
        e.preventDefault(); err.textContent = '';
        var n = nk.value.normalize('NFC').trim();
        if (!NICK_RE.test(n)) { err.textContent = txt('err_nick_bad'); return; }
        if (!agree.checked) { err.textContent = txt('err_agree'); return; }
        busy(btn, true);
        api('auth/google', { credential: cred, nick: n, agree: true, lang: LANG }).then(function (r) {
          busy(btn, false);
          if (!r.ok) { err.textContent = errText(r.error); return; }
          loggedIn(r.nick); if (window.hxTrack) window.hxTrack('signup', 'google'); done && done();
        });
      });
      host.appendChild(f); setTimeout(function () { nk.focus(); }, 50);
    });
  }
  function turnstile(box, key) {
    function draw() { window.turnstile.render(box, { sitekey: key, callback: function (t) { box.dataset.token = t; } }); }
    if (window.turnstile) return draw();
    var s = h('script', { src: 'https://challenges.cloudflare.com/turnstile/v0/api.js?render=explicit', async: true });
    s.onload = draw; document.head.appendChild(s);
  }
  function showRecovery(code, done) {
    var d = dialog(txt('me_rec_h'));
    d.el.appendChild(h('p', { text: txt('me_rec_p'), style: 'margin:10px 0 0' }));
    d.el.appendChild(h('div', { class: 'hc-code', text: code }));
    var box = d.el.querySelector('.hc-code');
    function pick() { var r = document.createRange(); r.selectNodeContents(box); var sel = getSelection(); sel.removeAllRanges(); sel.addRange(r); }
    var cp = h('button', { type: 'button', class: 'hc-btn', text: '⧉ ' + txt('sh_copy'), onclick: function () {
      if (navigator.clipboard && navigator.clipboard.writeText) navigator.clipboard.writeText(code).then(function () { cp.textContent = '✓ ' + txt('sh_copy'); }, pick); else pick();
    } });
    d.el.appendChild(h('div', { style: 'display:flex;gap:8px;flex-wrap:wrap' }, [cp, h('button', { type: 'button', class: 'hc-btn pri', text: txt('me_rec_done'), onclick: function () { d.close(); done && done(); } })]));
  }
  function needLogin(after) {
    Promise.all([cfg(), strings()]).then(function (r) { var c = r[0];
      if (!c.ready) { toast(txt('err_off')); return; }
      var d = dialog(txt('me_login'));
      authForm('login', function () { d.close(); after && after(); }, d.el);
    });
  }
  window.hcLogin = needLogin;

  // ── 찜 목록 동기화 ──
  function syncSaved(force) {
    if (!flag()) return Promise.resolve(0);
    var last = +load(SYNC_KEY, '0');
    if (!force && Date.now() - last < 10 * 60e3) return Promise.resolve(0);
    var local = load(SAVED_KEY, {}), before = Object.keys(local).length;
    return api('saved', { op: 'merge', items: local }).then(function (j) {
      if (j._status === 401) { store(NICK_KEY, null); paintNav(); return 0; }
      if (!j.ok) return 0;
      store(SAVED_KEY, j.items); store(SYNC_KEY, String(Date.now()));
      document.dispatchEvent(new Event('hx:synced'));
      return before ? 1 : 0;
    });
  }
  document.addEventListener('hx:saved', function (e) {
    if (!flag() || !e.detail) return;
    var x = e.detail;
    api('saved', { op: 'set', id: x.id, on: x.on, n: x.item && x.item.n, u: x.item && x.item.u, t: x.item && x.item.t, at: x.item && x.item.at });
  });

  // ── 등급·뱃지 ──
  function lvName(lv) { return txt('lv_' + lv); }
  function chip(lv) { return lv ? h('span', { class: 'hc-lv l' + lv, title: lvName(lv), text: LV_E[lv - 1] + ' Lv.' + lv }) : null; }
  function nameEl(a, style) {
    if (a.anon || a.gone || !a.name) return h('b', { text: authorName(a), style: style || null });
    return h('button', { type: 'button', class: 'hc-name', style: style || null, text: a.name, onclick: function (e) { e.preventDefault(); e.stopPropagation(); openCard(a.name); } });
  }
  function pageRegion() {
    var m = REGION_RE.exec(location.pathname); if (m) return m[1];
    var a = [].map.call(document.querySelectorAll('.crumbs a[href]'), function (x) { return REGION_RE.exec(x.getAttribute('href') + '/'); }).filter(Boolean)[0];
    return a ? a[1] : '';
  }
  function kst(d) { return new Date((d ? d * 1000 : Date.now()) + 9 * 3600e3).toISOString().slice(0, 10); }
  function badgeName(id) { return txt('b_' + id); }
  // 점수·뱃지·등급이 바뀌면 알려 준다
  var celebrated = {};
  function celebrate(g) {
    try { sessionStorage.removeItem(GAIN_KEY); } catch (e) {}
    if (!g) return;
    var key = JSON.stringify(g); if (celebrated[key] && Date.now() - celebrated[key] < 4000) return; celebrated[key] = Date.now();
    paintNav();
    var parts = [];
    if (g.join) parts.push(fmt(txt('gm_join'), { n: g.pts }));
    else if (g.daily) parts.push(fmt(txt('gm_daily'), { n: g.daily, d: g.streak }) + (g.bonus ? ' · ' + fmt(txt('gm_bonus'), { n: g.bonus }) : ''));
    else if (g.pts) parts.push((g.pts > 0 ? '+' : '−') + Math.abs(g.pts) + ' P');
    (g.badges || []).forEach(function (b) { parts.push((BADGE_E[b] || '🏅') + ' ' + fmt(txt('gm_badge'), { b: badgeName(b) })); });
    if (g.up) return levelUp(g, parts);
    if (parts.length) toast(parts.join('  ·  '));
  }
  function levelUp(g, parts) {
    var d = dialog(txt('gm_up_h'));
    d.dlg.classList.add('hc-up');
    d.el.appendChild(h('div', { class: 'hc-up-e', text: LV_E[g.lv - 1] }));
    d.el.appendChild(h('p', { class: 'hc-up-p', text: fmt(txt('gm_up_p'), { lv: g.lv, name: lvName(g.lv) }) }));
    d.el.appendChild(h('p', { class: 'hc-note', style: 'text-align:center', text: txt('lv_' + g.lv + '_d') }));
    if (parts.length) d.el.appendChild(h('p', { class: 'hc-up-x', text: parts.join('  ·  ') }));
    d.el.appendChild(h('div', { style: 'display:flex;gap:8px;justify-content:center;flex-wrap:wrap;margin-top:16px' }, [
      h('a', { class: 'hc-btn', href: C.me_url + '#badges', text: txt('gm_up_go') }),
      h('button', { type: 'button', class: 'hc-btn pri', text: txt('gm_ok'), onclick: function () { d.close(); } })]));
  }
  // 공개 회원 카드
  function openCard(n) {
    strings().then(function () {
      var d = dialog(n);
      api('members?nick=' + encodeURIComponent(n)).then(function (j) {
        if (!j.ok) { d.el.appendChild(h('p', { class: 'hc-note', text: errText(j.error === 'not_found' ? 'short' : j.error) })); return; }
        var p = j.profile;
        d.el.appendChild(pfHead(p, true));
        d.el.appendChild(h('p', { class: 'hc-note', text: fmt(txt('cd_joined'), { d: new Date(j.created * 1000).toLocaleDateString(LANG) }) + (p.best > 1 ? ' · ' + fmt(txt('cd_best'), { n: p.best }) : '') }));
        var grid = h('div', { class: 'hc-badges sm' });
        p.badges.forEach(function (b) { grid.appendChild(h('div', { class: 'hc-bd on', title: txt('b_' + b + '_d') }, [h('span', { class: 'e', text: BADGE_E[b] || '🏅' }), h('b', { text: badgeName(b) })])); });
        d.el.appendChild(grid);
      });
    });
  }
  // 등급 머리: 큰 그림 + 이름 + 점수 + 다음 등급까지
  function pfHead(p, small) {
    var nxt = p.next, pct = nxt ? Math.max(3, Math.min(100, Math.round((p.pts - p.cur) / (nxt - p.cur) * 100))) : 100;
    return h('div', { class: 'hc-pf' + (small ? ' sm' : '') + ' l' + p.lv }, [
      h('div', { class: 'hc-pf-e', text: LV_E[p.lv - 1], 'aria-hidden': 'true' }),
      h('div', { class: 'hc-pf-m' }, [
        h('div', { class: 'hc-pf-lv', text: 'Lv.' + p.lv }),
        h('div', { class: 'hc-pf-n', text: lvName(p.lv) }),
        h('div', { class: 'hc-pf-pts' }, [h('b', { text: p.pts.toLocaleString(LANG) }), ' P']),
        h('div', { class: 'hc-bar-o', role: 'progressbar', 'aria-valuemin': '0', 'aria-valuemax': '100', 'aria-valuenow': String(pct) }, [h('div', { class: 'hc-bar-i', style: 'width:' + pct + '%' })]),
        h('div', { class: 'hc-pf-nx', text: nxt ? fmt(txt('pf_next'), { n: (nxt - p.pts).toLocaleString(LANG), lv: p.lv + 1, name: lvName(p.lv + 1) }) : txt('pf_max') })])]);
  }
  // 게시판 위 '이번 달 활동왕'
  function rankStrip(box) {
    api('members?rank=month&limit=5').then(function (j) {
      if (!j.ok || !j.items || !j.items.length) return;
      box.hidden = false; box.innerHTML = '';
      box.appendChild(h('b', { class: 'hc-strip-h', text: '🏆 ' + txt('rk_h') }));
      var ol = h('ol');
      j.items.forEach(function (r) {
        ol.appendChild(h('li', null, [h('span', { class: 'm', text: ['🥇', '🥈', '🥉'][r.n - 1] || r.n + '.' }),
          h('button', { type: 'button', class: 'hc-name', text: r.nick, onclick: function () { openCard(r.nick); } }), chip(r.lv), h('span', { class: 'p', text: r.pts + ' P' })]));
      });
      box.appendChild(ol);
      box.appendChild(h('a', { class: 'hc-link', href: C.me_url + '#rank', text: txt('rk_more') + ' →' }));
    });
  }

  // ── 후기·댓글 ──
  function authorName(a) {
    if (a.anon) return a.no ? fmt(txt('cm_anon_n'), { n: a.no }) : txt('cm_anon_name');
    if (a.gone || !a.name) return txt('cm_deleted_user');
    return a.name;
  }
  function stars(n) { var s = ''; for (var i = 1; i <= 5; i++) s += i <= Math.round(n) ? '★' : '☆'; return s; }
  function thread(el, opt) {
    css();
    var target = opt.target, isPlace = target.indexOf('place:') === 0;
    var h1 = document.querySelector('h1');
    var ref = opt.ref || { n: (h1 ? h1.textContent : document.title).replace(/\s+/g, ' ').trim().slice(0, 80), u: location.pathname + (el.id ? '#' + el.id : '') };
    if (isPlace && !ref.r) ref.r = pageRegion();
    el.classList.add('hc', 'hc-thread'); el.innerHTML = '';
    var sum = h('div', { class: 'hc-sum' }), list = h('ol', { class: 'hc-list' }), moreBtn = h('button', { type: 'button', class: 'hc-btn hc-more', text: txt('cm_more'), hidden: true });
    var formBox = h('div');
    el.appendChild(sum); el.appendChild(formBox); el.appendChild(list); el.appendChild(moreBtn);
    if (isPlace) el.appendChild(h('p', { class: 'hc-note', text: txt('rv_note') }));
    var oldest = 0;
    function item(c) {
      var li = h('li', { class: 'hc-item', id: 'c' + c.id });
      var who = h('div', { class: 'hc-who' }, [nameEl(c.author), chip(c.author.lv), c.op ? h('span', { class: 'hc-tag op', text: txt('cm_author') }) : null,
        c.author.mine ? h('span', { class: 'hc-tag op', text: txt('cm_mine') }) : null,
        c.rating ? h('span', { style: 'color:#E3A008', text: stars(c.rating) }) : null, h('span', { text: ago(c.created) }),
        c.lang && c.lang !== LANG ? h('span', { class: 'hc-tag lang', text: (C.langs[c.lang] || c.lang) }) : null]);
      li.appendChild(who);
      if (c.status !== 'ok') { li.appendChild(h('div', { class: 'hc-hidden', text: '—' })); return li; }
      li.appendChild(h('div', { class: 'hc-text', html: linkify(c.body) }));
      var acts = h('div', { class: 'hc-acts' });
      if (c.lang !== LANG) acts.appendChild(h('a', { class: 'hc-link', href: translateUrl(c.body), target: '_blank', rel: 'noopener', text: txt('cm_translate') }));
      if (c.author.mine) acts.appendChild(h('button', { type: 'button', class: 'hc-link', text: txt('cm_delete'), onclick: function () {
        if (!confirm(txt('cm_delete_q'))) return;
        api('comments', { op: 'delete', id: c.id }).then(function (j) { if (j.ok) li.remove(); });
      } }));
      else acts.appendChild(h('button', { type: 'button', class: 'hc-link', text: txt('cm_report'), onclick: function () {
        if (!flag()) return needLogin();
        if (!confirm(txt('cm_report_q'))) return;
        api('comments', { op: 'report', id: c.id }).then(function (j) { if (j.ok) toast(txt('ok_reported')); });
      } }));
      li.appendChild(acts);
      return li;
    }
    function fetchPage(reset) {
      return api('comments?target=' + encodeURIComponent(target) + (oldest && !reset ? '&before=' + oldest : '')).then(function (j) {
        if (!j.ok) { sum.textContent = j.error === 'not_configured' ? txt('err_off') : ''; formBox.innerHTML = ''; return; }
        if (reset) list.innerHTML = '';
        if (isPlace) sum.innerHTML = j.count ? '<span class="stars">' + stars(j.avg || 0) + '</span><span>' + esc(fmt(txt('rv_avg'), { avg: j.avg, n: j.count })) + '</span>' : '';
        if (!j.items.length && reset) list.appendChild(h('li', { class: 'hc-empty', text: txt(isPlace ? 'rv_none' : 'cm_none') }));
        j.items.forEach(function (c) { list.appendChild(item(c)); oldest = c.id; });
        moreBtn.hidden = !j.more;
        if (opt.onCount) opt.onCount(j.count || 0);
        if (reset && /^#c\d+$/.test(location.hash)) { var go = document.getElementById(location.hash.slice(1)); if (go && el.contains(go)) go.scrollIntoView({ block: 'center' }); }
      });
    }
    moreBtn.addEventListener('click', function () { fetchPage(false); });
    function drawForm() {
      formBox.innerHTML = '';
      if (!flag()) {
        formBox.appendChild(h('button', { type: 'button', class: 'hc-btn pri', style: 'margin-top:12px', text: (isPlace ? '★ ' + txt('rv_write') : txt('cm_login')), onclick: function () { needLogin(drawForm); } }));
        return;
      }
      var rating = 0, starBox = null, t0 = Date.now();
      var f = h('form', { class: 'hc-form', novalidate: true });
      if (isPlace) {
        starBox = h('div', { class: 'hc-stars', role: 'radiogroup', 'aria-label': txt('rv_rating') });
        for (var i = 1; i <= 5; i++) (function (n) {
          starBox.appendChild(h('button', { type: 'button', role: 'radio', 'aria-label': n + '/5', text: '★', onclick: function () {
            rating = n; [].forEach.call(starBox.children, function (b, k) { b.classList.toggle('on', k < n); b.setAttribute('aria-checked', k === n - 1); });
          } }));
        })(i);
        f.appendChild(h('div', { class: 'row', style: 'margin-top:0' }, [h('b', { text: txt('rv_rating') }), starBox]));
      }
      var ta = h('textarea', { class: 'hc-ta', maxlength: '2000', placeholder: txt(isPlace ? 'rv_ph' : 'cm_ph'), 'aria-label': txt(isPlace ? 'rv_write' : 'cm_h'), style: 'margin-top:' + (isPlace ? '10px' : '0') });
      var anon = h('input', { type: 'checkbox' });
      var hp = h('input', { type: 'text', tabindex: '-1', autocomplete: 'off', class: 'hc-hp', 'aria-hidden': 'true' });
      var err = h('div', { class: 'hc-err', role: 'alert' });
      var btn = h('button', { type: 'submit', class: 'hc-btn pri', text: txt('cm_send') });
      f.appendChild(ta); f.appendChild(hp);
      f.appendChild(h('div', { class: 'row' }, [h('label', { class: 'hc-chk', style: 'margin:0' }, [anon, h('span', { text: txt('cm_anon') })]), btn]));
      f.appendChild(err);
      f.addEventListener('submit', function (e) {
        e.preventDefault(); err.textContent = '';
        if (isPlace && !rating) { err.textContent = txt('err_rating'); return; }
        if (ta.value.trim().length < (isPlace ? 5 : 2)) { err.textContent = txt('err_short'); return; }
        busy(btn, true);
        api('comments', { op: 'add', target: target, body: ta.value, rating: rating || null, anon: anon.checked, lang: LANG, hp: hp.value, t0: Date.now() - t0, ref: ref }).then(function (j) {
          busy(btn, false);
          if (j._status === 401) { store(NICK_KEY, null); paintNav(); return needLogin(drawForm); }
          if (!j.ok) { err.textContent = errText(j.error); return; }
          if (window.hxTrack) window.hxTrack(isPlace ? 'review_post' : 'comment', target.split(':')[0]);
          if (j.held) toast(txt('ok_held'));
          ta.value = ''; oldest = 0; fetchPage(true);
        });
      });
      formBox.appendChild(f);
    }
    drawForm();
    document.addEventListener('hc:login', drawForm);
    return fetchPage(true);
  }
  function lazy(el, fn) {
    if (!('IntersectionObserver' in window)) return fn();
    var io = new IntersectionObserver(function (es) { if (es[0].isIntersecting) { io.disconnect(); fn(); } }, { rootMargin: '300px 0px' });
    io.observe(el);
  }
  // 목록의 ★ 후기 단추 → 후기 창
  document.addEventListener('click', function (e) {
    var b = e.target.closest && e.target.closest('.hx-rev'); if (!b) return;
    var el = b.closest('[data-hx]'); if (!el) return;
    var tg = 'place:' + (el.dataset.cur || el.dataset.hx);
    var here = [].filter.call(document.querySelectorAll('[data-hc="thread"]'), function (x) { return x.dataset.target === tg; })[0];
    if (here) { (here.closest('section') || here).scrollIntoView({ behavior: 'smooth', block: 'start' }); return; }
    var url = el.dataset.cur ? C.baths_url + 'p/' + el.dataset.cur + '/' : location.pathname + '#' + (el.id || el.dataset.hx);
    strings().then(function () {
      var d = dialog(txt('rv_h') + ' · ' + (el.dataset.n || ''), true);
      var box = h('div'); d.el.appendChild(box);
      thread(box, { target: tg, ref: { n: (el.dataset.n || '').slice(0, 80), u: url, r: pageRegion() } });
    });
  });

  // ── 게시판 목록 ──
  var CATS = ['all', 'free', 'qna', 'tips'];
  function board(el) {
    css(); el.classList.add('hc');
    var q = new URLSearchParams(location.search);
    var st = { cat: CATS.indexOf(q.get('cat')) > 0 ? q.get('cat') : 'all', mine: q.get('lang') === 'mine', q: q.get('q') || '', page: Math.max(1, +q.get('page') || 1) };
    var cats = h('div', { class: 'hc-cats', role: 'tablist' });
    CATS.forEach(function (c) { cats.appendChild(h('button', { type: 'button', 'data-c': c, text: txt('bd_cat_' + c), onclick: function () { st.cat = c; st.page = 1; go(); } })); });
    var sel = h('select', { 'aria-label': txt('bd_lang_all') }, [h('option', { value: 'all', text: txt('bd_lang_all') }), h('option', { value: 'mine', text: txt('bd_lang_mine') })]);
    sel.addEventListener('change', function () { st.mine = sel.value === 'mine'; st.page = 1; go(); });
    var search = h('input', { type: 'search', class: 'hc-in', placeholder: txt('bd_search'), maxlength: '60', value: st.q });
    var sform = h('form', { class: 'grow', role: 'search', onsubmit: function (e) { e.preventDefault(); st.q = search.value.trim(); st.page = 1; go(); } }, [search]);
    var write = h('button', { type: 'button', class: 'hc-btn pri', text: '✎ ' + txt('bd_write'), onclick: function () { if (!flag()) return needLogin(openWrite); openWrite(); } });
    var bar = h('div', { class: 'hc-bar' }, [cats, sel, sform, write]);
    var writeBox = h('div'), list = h('ul', { class: 'hc-posts' }), pager = h('div', { class: 'hc-pager' });
    var strip = h('div', { class: 'hc-strip', hidden: true });
    el.appendChild(bar); el.appendChild(strip); el.appendChild(writeBox); el.appendChild(list); el.appendChild(pager);
    rankStrip(strip);
    el.appendChild(h('div', { class: 'hc-rules', html: '<b>' + esc(txt('bd_rules_h')) + '</b> · ' + esc(txt('bd_rules')) }));
    function go() {
      var p = new URLSearchParams(); if (st.cat !== 'all') p.set('cat', st.cat); if (st.mine) p.set('lang', 'mine'); if (st.q) p.set('q', st.q); if (st.page > 1) p.set('page', st.page);
      history.replaceState(null, '', location.pathname + (p.toString() ? '?' + p : ''));
      [].forEach.call(cats.children, function (b) { b.classList.toggle('on', b.dataset.c === st.cat); b.setAttribute('aria-selected', b.dataset.c === st.cat); });
      sel.value = st.mine ? 'mine' : 'all';
      list.innerHTML = '<li class="hc-empty">…</li>'; pager.innerHTML = '';
      var a = new URLSearchParams(); if (st.cat !== 'all') a.set('cat', st.cat); if (st.mine) a.set('lang', LANG); if (st.q) a.set('q', st.q); a.set('page', st.page);
      api('board?' + a).then(function (j) {
        list.innerHTML = '';
        if (!j.ok) { list.appendChild(h('li', { class: 'hc-empty', text: errText(j.error) })); return; }
        if (!j.items.length) list.appendChild(h('li', { class: 'hc-empty', text: txt('bd_empty') }));
        j.items.forEach(function (p) {
          list.appendChild(h('li', null, [h('a', { class: 'p', href: p.url }, [
            h('div', { class: 'hc-who' }, [h('span', { class: 'hc-cat', text: txt('bd_cat_' + p.cat) }), p.lang !== LANG ? h('span', { class: 'hc-tag lang', text: C.langs[p.lang] || p.lang }) : null]),
            h('h3', { text: p.title }), h('p', { text: p.excerpt }),
            h('div', { class: 'hc-who', style: 'margin-top:6px' }, [h('b', { text: authorName(p.author) }), chip(p.author.lv), h('span', { text: ago(p.created) }),
              h('span', { text: '💬 ' + p.ncomments }), h('span', { text: '♥ ' + p.likes })])])]));
        });
        if (st.page > 1) pager.appendChild(h('button', { type: 'button', class: 'hc-btn', text: '← ' + txt('bd_newer'), onclick: function () { st.page--; go(); scrollTo(0, el.offsetTop - 80); } }));
        else pager.appendChild(h('span'));
        if (j.more) pager.appendChild(h('button', { type: 'button', class: 'hc-btn', text: txt('bd_older') + ' →', onclick: function () { st.page++; go(); scrollTo(0, el.offsetTop - 80); } }));
      });
    }
    function openWrite() {
      writeBox.innerHTML = '';
      writeBox.appendChild(editor(null, function (j) { location.href = j.url; }, function () { writeBox.innerHTML = ''; }));
    }
    go();
  }
  function editor(post, saved, cancel) {
    var t0 = Date.now();
    var f = h('form', { class: 'hc-write', novalidate: true });
    var cat = h('select', { class: 'hc-in' }, ['free', 'qna', 'tips'].map(function (c) { return h('option', { value: c, text: txt('bd_cat_' + c) }); }));
    var title = h('input', { type: 'text', class: 'hc-in', maxlength: '100', placeholder: txt('bd_t'), value: post ? post.title : '' });
    var body = h('textarea', { class: 'hc-ta', maxlength: '8000', placeholder: txt('bd_body'), style: 'min-height:200px' });
    if (post) body.value = post.body;
    var anon = h('input', { type: 'checkbox' }), hp = h('input', { type: 'text', tabindex: '-1', autocomplete: 'off', class: 'hc-hp', 'aria-hidden': 'true' });
    var err = h('div', { class: 'hc-err', role: 'alert' }), btn = h('button', { type: 'submit', class: 'hc-btn pri', text: txt(post ? 'bd_save' : 'cm_send') });
    if (!post) f.appendChild(h('label', { class: 'hc-f', style: 'margin-top:0' }, [h('span', { text: txt('bd_cat') }), cat]));
    f.appendChild(h('label', { class: 'hc-f' }, [h('span', { text: txt('bd_t') }), title]));
    f.appendChild(h('div', { class: 'hc-f' }, [body])); f.appendChild(hp);
    f.appendChild(h('div', { class: 'row', style: 'display:flex;justify-content:space-between;gap:10px;flex-wrap:wrap;align-items:center;margin-top:10px' }, [
      post ? h('span') : h('label', { class: 'hc-chk', style: 'margin:0' }, [anon, h('span', { text: txt('cm_anon') })]),
      h('div', { style: 'display:flex;gap:8px' }, [h('button', { type: 'button', class: 'hc-btn', text: txt('bd_cancel'), onclick: cancel }), btn])]));
    f.appendChild(err);
    f.appendChild(h('p', { class: 'hc-note', text: txt('bd_rules') }));
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.textContent = '';
      if (title.value.trim().length < 2 || body.value.trim().length < 5) { err.textContent = txt('err_short'); return; }
      busy(btn, true);
      var req = post ? { op: 'edit', id: post.id, title: title.value, body: body.value } : { op: 'add', cat: cat.value, title: title.value, body: body.value, anon: anon.checked, lang: LANG, hp: hp.value, t0: Date.now() - t0 };
      api('board', req).then(function (j) {
        busy(btn, false);
        if (j._status === 401) { store(NICK_KEY, null); paintNav(); return needLogin(); }
        if (!j.ok) { err.textContent = errText(j.error); return; }
        if (window.hxTrack && !post) window.hxTrack('post', req.cat);
        if (j.held) { try { sessionStorage.setItem(MSG_KEY, txt('ok_held')); } catch (e2) {} }
        saved(j);
      });
    });
    setTimeout(function () { title.focus(); }, 50);
    return f;
  }

  // ── 게시글 ──
  function post(el) {
    css(); el.classList.add('hc');
    var id = +(el.dataset.post || new URLSearchParams(location.search).get('id') || 0);
    var ssr = $('[data-ssr]', el);
    if (!id) { el.innerHTML = '<p class="hc-empty">' + esc(txt('bd_empty')) + '</p>'; return; }
    api('board?id=' + id).then(function (j) {
      if (!j.ok) { if (!ssr) el.innerHTML = '<p class="hc-empty">' + esc(errText(j.error === 'not_found' ? 'short' : j.error)) + '</p>'; return; }
      var p = j.post;
      el.innerHTML = '';
      var art = h('article', { class: 'hc-post' }, [
        h('div', { class: 'hc-who' }, [h('a', { href: C.board_url + (p.cat ? '?cat=' + p.cat : ''), class: 'hc-cat', text: txt('bd_cat_' + p.cat) }), p.lang !== LANG ? h('span', { class: 'hc-tag lang', text: C.langs[p.lang] || p.lang }) : null]),
        h('h1', { text: p.title }),
        h('div', { class: 'hc-meta' }, [nameEl(p.author, 'color:var(--ink)'), chip(p.author.lv), p.author.mine ? h('span', { class: 'hc-tag op', text: txt('cm_mine') }) : null, h('span', { text: ago(p.created) })]),
        h('div', { class: 'hc-body', html: linkify(p.body) })]);
      var acts = h('div', { class: 'hc-acts' });
      var like = h('button', { type: 'button', class: 'hc-btn hc-like' + (p.liked ? ' on' : ''), text: '♥ ' + txt('bd_like') + ' ' + p.likes, onclick: function () {
        if (!flag()) return needLogin();
        api('board', { op: 'like', id: p.id }).then(function (r) { if (r.ok) { like.classList.toggle('on', r.liked); like.textContent = '♥ ' + txt('bd_like') + ' ' + r.likes; } });
      } });
      acts.appendChild(like);
      if (p.lang !== LANG) acts.appendChild(h('a', { class: 'hc-btn', href: translateUrl(p.title + '\n\n' + p.body), target: '_blank', rel: 'noopener', text: '文A ' + txt('cm_translate') }));
      acts.appendChild(h('button', { type: 'button', class: 'hc-btn', text: '↗', 'aria-label': 'share', onclick: function () { if (window.hpShare) hpShare({ url: location.href, title: p.title, text: '' }); } }));
      if (p.author.mine) {
        acts.appendChild(h('button', { type: 'button', class: 'hc-btn', text: txt('bd_edit'), onclick: function () {
          art.replaceWith(editor(p, function () { location.reload(); }, function () { location.reload(); }));
        } }));
        acts.appendChild(h('button', { type: 'button', class: 'hc-btn', text: txt('cm_delete'), onclick: function () {
          if (!confirm(txt('cm_delete_q'))) return;
          api('board', { op: 'delete', id: p.id }).then(function (r) { if (r.ok) location.href = C.board_url; });
        } }));
      } else acts.appendChild(h('button', { type: 'button', class: 'hc-btn', text: txt('cm_report'), onclick: function () {
        if (!flag()) return needLogin();
        if (!confirm(txt('cm_report_q'))) return;
        api('board', { op: 'report', id: p.id }).then(function (r) { if (r.ok) toast(txt('ok_reported')); });
      } }));
      art.appendChild(acts);
      el.appendChild(art);
      var cnt = h('h2', { text: fmt(txt('bd_comments'), { n: p.ncomments }), style: 'font-size:19px;margin-top:34px' });
      el.appendChild(cnt);
      var th = h('div', { id: 'comments' }); el.appendChild(th);
      thread(th, { target: 'post:' + p.id, ref: { n: p.title.slice(0, 80), u: location.pathname }, onCount: function (n) { cnt.textContent = fmt(txt('bd_comments'), { n: n }); } });
      el.appendChild(h('p', { style: 'margin-top:26px' }, [h('a', { href: C.board_url, class: 'hc-btn', text: '← ' + txt('bd_back') })]));
    });
  }

  // ── 마이페이지 ──
  function me(el) {
    css(); el.classList.add('hc'); el.innerHTML = '';
    cfg().then(function (c) {
      if (!c.ready) { el.appendChild(h('div', { class: 'hc-box', text: txt('err_off') })); return; }
      if (!flag()) {
        var box = h('div', { class: 'hc-box', style: 'max-width:460px' }); el.appendChild(box);
        authForm(location.hash === '#signup' ? 'signup' : 'login', function () { me(el); }, box);
        el.appendChild(howBox(true));
        return;
      }
      Promise.all([api('auth/me'), api('members?me=1')]).then(function (r) {
        var j = r[0], m = r[1];
        if (!j.ok) { store(NICK_KEY, null); store(LV_KEY, null); paintNav(); return me(el); }
        store(NICK_KEY, j.nick); store(CK_KEY, kst()); paintNav();
        if (location.hash === '#signup') history.replaceState(null, '', location.pathname);
        el.appendChild(h('div', { class: 'hc-me-head' }, [h('h2', { text: fmt(txt('me_hello'), { nick: j.nick }), style: 'font-size:24px;margin:0' }),
          h('button', { type: 'button', class: 'hc-btn', text: txt('me_logout'), onclick: function () { api('auth/logout', {}).then(function () { store(NICK_KEY, null); store(SYNC_KEY, null); store(LV_KEY, null); paintNav(); me(el); }); } })]));
        if (m.ok) el.appendChild(dashboard(m));
        // 찜 목록
        var sv = h('div', { class: 'hc-box' }, [h('h2', { text: '♡ ' + txt('hx_saved_h') })]), ul = h('ul', { class: 'hc-saved' });
        sv.appendChild(ul); el.appendChild(sv);
        syncSaved(true).then(function () {
          var s = load(SAVED_KEY, {}), ks = Object.keys(s).sort(function (a, b) { return (s[b].at || 0) - (s[a].at || 0); });
          if (!ks.length) ul.appendChild(h('li', { class: 'hc-empty', text: txt('me_none') }));
          ks.forEach(function (k) { ul.appendChild(h('li', null, [h('a', { href: s[k].u || '#' }, [s[k].n || k, s[k].t ? h('small', { text: s[k].t }) : null])])); });
        });
        // 내 글·후기
        var mine = h('div', { class: 'hc-box' }, [h('h2', { text: txt('me_posts_h') })]), ml = h('ul', { class: 'hc-saved' });
        mine.appendChild(ml); el.appendChild(mine);
        api('comments?mine=1').then(function (r) {
          if (!r.ok) return;
          var rows = [];
          (r.posts || []).forEach(function (p) { rows.push({ at: p.created, html: h('a', { href: ROOT + (C.folders[p.lang] || '') + 'board/p/' + p.id }, [p.title, h('small', { text: txt('bd_cat_' + p.cat) + ' · ' + ago(p.created) })]) }); });
          (r.comments || []).forEach(function (c) {
            var href = '#', what = c.tname || c.target;
            if (c.target.indexOf('post:') === 0) href = ROOT + 'board/p/' + c.target.slice(5) + '#c' + c.id;
            else if (c.target.indexOf('guide:') === 0) href = C.guide_url + c.target.slice(6) + '/#c' + c.id;
            else if (c.target.indexOf('place:') === 0) { href = c.turl || (C.baths_url + 'p/' + c.target.slice(6) + '/'); what = (c.rating ? stars(c.rating) + ' ' : '') + (c.tname || c.target.slice(6)); }
            if (c.turl && c.target.indexOf('place:') !== 0) href = c.turl.split('#')[0] + '#c' + c.id;
            rows.push({ at: c.created, html: h('a', { href: href }, [c.body.slice(0, 80), h('small', { text: what + ' · ' + ago(c.created) })]) });
          });
          rows.sort(function (a, b) { return b.at - a.at; });
          if (!rows.length) ml.appendChild(h('li', { class: 'hc-empty', text: txt('me_none') }));
          rows.forEach(function (x) { ml.appendChild(h('li', null, [x.html])); });
        });
        // 계정: 구글 연결·비밀번호·탈퇴
        el.appendChild(h('h2', { class: 'hc-sec', text: txt('ac_h') }));
        el.appendChild(nickBox(j, el));
        if (c.google) el.appendChild(googleBox(j, el));
        el.appendChild(j.haspw === false ? setPwBox(el, j) : pwBox(j.login_id || j.nick));
        el.appendChild(delBox(j.login_id || j.nick, el, j.haspw === false));
      });
    });
  }
  // 등급 카드 + 탭(뱃지 · 점수 기록 · 순위 · 점수 얻는 법)
  function dashboard(m) {
    var p = m.profile, wrap = h('div', { class: 'hc-box hc-dash' });
    wrap.appendChild(pfHead(p));
    wrap.appendChild(h('div', { class: 'hc-pf-chips' }, [
      h('span', { text: '🔥 ' + fmt(txt('pf_streak'), { n: p.streak }) + ' · ' + fmt(txt('pf_best'), { n: p.best }) }),
      h('span', { text: '🏅 ' + fmt(txt('pf_badges'), { n: p.badges.length, t: p.nbadges }) }),
      m.rank ? h('span', { text: '🏆 ' + fmt(txt('pf_rank'), { n: m.rank }) }) : null]));
    var tabs = h('div', { class: 'hc-tabs', role: 'tablist' }), pane = h('div', { class: 'hc-pane' });
    var T = [['badges', 'tb_badges'], ['points', 'tb_points'], ['rank', 'tb_rank'], ['how', 'tb_how']];
    function show(k) {
      [].forEach.call(tabs.children, function (b) { b.classList.toggle('on', b.dataset.k === k); b.setAttribute('aria-selected', b.dataset.k === k); });
      pane.innerHTML = '';
      if (k === 'badges') pane.appendChild(badgeGrid(p.badges));
      else if (k === 'points') pane.appendChild(historyList(m.history));
      else if (k === 'rank') pane.appendChild(rankBox(p));
      else pane.appendChild(howBox(false, p.lv));
    }
    T.forEach(function (t) { tabs.appendChild(h('button', { type: 'button', role: 'tab', 'data-k': t[0], text: txt(t[1]), onclick: function () { show(t[0]); history.replaceState(null, '', '#' + t[0]); } })); });
    wrap.appendChild(tabs); wrap.appendChild(pane);
    var start = (location.hash || '').slice(1);
    show(T.some(function (t) { return t[0] === start; }) ? start : 'badges');
    if (start && T.some(function (t) { return t[0] === start; })) setTimeout(function () { wrap.scrollIntoView({ block: 'start' }); }, 60);
    return wrap;
  }
  function badgeGrid(have) {
    var g = h('div', { class: 'hc-badges' });
    BADGES.slice().sort(function (a, b) { return (have.indexOf(a) < 0) - (have.indexOf(b) < 0); }).forEach(function (b) {
      var on = have.indexOf(b) >= 0;
      g.appendChild(h('div', { class: 'hc-bd' + (on ? ' on' : '') }, [h('span', { class: 'e', text: BADGE_E[b], 'aria-hidden': 'true' }), h('b', { text: badgeName(b) }),
        h('small', { text: (on ? '' : '🔒 ') + txt('b_' + b + '_d') })]));
    });
    return g;
  }
  function historyList(rows) {
    var ul = h('ul', { class: 'hc-hist' });
    if (!rows || !rows.length) ul.appendChild(h('li', { class: 'hc-empty', text: txt('pt_none') }));
    (rows || []).forEach(function (x) {
      var label = txt('hk_' + x.kind) + (x.note ? ' — ' + x.note : '');
      var href = null;
      if (x.kind === 'post' && /^p\d+$/.test(x.ref || '')) href = ROOT + 'board/p/' + x.ref.slice(1);
      else if (x.kind === 'liked' && /^p\d+:/.test(x.ref || '')) href = ROOT + 'board/p/' + x.ref.slice(1).split(':')[0];
      ul.appendChild(h('li', null, [href ? h('a', { href: href, text: label }) : h('span', { text: label }), h('small', { text: x.day }),
        h('b', { class: x.pts < 0 ? 'neg' : '', text: (x.pts > 0 ? '+' : x.pts < 0 ? '−' : '') + Math.abs(x.pts) + ' P' })]));
    });
    return ul;
  }
  function rankBox(p) {
    var box = h('div'), scope = 'month';
    var sw = h('div', { class: 'hc-cats', role: 'tablist', style: 'margin-top:4px' }), list = h('ol', { class: 'hc-rank' });
    [['month', 'rk_month'], ['all', 'rk_all']].forEach(function (s2) { sw.appendChild(h('button', { type: 'button', 'data-c': s2[0], text: txt(s2[1]), onclick: function () { scope = s2[0]; go(); } })); });
    var hide = h('input', { type: 'checkbox' }); hide.checked = !p.hide_rank;
    hide.addEventListener('change', function () { api('members', { op: 'rank_hide', on: !hide.checked }).then(function () { p.hide_rank = !hide.checked; go(); }); });
    box.appendChild(sw); box.appendChild(list);
    box.appendChild(h('label', { class: 'hc-chk' }, [hide, h('span', { text: txt('rk_show') })]));
    function go() {
      [].forEach.call(sw.children, function (b) { b.classList.toggle('on', b.dataset.c === scope); });
      list.innerHTML = '<li class="hc-empty">…</li>';
      api('members?rank=' + scope + '&limit=30').then(function (j) {
        list.innerHTML = '';
        if (!j.ok || !j.items.length) { list.appendChild(h('li', { class: 'hc-empty', text: txt('rk_none') })); return; }
        j.items.forEach(function (r) {
          list.appendChild(h('li', { class: r.mine ? 'me' : '' }, [h('span', { class: 'm', text: ['🥇', '🥈', '🥉'][r.n - 1] || String(r.n) }),
            h('button', { type: 'button', class: 'hc-name', text: r.nick, onclick: function () { openCard(r.nick); } }), chip(r.lv),
            r.mine ? h('span', { class: 'hc-tag op', text: txt('rk_you') }) : null, h('b', { class: 'p', text: r.pts.toLocaleString(LANG) + ' P' })]));
        });
      });
    }
    go();
    return box;
  }
  // 점수 얻는 법 + 등급표 (로그인 전 화면에도 보여 준다)
  function howBox(outside, cur) {
    var box = h('div', { class: outside ? 'hc-box hc-how' : 'hc-how' });
    if (outside) box.appendChild(h('h2', { text: '♨️ ' + txt('how_h') }));
    var tb = h('table', { class: 'hc-tbl' }, [h('thead', null, [h('tr', null, [h('th', { text: txt('how_act') }), h('th', { text: txt('how_pts') }), h('th', { text: txt('how_cap') })])])]);
    var tbody = h('tbody');
    HOW.forEach(function (r) { tbody.appendChild(h('tr', null, [h('td', { text: txt('how_' + r[0]) }), h('td', { text: typeof r[1] === 'number' ? '+' + r[1] : r[1] }), h('td', { text: r[2] ? String(r[2]) : '—' })])); });
    tb.appendChild(tbody);
    box.appendChild(h('div', { class: 'hc-scroll' }, [tb]));
    box.appendChild(h('h3', { text: txt('how_lv_h'), style: 'font-size:16px;margin:18px 0 6px' }));
    var lv = h('ol', { class: 'hc-ladder' });
    LV_E.forEach(function (e, i) { lv.appendChild(h('li', { class: cur === i + 1 ? 'me' : '' }, [h('span', { class: 'e', text: e }), h('b', { text: 'Lv.' + (i + 1) + ' ' + lvName(i + 1) }), h('small', { text: txt('lv_' + (i + 1) + '_d') }), h('span', { class: 'p', text: LV_MIN[i].toLocaleString(LANG) + ' P' })])); });
    box.appendChild(lv);
    box.appendChild(h('p', { class: 'hc-note', text: txt('how_note') }));
    return box;
  }
  function googleBox(j, root) {
    var box = h('div', { class: 'hc-box' }, [h('h2', { text: txt('ac_google') })]);
    if (j.google) {
      box.appendChild(h('p', { style: 'margin:4px 0 0' }, [h('b', { text: '✓ ' + txt('ac_google_on') })]));
      if (j.haspw) box.appendChild(h('button', { type: 'button', class: 'hc-link', style: 'margin-top:8px', text: txt('ac_unlink'), onclick: function () {
        if (!confirm(txt('ac_unlink') + '?')) return;
        api('auth/google', { unlink: true }).then(function (r) { if (r.ok) me(root); else toast(errText(r.error)); });
      } }));
      return box;
    }
    box.appendChild(h('p', { class: 'hc-note', style: 'margin-top:0', text: txt('ac_google_link') }));
    var b = h('div', { class: 'hc-gbtn' }); box.appendChild(b);
    box.hidden = true;
    cfg().then(function (c) { gis(b, c.google, 'continue_with', function (cred) {
      api('auth/google', { credential: cred, link: true }).then(function (r) { if (r.ok) { toast(txt('ok_linked')); me(root); } else toast(errText(r.error)); });
    }, function () { box.hidden = false; }); });
    return box;
  }
  // 구글로만 가입한 회원: 로그인 아이디와 비밀번호를 처음 만든다
  function setPwBox(root, me0) {
    var idIn = me0.login_id ? null : h('input', { type: 'text', autocomplete: 'username', maxlength: '20', class: 'hc-in', autocapitalize: 'off', spellcheck: 'false' });
    var idHint = idIn ? h('small', { text: txt('me_id_hint') }) : null;
    var nw = h('input', { type: 'password', autocomplete: 'new-password', class: 'hc-in' }), nw2 = h('input', { type: 'password', autocomplete: 'new-password', class: 'hc-in' });
    var err = h('div', { class: 'hc-err', role: 'alert' }), btn = h('button', { type: 'submit', class: 'hc-btn', text: txt('ac_setpw_h'), style: 'margin-top:12px' });
    var f = h('form', { class: 'hc-box', novalidate: true }, [h('h2', { text: txt('ac_setpw_h') }), h('p', { class: 'hc-note', style: 'margin-top:0', text: txt('ac_setpw_p') }),
      idIn ? h('label', { class: 'hc-f' }, [h('span', { text: txt('me_id') }), idIn, idHint]) : null,
      h('label', { class: 'hc-f' }, [h('span', { text: txt('me_newpw') }), nw, h('small', { text: txt('me_pw_hint') })]), h('label', { class: 'hc-f' }, [h('span', { text: txt('me_pw2') }), nw2]), btn, err]);
    if (idIn) idCheck(idIn, idHint);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.textContent = '';
      var lid = idIn ? idIn.value.trim().toLowerCase() : me0.login_id;
      if (idIn && !ID_RE.test(lid)) { err.textContent = txt('err_id_bad'); return; }
      if (nw.value.length < 8) { err.textContent = txt('err_pw_short'); return; }
      if (nw.value !== nw2.value) { err.textContent = txt('err_pw_match'); return; }
      busy(btn, true);
      deriveKey(lid, nw.value).then(function (k) { return api('auth/password', { id: lid, newkey: k }); }).then(function (j) {
        busy(btn, false);
        if (!j.ok) { err.textContent = errText(j.error); return; }
        if (j.recovery) showRecovery(j.recovery, function () { me(root); }); else me(root);
      });
    });
    return f;
  }
  // 로그인 아이디 보기 + 닉네임 바꾸기 (30일에 한 번)
  function nickBox(j, root) {
    var inp = h('input', { type: 'text', autocomplete: 'nickname', maxlength: '20', class: 'hc-in', value: j.nick, autocapitalize: 'off', spellcheck: 'false' });
    var hint = h('small', { text: txt('me_nick_hint') }), err = h('div', { class: 'hc-err', role: 'alert' });
    var btn = h('button', { type: 'submit', class: 'hc-btn', text: txt('ac_nick_h'), style: 'margin-top:12px' });
    var wait = j.nick_next ? fmt(txt('err_nick_wait'), { d: new Date(j.nick_next * 1000).toLocaleDateString(LANG) }) : '';
    var f = h('form', { class: 'hc-box', novalidate: true }, [h('h2', { text: txt('ac_nick_h') }),
      j.login_id ? h('p', { class: 'hc-note', style: 'margin-top:0' }, [fmt(txt('ac_myid'), { id: '' }), h('b', { text: j.login_id, style: 'color:var(--ink)' })]) : null,
      h('p', { class: 'hc-note', style: 'margin-top:0', text: txt('ac_nick_p') }),
      h('label', { class: 'hc-f' }, [h('span', { text: txt('me_nick') }), inp, hint]), btn, err]);
    nickCheck(inp, hint);
    if (wait) { inp.disabled = true; btn.disabled = true; err.className = 'hc-note'; err.textContent = wait; }
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.className = 'hc-err'; err.textContent = '';
      var n = inp.value.normalize('NFC').trim();
      if (n === j.nick) return;
      if (!NICK_RE.test(n)) { err.textContent = txt('err_nick_bad'); return; }
      busy(btn, true);
      api('auth/rename', { nick: n }).then(function (r) {
        busy(btn, false);
        if (!r.ok) { err.textContent = r.error === 'nick_wait' && r.next ? fmt(txt('err_nick_wait'), { d: new Date(r.next * 1000).toLocaleDateString(LANG) }) : errText(r.error); return; }
        store(NICK_KEY, r.nick); paintNav(); toast(txt('ok_nick')); me(root);
      });
    });
    return f;
  }
  function pwBox(n) {
    var cur = h('input', { type: 'password', autocomplete: 'current-password', class: 'hc-in' }), nw = h('input', { type: 'password', autocomplete: 'new-password', class: 'hc-in' });
    var err = h('div', { class: 'hc-err', role: 'alert' }), btn = h('button', { type: 'submit', class: 'hc-btn', text: txt('me_change_pw'), style: 'margin-top:12px' });
    var f = h('form', { class: 'hc-box', novalidate: true }, [h('h2', { text: txt('me_change_pw') }), h('label', { class: 'hc-f' }, [h('span', { text: txt('me_curpw') }), cur]),
      h('label', { class: 'hc-f' }, [h('span', { text: txt('me_newpw') }), nw, h('small', { text: txt('me_pw_hint') })]), btn, err]);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.className = 'hc-err'; err.textContent = '';
      if (nw.value.length < 8) { err.textContent = txt('err_pw_short'); return; }
      busy(btn, true);
      Promise.all([deriveKey(n, cur.value), deriveKey(n, nw.value)]).then(function (k) { return api('auth/password', { key: k[0], newkey: k[1] }); }).then(function (j) {
        busy(btn, false);
        if (!j.ok) { err.textContent = errText(j.error); return; }
        err.className = 'hc-ok'; err.textContent = '✓ ' + txt('ok_saved'); cur.value = nw.value = '';
      });
    });
    return f;
  }
  function delBox(n, root, nopw) {
    var pw = h('input', { type: nopw ? 'text' : 'password', autocomplete: nopw ? 'off' : 'current-password', class: 'hc-in' });
    var err = h('div', { class: 'hc-err', role: 'alert' }), btn = h('button', { type: 'submit', class: 'hc-btn', text: txt('me_delete'), style: 'margin-top:12px;border-color:#E0B4B0;color:#B3261E' });
    var f = h('form', { class: 'hc-box', novalidate: true }, [h('h2', { text: txt('me_delete') }), h('p', { class: 'hc-note', text: txt('me_delete_p'), style: 'margin-top:0' }),
      h('label', { class: 'hc-f' }, [h('span', { text: txt(nopw ? 'ac_del_type' : 'me_pw') }), pw]), btn, err]);
    f.addEventListener('submit', function (e) {
      e.preventDefault(); err.textContent = '';
      if (!confirm(txt('me_delete') + '?')) return;
      busy(btn, true);
      (nopw ? Promise.resolve({ confirm: pw.value }) : deriveKey(n, pw.value).then(function (k) { return { key: k }; })).then(function (b) { return api('auth/delete', b); }).then(function (j) {
        busy(btn, false);
        if (!j.ok) { err.textContent = errText(j.error); return; }
        store(NICK_KEY, null); store(SYNC_KEY, null); store(LV_KEY, null); paintNav(); me(root);
      });
    });
    return f;
  }

  // ── 시작 ──
  paintNav();
  (function () { var g = null; try { g = JSON.parse(sessionStorage.getItem(GAIN_KEY) || 'null'); } catch (e) {} if (g) strings().then(function () { setTimeout(function () { celebrate(g); }, 400); }); })();
  (function () { var m = null; try { m = sessionStorage.getItem(MSG_KEY); sessionStorage.removeItem(MSG_KEY); } catch (e) {} if (m) setTimeout(function () { toast(m); }, 4500); })();
  // 로그인한 회원은 하루 한 번 방문 점수를 받는다 (마이페이지는 스스로 부른다)
  if (flag() && (!load(NICK_KEY, '') || load(CK_KEY, '') !== kst()) && !document.querySelector('[data-hc="me"]')) api('auth/me').then(function (j) {
    if (j.ok) { store(NICK_KEY, j.nick); store(CK_KEY, kst()); paintNav(); }
    else if (j._status === 401) { store(NICK_KEY, null); store(LV_KEY, null); paintNav(); }
  });
  syncSaved(false);
  document.querySelectorAll('[data-hc]').forEach(function (el) {
    var k = el.dataset.hc;
    if (k === 'thread') (/^#c\d+$/.test(location.hash) ? function (x, f) { f(); } : lazy)(el, function () { strings().then(function () { thread(el, { target: el.dataset.target }); }); });
    else strings().then(function () {
      if (k === 'board') board(el);
      else if (k === 'post') post(el);
      else if (k === 'me') me(el);
    });
  });
})();
