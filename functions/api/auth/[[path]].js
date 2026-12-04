// /api/auth/* — 닉네임 회원 (이메일·전화번호를 받지 않는다) + 구글 계정으로 가입·로그인
//   POST signup   {id, nick, key, agree, lang, hp, t0, ts}  → {ok, nick, recovery, gain}   (id: 로그인 아이디, nick: 공개 닉네임)
//   POST login    {id, key}  (예전 화면은 nick 으로 보냄)   → {ok, nick, gain}
//   POST rename   {nick}   회원이 직접 닉네임 바꾸기 (30일에 한 번, 아이디·비밀번호는 그대로)
//   GET  id?n=<아이디>                                   → {ok, free}
//   POST google   {credential, nick?, agree?, lang?}    → {ok, nick, gain} | {ok:false, error:'need_nick'}
//   POST google   {credential, link:true} · {unlink:true}   (로그인한 회원이 구글 계정 연결·해제)
//   POST logout
//   GET  me                                             → {ok, nick, created, level, google, haspw, gain(하루 첫 방문 점수)}
//   GET  nick?n=<닉네임>                                → {ok, free}
//   POST password {key, newkey}  (비밀번호 없는 구글 회원은 {id, newkey} 로 아이디와 비밀번호를 처음 정하기 → recovery)
//   POST recover  {id, code, newkey}                    → {ok, nick, recovery}
//   POST delete   {key} 또는 비밀번호 없는 구글 회원은 {confirm: 닉네임}
// ── 공통 도구 (개발용 소스 tools/fn/lib/community.js 에서 붙임) ──
// 한탕 회원·찜·후기·게시판 — Cloudflare Pages Functions 공통 도구
// 데이터베이스: Cloudflare D1, 바인딩 이름 HANTANG_DB (Pages 프로젝트 → 설정 → 바인딩 → D1 데이터베이스)
// 표는 처음 요청 때 저절로 만든다 (CREATE TABLE IF NOT EXISTS). 바인딩이 없으면 모든 API 가 503 not_configured 를 돌려준다.
//
// 비밀번호: 브라우저가 PBKDF2-SHA256(비밀번호, 'hantang|' + 소문자 닉네임, 120,000회)로 늘린 값(key)만 보낸다.
// 서버는 key 에 사용자별 무작위 소금(salt)을 붙여 SHA-256 으로 한 번 더 감싸 저장한다 → 무료 요금제 CPU 한도(10ms) 안에서 동작.
// 세션: 무작위 토큰을 HttpOnly 쿠키(ht_s)로, 토큰의 SHA-256 만 DB 에 둔다. ht_in=1 은 화면이 로그인 여부만 아는 표시 쿠키(비밀 아님).
// 연락처·이메일은 받지 않는다. 접속 IP 는 횟수 제한 키로만 잠깐(최대 하루) 쓰고 저장하지 않는다.

const HC_FOLDERS = { en: '', ja: 'ja/', 'zh-Hant': 'zh-hant/', 'zh-Hans': 'zh-hans/', vi: 'vi/', th: 'th/', ru: 'ru/', ko: 'ko/' };
const HC_LANGS = Object.keys(HC_FOLDERS);
const HC_CATS = ['free', 'qna', 'tips'];

const HC_SCHEMA = [
  `CREATE TABLE IF NOT EXISTS users (id INTEGER PRIMARY KEY, nick TEXT NOT NULL UNIQUE COLLATE NOCASE, key_hash TEXT NOT NULL, salt TEXT NOT NULL, rec_hash TEXT NOT NULL, lang TEXT, created INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'ok')`,
  `CREATE TABLE IF NOT EXISTS sessions (token_hash TEXT PRIMARY KEY, user_id INTEGER NOT NULL, created INTEGER NOT NULL, expires INTEGER NOT NULL)`,
  `CREATE INDEX IF NOT EXISTS sessions_user ON sessions(user_id)`,
  `CREATE TABLE IF NOT EXISTS saved (user_id INTEGER NOT NULL, place TEXT NOT NULL, name TEXT, url TEXT, sub TEXT, at INTEGER, PRIMARY KEY (user_id, place))`,
  `CREATE TABLE IF NOT EXISTS comments (id INTEGER PRIMARY KEY, target TEXT NOT NULL, user_id INTEGER NOT NULL, anon INTEGER NOT NULL DEFAULT 0, body TEXT NOT NULL, rating INTEGER, lang TEXT, created INTEGER NOT NULL, status TEXT NOT NULL DEFAULT 'ok', reports INTEGER NOT NULL DEFAULT 0, tname TEXT, turl TEXT)`,
  `CREATE INDEX IF NOT EXISTS comments_target ON comments(target, id)`,
  `CREATE INDEX IF NOT EXISTS comments_user ON comments(user_id, id)`,
  `CREATE TABLE IF NOT EXISTS posts (id INTEGER PRIMARY KEY, cat TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL, user_id INTEGER NOT NULL, anon INTEGER NOT NULL DEFAULT 0, lang TEXT, created INTEGER NOT NULL, updated INTEGER, status TEXT NOT NULL DEFAULT 'ok', reports INTEGER NOT NULL DEFAULT 0, likes INTEGER NOT NULL DEFAULT 0, ncomments INTEGER NOT NULL DEFAULT 0)`,
  `CREATE INDEX IF NOT EXISTS posts_list ON posts(status, id)`,
  `CREATE INDEX IF NOT EXISTS posts_user ON posts(user_id, id)`,
  `CREATE TABLE IF NOT EXISTS likes (post_id INTEGER NOT NULL, user_id INTEGER NOT NULL, PRIMARY KEY (post_id, user_id))`,
  `CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY, kind TEXT NOT NULL, item_id INTEGER NOT NULL, user_id INTEGER NOT NULL, reason TEXT, created INTEGER NOT NULL, UNIQUE (kind, item_id, user_id))`,
  `CREATE TABLE IF NOT EXISTS hits (k TEXT PRIMARY KEY, n INTEGER NOT NULL, exp INTEGER NOT NULL)`,
  // 회원 등급·점수·뱃지 (2026-12)
  `CREATE TABLE IF NOT EXISTS profiles (user_id INTEGER PRIMARY KEY, pts INTEGER NOT NULL DEFAULT 0, lv INTEGER NOT NULL DEFAULT 1, streak INTEGER NOT NULL DEFAULT 0, best INTEGER NOT NULL DEFAULT 0, last_day TEXT,
    n_post INTEGER NOT NULL DEFAULT 0, n_comment INTEGER NOT NULL DEFAULT 0, n_review INTEGER NOT NULL DEFAULT 0, n_saved INTEGER NOT NULL DEFAULT 0, n_liked INTEGER NOT NULL DEFAULT 0, n_qa INTEGER NOT NULL DEFAULT 0,
    regions TEXT NOT NULL DEFAULT '', langs TEXT NOT NULL DEFAULT '', badges TEXT NOT NULL DEFAULT '', hide_rank INTEGER NOT NULL DEFAULT 0)`,
  `CREATE INDEX IF NOT EXISTS profiles_pts ON profiles(pts)`,
  `CREATE TABLE IF NOT EXISTS points (id INTEGER PRIMARY KEY, user_id INTEGER NOT NULL, kind TEXT NOT NULL, ref TEXT NOT NULL, pts INTEGER NOT NULL, day TEXT NOT NULL, created INTEGER NOT NULL, note TEXT, UNIQUE (user_id, kind, ref))`,
  `CREATE INDEX IF NOT EXISTS points_user ON points(user_id, id)`,
  `CREATE INDEX IF NOT EXISTS points_day ON points(day)`,
  // 구글 로그인: 구글 계정 번호(sub)는 SHA-256 으로만 둔다. 이메일·이름은 받지 않는다.
  `CREATE TABLE IF NOT EXISTS idents (provider TEXT NOT NULL, sub_hash TEXT NOT NULL, user_id INTEGER NOT NULL, created INTEGER NOT NULL, PRIMARY KEY (provider, sub_hash))`,
  `CREATE INDEX IF NOT EXISTS idents_user ON idents(user_id)`,
  // 관리자 회원 관리 (2026-12): 회원별 관리자 메모·정지 기간, 가입 설정, 관리 기록
  `CREATE TABLE IF NOT EXISTS user_admin (user_id INTEGER PRIMARY KEY, note TEXT, ban_reason TEXT, ban_until INTEGER, updated INTEGER, by TEXT)`,
  `CREATE TABLE IF NOT EXISTS settings (k TEXT PRIMARY KEY, v TEXT NOT NULL, updated INTEGER, by TEXT)`,
  `CREATE TABLE IF NOT EXISTS admin_log (id INTEGER PRIMARY KEY, at INTEGER NOT NULL, who TEXT, action TEXT NOT NULL, kind TEXT, target INTEGER, label TEXT, detail TEXT)`,
  `CREATE INDEX IF NOT EXISTS admin_log_target ON admin_log(kind, target, id)`,
];
let hcReady = false;

async function hcDb(env) {
  const d = env.HANTANG_DB;
  if (!d) return null;
  if (!hcReady) {
    await d.batch(HC_SCHEMA.map((s) => d.prepare(s)));
    // 2026-12-04: 로그인 아이디(login_id)를 닉네임과 분리. 기존 회원은 지금 닉네임을 그대로 아이디로 옮긴다
    // (비밀번호는 브라우저에서 '아이디 소문자'로 늘리므로, 아이디 = 예전 닉네임이면 예전 비밀번호가 그대로 맞는다).
    for (const m of ['ALTER TABLE users ADD COLUMN login_id TEXT COLLATE NOCASE', 'ALTER TABLE users ADD COLUMN nick_at INTEGER']) {
      try { await d.prepare(m).run(); } catch (e) { /* 이미 있음 */ }
    }
    await d.batch([
      d.prepare('CREATE UNIQUE INDEX IF NOT EXISTS users_login ON users(login_id)'),
      d.prepare("UPDATE OR IGNORE users SET login_id = nick WHERE login_id IS NULL AND key_hash != '' AND status != 'deleted'"),
    ]);
    hcReady = true;
  }
  return d;
}

function out(data, status = 200, headers = {}) {
  const h = new Headers({ 'content-type': 'application/json; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex' });
  for (const [k, v] of Object.entries(headers)) {
    if (Array.isArray(v)) v.forEach((x) => h.append(k, x)); else h.set(k, v);
  }
  return new Response(JSON.stringify(data), { status, headers: h });
}
const notReady = () => out({ ok: false, error: 'not_configured' }, 503);
const nowSec = () => Math.floor(Date.now() / 1000);

async function sha(s) {
  const b = await crypto.subtle.digest('SHA-256', new TextEncoder().encode(s));
  return Array.from(new Uint8Array(b), (x) => x.toString(16).padStart(2, '0')).join('');
}
function randHex(n) { return Array.from(crypto.getRandomValues(new Uint8Array(n)), (x) => x.toString(16).padStart(2, '0')).join(''); }
function sameKey(a, b) {   // 길이가 같을 때 끝까지 비교 (시간 차이로 맞춰 보기 어렵게)
  if (typeof a !== 'string' || typeof b !== 'string' || a.length !== b.length) return false;
  let r = 0; for (let i = 0; i < a.length; i++) r |= a.charCodeAt(i) ^ b.charCodeAt(i);
  return r === 0;
}
// 복구 코드: 헷갈리는 글자(0 O 1 I L) 없이 16자, 4자씩
const REC_ABC = 'ABCDEFGHJKMNPQRSTUVWXYZ23456789';
function newRecovery() {
  const r = crypto.getRandomValues(new Uint8Array(16));
  const s = Array.from(r, (x) => REC_ABC[x % REC_ABC.length]).join('');
  return s.match(/.{4}/g).join('-');
}
const normRec = (c) => String(c || '').toUpperCase().replace(/[^A-Z0-9]/g, '');

function clientIp(request) { return request.headers.get('CF-Connecting-IP') || request.headers.get('x-real-ip') || '0'; }

// 다른 사이트에서 보낸 요청 막기 (쿠키 로그인 보호)
function sameOrigin(request) {
  const o = request.headers.get('Origin');
  if (!o) return true;
  try { return new URL(o).host === new URL(request.url).host; } catch (e) { return false; }
}

// 횟수 제한: k 를 window 초 동안 limit 번까지
async function hit(d, k, limit, windowSec) {
  const t = nowSec();
  const r = await d.prepare(`INSERT INTO hits (k, n, exp) VALUES (?1, 1, ?2)
    ON CONFLICT(k) DO UPDATE SET n = CASE WHEN hits.exp < ?3 THEN 1 ELSE hits.n + 1 END, exp = CASE WHEN hits.exp < ?3 THEN ?2 ELSE hits.exp END
    RETURNING n`).bind(k, t + windowSec, t).first();
  if (Math.random() < 0.02) await d.prepare('DELETE FROM hits WHERE exp < ?').bind(t).run();
  return !r || r.n <= limit;
}

const RESERVED = /admin|hantang|한탕|운영자|관리자|manager|moderator|official|anonymous|익명|匿名|ẩn danh|ไม่ระบุชื่อ|аноним|deleted|system/i;
// 로그인 아이디: 영문 소문자로 시작, 소문자·숫자·_.- 4~20자. 다른 회원에게는 보이지 않는다.
function idOk(n) {
  return typeof n === 'string' && /^[a-z0-9][a-z0-9._-]{3,19}$/.test(n) && !RESERVED.test(n);
}
const normId = (v) => String(v || '').normalize('NFC').trim().toLowerCase().slice(0, 40);
function nickOk(n) {
  return typeof n === 'string' && /^[\p{L}\p{M}\p{N}_.\-]{2,20}$/u.test(n) && !RESERVED.test(n);
}
function cleanText(v, max) {
  return String(v == null ? '' : v).replace(/\r\n?/g, '\n').replace(/[\u0000-\u0008\u000B\u000C\u000E-\u001F\u007F​-‏‪-‮⁦-⁩]/g, '')
    .replace(/\n{4,}/g, '\n\n\n').trim().slice(0, max);
}
const linkCount = (s) => (String(s).match(/https?:\/\/|www\./gi) || []).length;
const langOk = (l) => (HC_LANGS.includes(l) ? l : 'en');

const COOKIE = (name, value, maxAge, httpOnly) => `${name}=${value}; Path=/; Max-Age=${maxAge}; Secure; SameSite=Lax${httpOnly ? '; HttpOnly' : ''}`;
async function startSession(d, userId) {
  const token = randHex(32), t = nowSec(), life = 180 * 86400;
  await d.prepare('INSERT INTO sessions (token_hash, user_id, created, expires) VALUES (?, ?, ?, ?)').bind(await sha(token), userId, t, t + life).run();
  return { 'set-cookie': [COOKIE('ht_s', token, life, true), COOKIE('ht_in', '1', life, false)] };
}
function endCookies() { return { 'set-cookie': [COOKIE('ht_s', '', 0, true), COOKIE('ht_in', '', 0, false)] }; }

async function currentUser(request, d) {
  const m = /(?:^|;\s*)ht_s=([0-9a-f]{64})/.exec(request.headers.get('Cookie') || '');
  if (!m) return null;
  const row = await d.prepare(`SELECT u.id, u.nick, u.status, u.created, u.lang, s.token_hash, a.ban_until FROM sessions s JOIN users u ON u.id = s.user_id
    LEFT JOIN user_admin a ON a.user_id = u.id WHERE s.token_hash = ? AND s.expires > ?`).bind(await sha(m[1]), nowSec()).first();
  if (!row || row.status === 'deleted') return null;
  // 기간을 정한 이용 정지가 끝났으면 저절로 풀어 준다
  if (row.status === 'banned' && row.ban_until && row.ban_until <= nowSec()) {
    await d.batch([d.prepare("UPDATE users SET status = 'ok' WHERE id = ? AND status = 'banned'").bind(row.id),
      d.prepare('UPDATE user_admin SET ban_until = NULL, ban_reason = NULL WHERE user_id = ?').bind(row.id)]);
    row.status = 'ok';
  }
  return row;
}

async function readJson(request) {
  try {
    const t = await request.text();
    if (t.length > 40000) return null;
    return JSON.parse(t);
  } catch (e) { return null; }
}

// 선택: Cloudflare Turnstile (봇 막기). TURNSTILE_SECRET 환경 변수가 있을 때만 확인한다.
async function turnstileOk(env, token, ip) {
  if (!env.TURNSTILE_SECRET) return true;
  if (!token) return false;
  const f = new FormData(); f.append('secret', env.TURNSTILE_SECRET); f.append('response', token); f.append('remoteip', ip);
  try {
    const r = await (await fetch('https://challenges.cloudflare.com/turnstile/v0/siteverify', { method: 'POST', body: f })).json();
    return !!r.success;
  } catch (e) { return false; }
}

// 글쓴이 이름: 익명이면 이름을 보내지 않는다 (번호만)
function authorOf(row, viewer, anonNo) {
  const deleted = row.ustatus === 'deleted' || !row.nick;
  return {
    anon: !!row.anon,
    name: row.anon ? null : (deleted ? null : row.nick),
    gone: !row.anon && deleted,
    no: row.anon ? (anonNo || 0) : 0,
    mine: !!(viewer && viewer.id === row.user_id),
    lv: row.anon || deleted ? null : (row.lv || 1),
  };
}

// ── 게시글 페이지를 검색엔진이 읽을 수 있게 서버에서 채운다 (/<언어>/board/p/<번호>) ──
const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
const para = (s) => esc(s).replace(/(https?:\/\/[^\s<]+)/g, '<a href="$1" rel="nofollow ugc noopener" target="_blank">$1</a>').split(/\n{2,}/).map((p) => '<p>' + p.replace(/\n/g, '<br>') + '</p>').join('');
async function renderPost(ctx, folder) {
  const { request, env, params } = ctx;
  const id = parseInt(params.id, 10);
  const shell = await env.ASSETS.fetch(new URL('/' + folder + 'board/post/', request.url));
  if (!shell.ok) return shell;
  let page = await shell.text();
  const d = await hcDb(env);
  let post = null;
  if (d && id > 0) {
    post = await d.prepare('SELECT p.*, u.nick, u.status AS ustatus FROM posts p LEFT JOIN users u ON u.id = p.user_id WHERE p.id = ?').bind(id).first();
  }
  const base = new URL(request.url).origin + '/';
  if (!post || post.status !== 'ok') {
    return new Response(page, { status: 404, headers: { 'content-type': 'text/html; charset=utf-8', 'x-robots-tag': 'noindex' } });
  }
  const want = HC_FOLDERS[post.lang] ?? '';
  if (want !== folder) return Response.redirect(base + want + 'board/p/' + id, 301);
  // 검색엔진에는 늘 정식 주소(hantang.kr)를 알린다. 빈 틀에 이미 들어 있는 canonical 의 주소를 그대로 쓴다.
  const cm = page.match(/<link rel="canonical" href="(https?:\/\/[^/"]+)\//);
  const url = (cm ? cm[1] + '/' : base) + folder + 'board/p/' + id;
  const desc = post.body.replace(/\s+/g, ' ').slice(0, 150);
  const rows = (await d.prepare(`SELECT c.id, c.body, c.anon, c.user_id, c.created, u.nick, u.status AS ustatus FROM comments c LEFT JOIN users u ON u.id = c.user_id
    WHERE c.target = ? AND c.status = 'ok' ORDER BY c.id LIMIT 50`).bind('post:' + id).all()).results || [];
  const who = (r) => (r.anon ? '—' : esc(r.nick || '—'));
  const body = `<article class="hc-post" data-ssr="1"><h1>${esc(post.title)}</h1><div class="hc-meta"><span>${who(post)}</span> · <time datetime="${new Date(post.created * 1000).toISOString()}">${new Date(post.created * 1000).toISOString().slice(0, 10)}</time></div>`
    + `<div class="hc-body">${para(post.body)}</div></article>`
    + (rows.length ? `<ol class="hc-ssr-comments">${rows.map((r) => `<li><b>${who(r)}</b> ${para(r.body)}</li>`).join('')}</ol>` : '');
  const qa = post.cat === 'qna' && rows.length > 0;   // 답이 없는 질문은 QAPage 로 내지 않는다
  const ld = { '@context': 'https://schema.org', '@type': qa ? 'QAPage' : 'DiscussionForumPosting' };
  if (qa) {
    ld.mainEntity = { '@type': 'Question', name: post.title, text: post.body.slice(0, 2000), dateCreated: new Date(post.created * 1000).toISOString(), answerCount: rows.length,
      author: { '@type': 'Person', name: post.anon ? 'Anonymous' : (post.nick || 'Member') },
      suggestedAnswer: rows.slice(0, 10).map((r) => ({ '@type': 'Answer', text: r.body.slice(0, 1500), dateCreated: new Date(r.created * 1000).toISOString(), author: { '@type': 'Person', name: r.anon ? 'Anonymous' : (r.nick || 'Member') } })) };
  } else {
    Object.assign(ld, { headline: post.title, text: post.body.slice(0, 2000), url, datePublished: new Date(post.created * 1000).toISOString(),
      author: { '@type': 'Person', name: post.anon ? 'Anonymous' : (post.nick || 'Member') }, commentCount: rows.length,
      interactionStatistic: { '@type': 'InteractionCounter', interactionType: 'https://schema.org/LikeAction', userInteractionCount: post.likes } });
  }
  page = page
    .replace(/<title>[^<]*<\/title>/, `<title>${esc(post.title)} — HANTANG</title>`)
    .replace(/<meta name="description" content="[^"]*">/, `<meta name="description" content="${esc(desc)}">`)
    .replace(/<link rel="canonical" href="[^"]*">/, `<link rel="canonical" href="${url}">`)
    .replace(/<meta property="og:url" content="[^"]*">/, `<meta property="og:url" content="${url}">`)
    .replace(/<meta property="og:title" content="[^"]*">/, `<meta property="og:title" content="${esc(post.title)}">`)
    .replace(/<meta property="og:description" content="[^"]*">/, `<meta property="og:description" content="${esc(desc)}">`)
    .replace(/<meta name="robots" content="noindex[^"]*">/, '<meta name="robots" content="index,follow,max-image-preview:large">')
    .replace(/\n?<link rel="alternate" hreflang="[^"]*" href="[^"]*">/g, '')
    .replace('<!--HC_POST-->', body)
    .replace('<!--HC_LD-->', '<script type="application/ld+json">' + JSON.stringify(ld).replace(/</g, '\\u003c') + '</script>')
    .replace('data-post=""', `data-post="${id}"`);
  return new Response(page, { headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-cache' } });
}

// ── 회원 등급·점수·뱃지 ──
// points 표: 누가(user_id) 무엇으로(kind + ref) 몇 점을 받았는지. 같은 kind+ref 로는 한 번만 받는다.
// profiles 표: 합계 점수·등급·연속 방문·활동 수·뱃지. 글이 지워지면 그 글로 받은 점수가 빠진다(뱃지는 남는다).
// 점수표와 등급 기준은 화면(assets/hc.js 의 '점수 얻는 법')과 같아야 한다.
const KST = 9 * 3600;
const dayOf = (sec) => new Date((sec + KST) * 1000).toISOString().slice(0, 10);
const hourOf = (sec) => new Date((sec + KST) * 1000).getUTCHours();
// 10단계: 신발장 → 냉탕 → 온탕 → 열탕 → 사우나 단골 → 한증막 → 세신 고수 → 찜질방 전설 → 온천 도사 → 탕 마스터
const LV_MIN = [0, 30, 100, 250, 500, 900, 1500, 2500, 4000, 6000];
function levelOf(pts) { let l = 1; for (let i = 1; i < LV_MIN.length; i++) if (pts >= LV_MIN[i]) l = i + 1; return l; }
// kind 뒤에 _s 가 붙은 것은 짧은 글(점수 적음). 기록은 _s 를 뗀 이름으로 한다.
const PT = { join: 20, daily: 2, streak7: 10, streak30: 30, post: 10, post_s: 3, comment: 2, comment_s: 1, review: 15, review_s: 8, pioneer: 5, liked: 2, replied: 1, saved: 1 };
const PT_GROUP = { post: 'post', comment: 'comment', review: 'review', pioneer: 'review', liked: 'liked', replied: 'replied', saved: 'saved' };
const PT_CAP = { post: 40, comment: 20, review: 60, liked: 30, replied: 15, saved: 10 };   // 하루에 받을 수 있는 최대 점수
const FOUNDING_END = Date.UTC(2027, 2, 1) / 1000 - KST;   // 2027-03-01 00:00 (한국 시각) 전에 가입하면 창립 멤버
const HC_REGIONS = ['seoul', 'busan', 'incheon', 'daegu', 'daejeon', 'ulsan', 'sejong', 'gyeonggi', 'gangwon', 'chungbuk', 'chungnam', 'jeonbuk', 'jeonnam-gwangju', 'gyeongbuk', 'gyeongnam', 'jeju'];
const BADGES = ['welcome', 'founding', 'first_post', 'posts_10', 'first_comment', 'comments_50', 'first_review', 'reviews_5', 'reviews_20', 'pioneer',
  'explorer_3', 'explorer_8', 'saver_10', 'saver_50', 'liked_10', 'liked_50', 'helper_5', 'streak_3', 'streak_7', 'streak_30', 'night_owl', 'early_bird', 'polyglot'];
const listOf = (s) => (s ? String(s).split(',').filter(Boolean) : []);

function earned(p, created) {
  const b = new Set(listOf(p.badges)), add = (id, ok) => { if (ok) b.add(id); };
  add('welcome', true); add('founding', created && created < FOUNDING_END);
  add('first_post', p.n_post >= 1); add('posts_10', p.n_post >= 10);
  add('first_comment', p.n_comment >= 1); add('comments_50', p.n_comment >= 50);
  add('first_review', p.n_review >= 1); add('reviews_5', p.n_review >= 5); add('reviews_20', p.n_review >= 20);
  const rg = listOf(p.regions).length; add('explorer_3', rg >= 3); add('explorer_8', rg >= 8);
  add('saver_10', p.n_saved >= 10); add('saver_50', p.n_saved >= 50);
  add('liked_10', p.n_liked >= 10); add('liked_50', p.n_liked >= 50);
  add('helper_5', p.n_qa >= 5);
  add('streak_3', p.best >= 3); add('streak_7', p.best >= 7); add('streak_30', p.best >= 30);
  add('polyglot', listOf(p.langs).length >= 2);
  return BADGES.filter((x) => b.has(x));
}

// 회원의 profiles 줄. 없으면 만든다 — 이 기능이 생기기 전에 쓴 글·후기·댓글·찜도 한 번에 점수로 넣는다.
async function profileRow(d, uid) {
  const sel = () => d.prepare('SELECT p.*, u.created AS ucreated FROM profiles p JOIN users u ON u.id = p.user_id WHERE p.user_id = ?').bind(uid).first();
  const have = await sel();
  if (have) return have;
  const c = await d.prepare(`SELECT
      (SELECT COUNT(*) FROM posts WHERE user_id = ?1 AND status = 'ok') AS np,
      (SELECT COUNT(*) FROM comments WHERE user_id = ?1 AND status = 'ok' AND NOT (target LIKE 'place:%' AND rating IS NOT NULL)) AS nc,
      (SELECT COUNT(*) FROM comments WHERE user_id = ?1 AND status = 'ok' AND target LIKE 'place:%' AND rating IS NOT NULL) AS nr,
      (SELECT COUNT(*) FROM saved WHERE user_id = ?1) AS ns,
      (SELECT COALESCE(SUM(likes), 0) FROM posts WHERE user_id = ?1 AND status = 'ok') AS nl,
      (SELECT created FROM users WHERE id = ?1) AS created`).bind(uid).first();
  const t = nowSec(), day = dayOf(t);
  const retro = c.np * PT.post + c.nr * PT.review + c.nc * PT.comment + Math.min(c.ns, 50) * PT.saved + c.nl * PT.liked;
  const pts = PT.join + retro;
  const badges = earned({ n_post: c.np, n_comment: c.nc, n_review: c.nr, n_saved: c.ns, n_liked: c.nl, n_qa: 0, best: 0, badges: '', regions: '', langs: '' }, c.created).join(',');
  const st = [
    d.prepare('INSERT OR IGNORE INTO profiles (user_id, pts, lv, n_post, n_comment, n_review, n_saved, n_liked, badges) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)')
      .bind(uid, pts, levelOf(pts), c.np, c.nc, c.nr, c.ns, c.nl, badges),
    d.prepare('INSERT OR IGNORE INTO points (user_id, kind, ref, pts, day, created) VALUES (?, ?, ?, ?, ?, ?)').bind(uid, 'join', 'join', PT.join, day, t),
  ];
  if (retro) st.push(d.prepare('INSERT OR IGNORE INTO points (user_id, kind, ref, pts, day, created) VALUES (?, ?, ?, ?, ?, ?)').bind(uid, 'retro', 'retro', retro, day, t));
  await d.batch(st);
  const row = await sel();
  row.fresh = true;
  return row;
}

// 합계·활동 수·뱃지를 고쳐 적고, 화면에 보여 줄 변화(gain)를 돌려준다
async function bump(d, p, delta, opt, t) {
  const before = new Set(listOf(p.badges)), oldLv = p.lv;
  const q = { ...p };
  q.pts = Math.max(0, p.pts + delta);
  for (const [k, v] of Object.entries(opt.inc || {})) q[k] = Math.max(0, (p[k] || 0) + v);
  for (const [k, v] of Object.entries(opt.set || {})) q[k] = v;
  if (opt.region && HC_REGIONS.includes(opt.region)) q.regions = [...new Set([...listOf(p.regions), opt.region])].join(',');
  if (opt.lang && HC_LANGS.includes(opt.lang)) q.langs = [...new Set([...listOf(p.langs), opt.lang])].join(',');
  const extra = [];
  if (opt.badge) extra.push(opt.badge);
  if (opt.content) { const h = hourOf(t); if (h < 5) extra.push('night_owl'); else if (h < 7) extra.push('early_bird'); }
  q.badges = [...listOf(p.badges), ...extra].join(',');
  q.badges = earned(q, p.ucreated).join(',');
  q.lv = levelOf(q.pts);
  await d.prepare(`UPDATE profiles SET pts = ?, lv = ?, streak = ?, best = ?, last_day = ?, n_post = ?, n_comment = ?, n_review = ?, n_saved = ?, n_liked = ?, n_qa = ?,
      regions = ?, langs = ?, badges = ? WHERE user_id = ?`)
    .bind(q.pts, q.lv, q.streak, q.best, q.last_day, q.n_post, q.n_comment, q.n_review, q.n_saved, q.n_liked, q.n_qa, q.regions, q.langs, q.badges, p.user_id).run();
  return { pts: delta, total: q.pts, lv: q.lv, up: q.lv > oldLv, badges: listOf(q.badges).filter((x) => !before.has(x)) };
}

// 점수 주기. 이미 같은 kind+ref 로 받았으면 null.
// opt: { pts(직접 지정), inc:{n_post:1}, set:{n_saved:12}, region, lang, badge, content(글쓰기면 true → 올빼미·일찍 일어난 새 뱃지), note }
async function award(d, uid, kind, ref, opt = {}) {
  const p = await profileRow(d, uid);
  const t = nowSec(), day = dayOf(t), base = kind.replace(/_s$/, '');
  let pts = opt.pts != null ? Math.round(opt.pts) : (PT[kind] || 0);
  const g = PT_GROUP[base];
  if (g && pts > 0) {
    const ks = Object.keys(PT_GROUP).filter((k) => PT_GROUP[k] === g);
    const used = await d.prepare(`SELECT COALESCE(SUM(pts), 0) AS s FROM points WHERE user_id = ? AND day = ? AND kind IN (${ks.map(() => '?').join(',')})`).bind(uid, day, ...ks).first();
    pts = Math.max(0, Math.min(pts, PT_CAP[g] - used.s));
  }
  const r = await d.prepare('INSERT OR IGNORE INTO points (user_id, kind, ref, pts, day, created, note) VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id')
    .bind(uid, base, String(ref), pts, day, t, opt.note || null).first();
  if (!r) return null;
  return bump(d, p, pts, opt, t);
}

// 점수 거두기 (글·후기·댓글을 지웠을 때, 좋아요를 취소했을 때). dec: 줄일 활동 수 {n_post:1}
async function unaward(d, uid, kind, ref, dec = {}) {
  const r = await d.prepare('DELETE FROM points WHERE user_id = ? AND kind = ? AND ref = ? RETURNING pts').bind(uid, kind, String(ref)).first();
  if (!r) return null;
  const p = await profileRow(d, uid), inc = {};
  for (const [k, v] of Object.entries(dec)) inc[k] = -v;
  return bump(d, p, -r.pts, { inc }, nowSec());
}

// 하루 한 번 방문 점수 + 연속 방문(7일·30일마다 보너스)
async function checkin(d, uid) {
  const p = await profileRow(d, uid);
  const t = nowSec(), today = dayOf(t);
  if (p.last_day === today) return p.fresh ? { pts: p.pts, total: p.pts, lv: p.lv, up: false, badges: listOf(p.badges), join: true } : null;
  const r = await d.prepare("INSERT OR IGNORE INTO points (user_id, kind, ref, pts, day, created) VALUES (?, 'daily', ?, ?, ?, ?) RETURNING id").bind(uid, today, PT.daily, today, t).first();
  if (!r) return null;
  const streak = p.last_day === dayOf(t - 86400) ? p.streak + 1 : 1;
  let delta = PT.daily;
  const bonus = streak % 30 === 0 ? PT.streak30 : streak % 7 === 0 ? PT.streak7 : 0;
  if (bonus) {
    const b = await d.prepare("INSERT OR IGNORE INTO points (user_id, kind, ref, pts, day, created) VALUES (?, 'streak', ?, ?, ?, ?) RETURNING id").bind(uid, today, bonus, today, t).first();
    if (b) delta += bonus;
  }
  const g = await bump(d, { ...p, streak, best: Math.max(p.best, streak), last_day: today }, delta, {}, t);
  g.daily = PT.daily; g.bonus = bonus; g.streak = streak;
  if (p.fresh) { g.join = true; g.pts += p.pts; g.badges = [...new Set([...listOf(p.badges), ...g.badges])]; }
  return g;
}

// 화면에 내보낼 등급 정보
function profileOut(p, full) {
  const today = dayOf(nowSec()), alive = p.last_day === today || p.last_day === dayOf(nowSec() - 86400);
  const o = { pts: p.pts, lv: p.lv, cur: LV_MIN[p.lv - 1], next: LV_MIN[p.lv] ?? null, streak: alive ? p.streak : 0, best: p.best, badges: listOf(p.badges), nbadges: BADGES.length };
  if (full) Object.assign(o, { n: { post: p.n_post, comment: p.n_comment, review: p.n_review, saved: p.n_saved, liked: p.n_liked, qa: p.n_qa, regions: listOf(p.regions).length, langs: listOf(p.langs).length }, hide_rank: !!p.hide_rank });
  return o;
}

// 후기를 쓴 지역: 쓴 곳의 주소(/baths/<지역>/…)에서 읽고, 없으면 화면이 보낸 값(r)을 목록과 맞춰 본다
function reviewRegion(ref) {
  const m = /\/baths\/([a-z-]+)\//.exec(String((ref && ref.u) || ''));
  if (m && HC_REGIONS.includes(m[1])) return m[1];
  return ref && HC_REGIONS.includes(ref.r) ? ref.r : null;
}

// 점수용 글 길이: 한글·한자·가나는 한 글자에 뜻이 많이 담기므로 두 글자로 센다
const wlen = (s) => { s = String(s || ''); return s.length + (s.match(/[ᄀ-ᇿ぀-ヿ㐀-鿿가-힯豈-﫿]/g) || []).length; };

// ── 가입 설정 (관리자 화면 → 회원 관리 → 가입 설정) ──
//   signup_open  '1' 새 회원가입 받기 / '0' 잠시 멈춤 (구글 첫 가입도 함께 멈춘다)
//   newbie_hold  '1' 가입 24시간 안 된 회원의 글·후기·댓글은 관리자가 확인한 뒤 공개
//   nick_words   닉네임에 쓸 수 없는 낱말 (쉼표·줄바꿈으로 구분, 대소문자 구분 없음)
const SET_DEFAULT = { signup_open: '1', newbie_hold: '0', nick_words: '' };
// 바꾼 설정이 바로 적용되도록 매번 읽는다 (가입·글쓰기 때만 읽는 작은 표라 부담이 없다)
async function getSettings(d) {
  const rows = (await d.prepare('SELECT k, v FROM settings').all()).results || [];
  const o = { ...SET_DEFAULT };
  for (const r of rows) if (r.k in SET_DEFAULT) o[r.k] = r.v;
  return o;
}
function nickWords(st) { return String(st.nick_words || '').toLowerCase().split(/[\n,]+/).map((x) => x.trim()).filter(Boolean); }
async function nickBlocked(d, nick) {
  const n = String(nick || '').toLowerCase();
  return nickWords(await getSettings(d)).some((w) => n.includes(w));
}
// 관리 기록: 누가(관리자 이메일) 무엇을(action) 누구에게(kind·target) 했는지
async function adminLog(d, who, action, kind, target, label, detail) {
  try {
    await d.prepare('INSERT INTO admin_log (at, who, action, kind, target, label, detail) VALUES (?, ?, ?, ?, ?, ?, ?)')
      .bind(nowSec(), who || null, action, kind || null, target || null, label ? String(label).slice(0, 120) : null, detail ? String(detail).slice(0, 500) : null).run();
  } catch (e) { /* 기록 실패가 작업을 막지 않게 */ }
}
// 회원 탈퇴(본인·관리자 공통): 글·후기는 '탈퇴한 회원'으로 남기고 로그인 정보·찜·구글 연결·점수·관리 메모는 지운다
async function deleteUserData(d, uid) {
  await d.batch([
    d.prepare("UPDATE users SET status = 'deleted', nick = ?, login_id = NULL, key_hash = '', rec_hash = '' WHERE id = ?").bind('deleted-' + uid + '-' + randHex(3), uid),
    d.prepare('DELETE FROM sessions WHERE user_id = ?').bind(uid),
    d.prepare('DELETE FROM saved WHERE user_id = ?').bind(uid),
    d.prepare('DELETE FROM likes WHERE user_id = ?').bind(uid),
    d.prepare('DELETE FROM idents WHERE user_id = ?').bind(uid),
    d.prepare('DELETE FROM points WHERE user_id = ?').bind(uid),
    d.prepare('DELETE FROM profiles WHERE user_id = ?').bind(uid),
    d.prepare('DELETE FROM user_admin WHERE user_id = ?').bind(uid),
  ]);
}
// ── 여기부터 이 경로의 처리 ──

const KEY_RE = /^[0-9a-f]{64}$/;

// ── 구글 로그인 (Google Identity Services 의 ID 토큰을 직접 확인한다. 클라이언트 비밀 키는 쓰지 않는다) ──
// 환경 변수 GOOGLE_CLIENT_ID 가 없으면 꺼진다.
let gKeys = null, gKeysExp = 0;
async function googleKeys() {
  if (gKeys && Date.now() < gKeysExp) return gKeys;
  const r = await fetch('https://www.googleapis.com/oauth2/v3/certs');
  const j = await r.json();
  const m = /max-age=(\d+)/.exec(r.headers.get('cache-control') || '');
  gKeys = j.keys || []; gKeysExp = Date.now() + Math.min(86400, m ? +m[1] : 3600) * 1000;
  return gKeys;
}
const b64u = (s) => Uint8Array.from(atob(s.replace(/-/g, '+').replace(/_/g, '/') + '==='.slice((s.length + 3) % 4)), (c) => c.charCodeAt(0));
async function googleSub(env, cred) {
  const id = env.GOOGLE_CLIENT_ID;
  if (!id || typeof cred !== 'string' || cred.length > 4000) return null;
  const parts = cred.split('.');
  if (parts.length !== 3) return null;
  let head, pay;
  try { head = JSON.parse(new TextDecoder().decode(b64u(parts[0]))); pay = JSON.parse(new TextDecoder().decode(b64u(parts[1]))); } catch (e) { return null; }
  if (head.alg !== 'RS256') return null;
  if (pay.aud !== id || !['accounts.google.com', 'https://accounts.google.com'].includes(pay.iss) || !(pay.exp > nowSec() - 60) || !pay.sub) return null;
  let jwk = (await googleKeys()).find((k) => k.kid === head.kid);
  if (!jwk) { gKeysExp = 0; jwk = (await googleKeys()).find((k) => k.kid === head.kid); }
  if (!jwk) return null;
  const key = await crypto.subtle.importKey('jwk', jwk, { name: 'RSASSA-PKCS1-v1_5', hash: 'SHA-256' }, false, ['verify']);
  const ok = await crypto.subtle.verify('RSASSA-PKCS1-v1_5', key, b64u(parts[2]), new TextEncoder().encode(parts[0] + '.' + parts[1]));
  return ok ? String(pay.sub) : null;
}
const gHash = (sub) => sha('google|' + sub);

// 새 회원 만들기 (닉네임 가입·구글 가입 공통). key 가 없으면 비밀번호 없는 회원.
async function createUser(d, nick, key, lang, t, loginId) {
  const salt = randHex(16), rec = key ? newRecovery() : null;
  const r = await d.prepare('INSERT INTO users (nick, login_id, key_hash, salt, rec_hash, lang, created) VALUES (?, ?, ?, ?, ?, ?, ?) RETURNING id')
    .bind(nick, loginId || null, key ? await sha(salt + key) : '', salt, rec ? await sha(salt + normRec(rec)) : '', langOk(lang), t).first();
  return { id: r.id, rec };
}
// 같은 이름이 이미 있는지 (UNIQUE 오류가 어느 칸 때문인지 알려 주려고 먼저 본다)
const idTaken = async (d, id, exceptUid) => !!(await d.prepare('SELECT 1 FROM users WHERE login_id = ? AND id != ?').bind(id, exceptUid || 0).first());
const nickTaken = async (d, nick, exceptUid) => !!(await d.prepare('SELECT 1 FROM users WHERE nick = ? AND id != ?').bind(nick, exceptUid || 0).first());
const NICK_GAP = 30 * 86400;   // 닉네임은 30일에 한 번 바꿀 수 있다
const levelInfo = async (d, uid) => { const p = await profileRow(d, uid); return { lv: p.lv, pts: p.pts }; };

export async function onRequestGet({ request, env, params }) {
  const d = await hcDb(env); if (!d) return notReady();
  const p = Array.isArray(params.path) ? params.path : [];
  if (p[0] === 'nick') {
    if (!(await hit(d, 'nk:' + clientIp(request), 120, 3600))) return out({ ok: false, error: 'rate' }, 429);
    const n = String(new URL(request.url).searchParams.get('n') || '').normalize('NFC').trim();
    if (!nickOk(n) || (await nickBlocked(d, n))) return out({ ok: true, free: false, bad: true });
    const u = await d.prepare('SELECT 1 FROM users WHERE nick = ?').bind(n).first();
    return out({ ok: true, free: !u });
  }
  if (p[0] === 'id') {
    if (!(await hit(d, 'nk:' + clientIp(request), 120, 3600))) return out({ ok: false, error: 'rate' }, 429);
    const n = normId(new URL(request.url).searchParams.get('n'));
    if (!idOk(n)) return out({ ok: true, free: false, bad: true });
    return out({ ok: true, free: !(await idTaken(d, n)) });
  }
  if (p[0] !== 'me') return out({ ok: false, error: 'not_found' }, 404);
  const u = await currentUser(request, d);
  if (!u) return out({ ok: false, error: 'login' }, 401, endCookies());
  const gain = await checkin(d, u.id);
  const pr = await profileRow(d, u.id);
  const extra = await d.prepare("SELECT u.key_hash != '' AS haspw, u.login_id, u.nick_at, (SELECT COUNT(*) FROM idents WHERE user_id = ?1 AND provider = 'google') AS g FROM users u WHERE u.id = ?1").bind(u.id).first();
  const nickNext = extra.nick_at ? extra.nick_at + NICK_GAP : 0;
  return out({ ok: true, nick: u.nick, login_id: extra.login_id || null, created: u.created, status: u.status, level: { lv: pr.lv, pts: pr.pts }, google: !!extra.g, haspw: !!extra.haspw,
    nick_next: nickNext > nowSec() ? nickNext : 0, gain });
}

export async function onRequestPost({ request, env, params }) {
  const d = await hcDb(env); if (!d) return notReady();
  if (!sameOrigin(request)) return out({ ok: false, error: 'origin' }, 403);
  const p = Array.isArray(params.path) ? params.path : [];
  const b = (await readJson(request)) || {};
  const ip = clientIp(request), t = nowSec();

  if (p[0] === 'signup') {
    if (b.hp) return out({ ok: false, error: 'bad_request' }, 400);
    if (!(await hit(d, 'su:' + ip, 6, 86400))) return out({ ok: false, error: 'rate' }, 429);
    if (!(await turnstileOk(env, b.ts, ip))) return out({ ok: false, error: 'captcha' }, 400);
    if ((await getSettings(d)).signup_open === '0') return out({ ok: false, error: 'closed' }, 403);
    const nick = String(b.nick || '').normalize('NFC').trim();
    if (!nickOk(nick) || (await nickBlocked(d, nick))) return out({ ok: false, error: 'nick_bad' }, 400);
    const loginId = normId(b.id);
    if (!idOk(loginId)) return out({ ok: false, error: 'id_bad' }, 400);
    if (!KEY_RE.test(b.key || '')) return out({ ok: false, error: 'bad_request' }, 400);
    if (await idTaken(d, loginId)) return out({ ok: false, error: 'id_taken' }, 409);
    if (await nickTaken(d, nick)) return out({ ok: false, error: 'nick_taken' }, 409);
    if (b.agree !== true) return out({ ok: false, error: 'agree' }, 400);
    if (Number(b.t0) < 2500) return out({ ok: false, error: 'rate' }, 429);   // 2.5초 안에 채운 양식은 로봇으로 본다
    try {
      const u = await createUser(d, nick, b.key, b.lang, t, loginId);
      const cookies = await startSession(d, u.id);
      const gain = await checkin(d, u.id);
      return out({ ok: true, nick, recovery: u.rec, gain, level: await levelInfo(d, u.id) }, 200, cookies);
    } catch (e) {
      if (/UNIQUE/i.test(String(e && e.message))) return out({ ok: false, error: 'nick_taken' }, 409);
      throw e;
    }
  }

  if (p[0] === 'login') {
    const lid = String(b.id || b.nick || '').normalize('NFC').trim();
    if (!lid || lid.length > 40) return out({ ok: false, error: 'login' }, 401);
    if (!(await hit(d, 'li:' + ip, 30, 3600)) || !(await hit(d, 'ln:' + lid.toLowerCase(), 12, 3600))) return out({ ok: false, error: 'rate' }, 429);
    const u = await d.prepare("SELECT id, nick, key_hash, salt, status FROM users WHERE login_id = ? AND status != 'deleted'").bind(lid).first();
    if (!u || !u.key_hash || !KEY_RE.test(b.key || '') || !sameKey(await sha(u.salt + b.key), u.key_hash)) return out({ ok: false, error: 'login' }, 401);
    const cookies = await startSession(d, u.id);
    return out({ ok: true, nick: u.nick, gain: await checkin(d, u.id), level: await levelInfo(d, u.id) }, 200, cookies);
  }

  if (p[0] === 'google') {
    if (!env.GOOGLE_CLIENT_ID) return out({ ok: false, error: 'not_configured' }, 503);
    if (!(await hit(d, 'gg:' + ip, 40, 3600))) return out({ ok: false, error: 'rate' }, 429);
    const me = await currentUser(request, d);
    if (b.unlink) {
      if (!me) return out({ ok: false, error: 'login' }, 401);
      const u = await d.prepare('SELECT key_hash FROM users WHERE id = ?').bind(me.id).first();
      if (!u.key_hash) return out({ ok: false, error: 'need_pw' }, 400);   // 비밀번호가 없으면 연결을 끊을 수 없다(로그인할 방법이 없어짐)
      await d.prepare("DELETE FROM idents WHERE user_id = ? AND provider = 'google'").bind(me.id).run();
      return out({ ok: true });
    }
    const sub = await googleSub(env, b.credential);
    if (!sub) return out({ ok: false, error: 'google' }, 400);
    const h = await gHash(sub);
    const link = await d.prepare("SELECT i.user_id, u.nick, u.status FROM idents i JOIN users u ON u.id = i.user_id WHERE i.provider = 'google' AND i.sub_hash = ?").bind(h).first();
    if (b.link) {
      if (!me) return out({ ok: false, error: 'login' }, 401);
      if (link && link.user_id !== me.id && link.status !== 'deleted') return out({ ok: false, error: 'google_used' }, 409);
      await d.batch([
        d.prepare("DELETE FROM idents WHERE provider = 'google' AND (sub_hash = ? OR user_id = ?)").bind(h, me.id),
        d.prepare("INSERT INTO idents (provider, sub_hash, user_id, created) VALUES ('google', ?, ?, ?)").bind(h, me.id, t),
      ]);
      return out({ ok: true });
    }
    if (link && link.status !== 'deleted') {
      const cookies = await startSession(d, link.user_id);
      return out({ ok: true, nick: link.nick, gain: await checkin(d, link.user_id), level: await levelInfo(d, link.user_id) }, 200, cookies);
    }
    // 처음 오는 구글 계정 → 닉네임을 정해야 가입이 끝난다
    if ((await getSettings(d)).signup_open === '0') return out({ ok: false, error: 'closed' }, 403);
    const nick = String(b.nick || '').normalize('NFC').trim();
    if (!nick) return out({ ok: false, error: 'need_nick' });
    if (!nickOk(nick) || (await nickBlocked(d, nick))) return out({ ok: false, error: 'nick_bad' }, 400);
    if (b.agree !== true) return out({ ok: false, error: 'agree' }, 400);
    if (!(await hit(d, 'su:' + ip, 6, 86400))) return out({ ok: false, error: 'rate' }, 429);
    try {
      const u = await createUser(d, nick, null, b.lang, t);
      await d.batch([
        d.prepare("DELETE FROM idents WHERE provider = 'google' AND sub_hash = ?").bind(h),
        d.prepare("INSERT INTO idents (provider, sub_hash, user_id, created) VALUES ('google', ?, ?, ?)").bind(h, u.id, t),
      ]);
      const cookies = await startSession(d, u.id);
      return out({ ok: true, nick, created: true, gain: await checkin(d, u.id), level: await levelInfo(d, u.id) }, 200, cookies);
    } catch (e) {
      if (/UNIQUE/i.test(String(e && e.message))) return out({ ok: false, error: 'nick_taken' }, 409);
      throw e;
    }
  }

  if (p[0] === 'logout') {
    const m = /(?:^|;\s*)ht_s=([0-9a-f]{64})/.exec(request.headers.get('Cookie') || '');
    if (m) await d.prepare('DELETE FROM sessions WHERE token_hash = ?').bind(await sha(m[1])).run();
    return out({ ok: true }, 200, endCookies());
  }

  if (p[0] === 'recover') {
    if (!(await hit(d, 'rc:' + ip, 10, 3600))) return out({ ok: false, error: 'rate' }, 429);
    const lid = String(b.id || b.nick || '').normalize('NFC').trim().slice(0, 40);
    const u = await d.prepare("SELECT id, nick, salt, rec_hash FROM users WHERE login_id = ? AND status != 'deleted'").bind(lid).first();
    if (!u || !u.rec_hash || !KEY_RE.test(b.newkey || '') || !sameKey(await sha(u.salt + normRec(b.code)), u.rec_hash)) return out({ ok: false, error: 'code' }, 400);
    const rec = newRecovery();
    await d.batch([
      d.prepare('UPDATE users SET key_hash = ?, rec_hash = ? WHERE id = ?').bind(await sha(u.salt + b.newkey), await sha(u.salt + normRec(rec)), u.id),
      d.prepare('DELETE FROM sessions WHERE user_id = ?').bind(u.id),
    ]);
    return out({ ok: true, nick: u.nick, recovery: rec }, 200, await startSession(d, u.id));
  }

  // 아래는 로그인한 사람만
  const me = await currentUser(request, d);
  if (!me) return out({ ok: false, error: 'login' }, 401, endCookies());
  const full = await d.prepare('SELECT key_hash, salt, login_id, nick_at FROM users WHERE id = ?').bind(me.id).first();
  if (!(await hit(d, 'pw:' + me.id, 10, 3600))) return out({ ok: false, error: 'rate' }, 429);
  const nopw = !full.key_hash;
  const okKey = !nopw && KEY_RE.test(b.key || '') && sameKey(await sha(full.salt + b.key), full.key_hash);

  if (p[0] === 'password') {
    if (!KEY_RE.test(b.newkey || '')) return out({ ok: false, error: 'bad_request' }, 400);
    if (nopw) {   // 구글로만 가입한 회원이 로그인 아이디와 비밀번호를 처음 정한다 → 복구 코드도 새로 준다
      const loginId = full.login_id || normId(b.id);
      if (!full.login_id) {
        if (!idOk(loginId)) return out({ ok: false, error: 'id_bad' }, 400);
        if (await idTaken(d, loginId, me.id)) return out({ ok: false, error: 'id_taken' }, 409);
      }
      const rec = newRecovery();
      await d.prepare('UPDATE users SET login_id = ?, key_hash = ?, rec_hash = ? WHERE id = ?').bind(loginId, await sha(full.salt + b.newkey), await sha(full.salt + normRec(rec)), me.id).run();
      return out({ ok: true, recovery: rec, login_id: loginId });
    }
    if (!okKey) return out({ ok: false, error: 'login' }, 401);
    await d.batch([
      d.prepare('UPDATE users SET key_hash = ? WHERE id = ?').bind(await sha(full.salt + b.newkey), me.id),
      d.prepare('DELETE FROM sessions WHERE user_id = ? AND token_hash != ?').bind(me.id, me.token_hash),
    ]);
    return out({ ok: true });
  }

  if (p[0] === 'rename') {
    const nick = String(b.nick || '').normalize('NFC').trim();
    if (nick === me.nick) return out({ ok: true, nick });
    if (full.nick_at && full.nick_at + NICK_GAP > nowSec()) return out({ ok: false, error: 'nick_wait', next: full.nick_at + NICK_GAP }, 429);
    if (!nickOk(nick) || (await nickBlocked(d, nick))) return out({ ok: false, error: 'nick_bad' }, 400);
    if (await nickTaken(d, nick, me.id)) return out({ ok: false, error: 'nick_taken' }, 409);
    await d.prepare('UPDATE users SET nick = ?, nick_at = ? WHERE id = ?').bind(nick, nowSec(), me.id).run();
    return out({ ok: true, nick });
  }

  if (p[0] === 'delete') {
    if (nopw ? String(b.confirm || '').normalize('NFC').trim().toLowerCase() !== me.nick.toLowerCase() : !okKey) return out({ ok: false, error: 'login' }, 401);
    await deleteUserData(d, me.id);   // 글·후기는 '탈퇴한 회원'으로 남기고 로그인 정보·찜·구글 연결·점수 기록은 지운다
    return out({ ok: true }, 200, endCookies());
  }

  return out({ ok: false, error: 'not_found' }, 404);
}
