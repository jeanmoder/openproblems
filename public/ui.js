// openproblems — shared pieces of the page: element builder, API, formatting, and the rows everything is made of.
// No framework. Everything shown comes from /api; nothing is invented client-side.
import { splitMath } from './tex.js';
export const EXPECTS = 9;                                             // the API version this page was written against
export const BASE = new URL(document.baseURI).pathname;               // '/' or '/prefix/'
export const $ = (s, r = document) => r.querySelector(s);
// a sign-in that leaves for Google or ORCID and comes back is finished only by the browser that began it. the page makes a secret, keeps it for
// the round trip, and sends its hash ahead; to finish it shows the secret (lib/accounts.mjs: sameBrowser)
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, '0')).join('');
export async function startBound(what) {
  const made = hex(crypto.getRandomValues(new Uint8Array(32)));
  try { sessionStorage.setItem('op.bind.' + what, made); } catch { /* a private window */ }
  store.set('op.bind.' + what, made);                 // kept in both: some browsers give a tab that comes back from another site a new session store
  return hex(await crypto.subtle.digest('SHA-256', new TextEncoder().encode(made)));
}
export function shownBound(what) {
  let made = null;
  try { made = sessionStorage.getItem('op.bind.' + what); sessionStorage.removeItem('op.bind.' + what); } catch { /* a private window */ }
  made ||= store.get('op.bind.' + what); store.set('op.bind.' + what, null);
  return made || '';
}
const store = { get: (k) => { try { return localStorage.getItem(k); } catch { return null; } }, set: (k, v) => { try { v == null ? localStorage.removeItem(k) : localStorage.setItem(k, v); } catch { /* private window */ } } };
export const cid = store.get('op.cid') || (() => { const v = [...crypto.getRandomValues(new Uint8Array(16))].map((b) => b.toString(16).padStart(2, '0')).join(''); store.set('op.cid', v); return v; })();
const pushed = new Set(JSON.parse(store.get('op.pushed') || '[]'));
export const session = { token: store.get('op.token'), user: null, listeners: [] };
export const setSession = (token, user) => { session.token = token || null; session.user = user || null; store.set('op.token', token || null); session.listeners.forEach((f) => f()); };

// ---- mathematics. a text that carries TeX is shown typeset: $x^2$ and \( … \) within a line, $$ … $$ and \[ … \] set apart (tex.js finds
// it and tells it from money). the typesetting is KaTeX, served from this site's own files and fetched only when a page first shows some.
// until it has come, and whenever a formula is not valid TeX, the formula stands as it was written ----
let texReady = null;
const loadTex = () => (texReady ||= new Promise((ok) => {
  document.head.append(h('link', { rel: 'stylesheet', href: 'vendor/katex/katex.min.css' }));
  const s = h('script', { src: 'vendor/katex/katex.min.js' });
  s.onload = () => { document.head.append(h('script', { src: 'vendor/katex/copy-tex.min.js' })); ok(window.katex || null); };      // copying a formula copies its TeX
  s.onerror = () => ok(null);
  document.head.append(s);
}));
const setMath = (p) => {
  const src = p.display ? `$$${p.math}$$` : `$${p.math}$`, el = h('span', { class: p.display ? 'tex display' : 'tex', 'data-tex': src }, src);
  loadTex().then((katex) => {
    if (!katex) return;
    try { const box = document.createElement('span'); katex.render(p.math, box, { displayMode: p.display, throwOnError: true, trust: false, strict: 'ignore', maxExpand: 300, maxSize: 12 }); el.replaceChildren(...box.childNodes); el.title = p.math; }
    catch { /* not TeX that can be set: it stays as written */ }
  });
  return el;
};
// a text with its mathematics typeset: a string when it has none, else its pieces in order
export function math(text) {
  const parts = splitMath(text);
  return parts.some((p) => p.math !== undefined) ? parts.map((p) => (p.math === undefined ? p.text : setMath(p))) : text == null ? '' : String(text);
}
// the same, cut to about n characters for a line in a list. a formula is never cut in two: one that does not fit is left out whole
export function cut(text, n) {
  const s = String(text ?? '');
  if (s.length <= n) return math(s);
  const out = []; let used = 0;
  for (const p of splitMath(s)) {
    const len = p.math === undefined ? p.text.length : p.math.length + 2;
    if (used + len <= n) { out.push(p.math === undefined ? p.text : setMath(p)); used += len; continue; }
    if (p.math === undefined) out.push(p.text.slice(0, Math.max(0, n - used - 1)));
    break;
  }
  return [...out, '…'];
}
// an element's words with each formula as it was written, for where only plain text can go (the title of the tab)
export const plain = (el) => { if (!el) return ''; const c = el.cloneNode(true); c.querySelectorAll('.tex').forEach((x) => x.replaceWith(x.dataset.tex || '')); return c.textContent; };
export function h(tag, attrs, ...kids) {
  const el = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs || {})) {
    if (v == null || v === false) continue;
    if (k === 'class') el.className = v; else if (k.startsWith('on')) el.addEventListener(k.slice(2), v); else if (k === 'style') el.style.cssText = v; else el.setAttribute(k, v === true ? '' : v);
  }
  for (const kid of kids.flat(Infinity)) if (kid != null && kid !== false) el.append(kid.nodeType ? kid : String(kid));
  return el;
}
// the wall: a visitor who is not signed in sees a few problems a day. an answer that was cut, or refused, for that reason says so, and the
// shell shows the box that says to sign in (app.js). `left` is how many more this visitor can open, `hidden` how many this page left out
export const wall = { on: false, free: 0, left: 0, hidden: 0, refused: false, listeners: [] };
export const clearWall = () => { Object.assign(wall, { on: false, hidden: 0, refused: false }); wall.listeners.forEach((f) => f()); };
const sawWall = (w, refused) => { Object.assign(wall, { on: true, free: w.free || 0, left: w.left || 0, hidden: wall.hidden + (w.hidden || 0), refused: wall.refused || refused }); wall.listeners.forEach((f) => f()); };
export const stale = { is: false, listeners: [] };
// where the wall cut a list, in place of the rows it kept back or of the words "nothing here": the one thing to do about it
export const signInToView = (n, some) => h('p', { class: 'walled' }, h('a', { class: 'btn-y', href: 'account', onclick: keepPlace }, 'sign in to view'),
  n ? h('span', { class: 'muted' }, ` ${full(n)}${some ? ' more' : ''} here`) : null);
// what a page says where a list has no rows: that there are none, or, when the wall kept them back, to sign in
export const none = (rows, text) => (rows?.wall ? signInToView(rows.wall, false) : empty(text));
// where a visitor was when they were sent to sign in, so that they land there again once they have
export const keepPlace = () => { try { sessionStorage.setItem('op.after', location.pathname.slice(BASE.length) + location.search + location.hash); } catch { /* a private window */ } };
export const takePlace = (peek) => { try { const p = sessionStorage.getItem('op.after'); if (!peek) sessionStorage.removeItem('op.after'); return p && !/^(account|welcome)\b/.test(p) && !/^[a-z]+:|^\/\//i.test(p) ? p : null; } catch { return null; } };
export async function api(path, opts = {}) {
  const r = await fetch(BASE + 'api/' + path + (path.includes('?') ? '&' : '?') + 'cid=' + cid, { ...opts, headers: { ...(opts.headers || {}), ...(session.token ? { Authorization: 'Bearer ' + session.token } : {}) } });
  const j = await r.json().catch(() => ({}));
  if (+r.headers.get('x-version') > EXPECTS && !stale.is) { stale.is = true; stale.listeners.forEach((f) => f()); }      // the site was updated since this page was opened
  if (j.wall) {
    for (const [k, n] of Object.entries(j.wall.cut || {})) if (Array.isArray(j[k])) j[k].wall = n;      // each list the wall cut carries how many rows it lost
    sawWall(j.wall, !r.ok);
  }
  if (!r.ok) throw Object.assign(new Error(j.error || 'something went wrong'), { status: r.status, wall: !!j.wall });
  return j;
}
export const post = (path, data) => api(path, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({ ...data, cid }) });

// ---- formatting ----
export const full = (n) => (n == null ? '–' : Number(n).toLocaleString('en-US'));
export const short = (n) => (n == null ? '–' : n >= 1e9 ? (n / 1e9).toFixed(1) + 'B' : n >= 1e6 ? (n / 1e6).toFixed(1) + 'M' : n >= 1e4 ? Math.round(n / 1e3) + 'k' : full(Math.round(n)));
export const usd = (x) => (x == null || !(x > 0) ? '–' : '$' + (x >= 1e12 ? (x / 1e12).toFixed(2) + 'tn' : x >= 1e9 ? (x / 1e9).toFixed(1) + 'bn' : x >= 1e6 ? (x / 1e6).toFixed(1) + 'M' : x >= 1e3 ? Math.round(x / 1e3) + 'k' : Math.round(x)));
export const times = (x) => (x == null ? '' : '×' + (x >= 10 ? Math.round(x) : Number(x).toFixed(1)));
const regions = new Intl.DisplayNames(['en'], { type: 'region' });
export const country = (c) => { try { return c && c.length === 2 ? regions.of(c) : c || ''; } catch { return c; } };
export const when = (ms) => new Date(ms).toISOString().slice(0, 10);
export const money = (n) => '$' + Number(n || 0).toLocaleString('en-US');          // an exact amount; `usd` above rounds large totals
// ---- the platform's own words, in one place ----
export const platform = { money_mode: 'demo' };                                    // filled from /api/meta when the page loads
export const BOUNTY_KIND = { fund: 'fund bounty', commission: 'commissioned case' };
export const BOUNTY_NOTE = { fund: 'a gift to the fund: a panel the fund appoints judges the result, and the money is not returned to whoever gave it', commission: 'a purchase: the buyer accepts or returns the result, and money for work that is not accepted goes back to the buyer',
  pledge: 'a promise to give to the fund: nothing is paid now. if a panel the fund appoints accepts a result, the pledge is called and you pay then; if nobody wins, you owe nothing' };
export const PLEDGE_NOTE = { standing: 'promised', called: 'called: due now', honoured: 'honoured', lapsed: 'called and not paid: lapsed', disputed: 'disputed', released: 'released: nobody won', withdrawn: 'withdrawn' };
// what stands behind a bounty, in words: money paid in, and money promised
export const bountyMoney = (b) => { const word = platform.money_mode === 'promise' ? 'promised' : 'pledged'; return b.pledged > 0 ? (b.amount > 0 ? `${money(b.amount)} + ${money(b.pledged)} ${word}` : `${money(b.pledged)} ${word}`) : b.amount > 0 ? money(b.amount) : 'nothing paid in'; };
export const ACCOUNT_KIND = { scholar: 'researcher', fde: 'engineer', sponsor: 'funder', agent: 'AI agent' };
// someone can be more than one of the three
export const rolesOf = (u) => (u.roles?.length ? u.roles : u.kind ? [u.kind] : []);
export const roleTags = (u) => rolesOf(u).map((k) => tag(ACCOUNT_KIND[k] || k));
export const LEVEL = ['domain', 'field', 'subfield', 'topic'], CHILD = ['fields', 'subfields', 'topics', 'microfields'];
export const growth = (d) => { const a = (d.w21 || 0) + (d.w22 || 0), b = (d.w24 || 0) + (d.w25 || 0); return a < 3 ? 'new' : times(b / a); };
export const sep = (parts, by = ' · ') => parts.filter((x) => x != null && x !== false && x !== '').flatMap((x, i) => (i ? [by, x] : [x]));

// ---- links ----
export const a = (href, ...kids) => h('a', { href }, kids);                                   // internal: relative to <base>
export const nm = (href, ...kids) => h('a', { class: 'nm', href }, kids);                      // the name cell of a row
// a line to copy out: shown whole, with a button that puts it on the clipboard
export function copyBox(text) {
  const box = h('input', { readonly: true, value: text, class: 'copy', onclick: (e) => e.target.select() }), btn = h('button', { type: 'button', class: 'btn-y' }, 'copy');
  btn.onclick = async () => { try { await navigator.clipboard.writeText(text); } catch { box.select(); try { document.execCommand('copy'); } catch { /* the line is selected: the person copies it */ } } btn.textContent = 'copied'; setTimeout(() => { btn.textContent = 'copy'; }, 1500); };
  return h('div', { class: 'copybox' }, box, btn);
}
const web = (url) => (typeof url === 'string' && /^https?:\/\//i.test(url) ? url : null);       // an address taken from outside data is linked only if it is a web address
export const ext = (url, label = '↗') => web(url) && h('a', { class: 'ext', href: url, target: '_blank', rel: 'noopener', title: url }, label);
export const kwHref = (slug) => 'k/' + encodeURIComponent(slug);
export const targetHref = (t) => { const i = t.indexOf(':'), k = t.slice(0, i), r = t.slice(i + 1); return ({ node: 'n/', keyword: 'k/', source: 'j/', institution: 'u/', author: 'p/', funder: 'funder/', problem: 'q/', ask: 'work/problem/' }[k] || 'work') + (k === 'keyword' ? encodeURIComponent(r) : r); };
export const crumbBar = (crumbs, tail) => h('div', { class: 'crumbs' }, h('span', { class: 'swatch' }), sep([...(crumbs || []).map((c) => a('n/' + c.id, c.name)), tail], ' / '));
export const tint = (crumbs) => { $('#page').className = crumbs && crumbs[0] ? crumbs[0].id : ''; };

// ---- pushes: one per reader per thing ----
export function voteBtn(target, votes, mine) {
  const on = mine ?? pushed.has(target), b = h('button', { class: 'vote' + (on ? ' on' : ''), title: 'upvote: say this deserves attention' }, '▲ ' + (votes || 0));
  b.onclick = async (e) => {
    e.preventDefault(); e.stopPropagation();
    try {
      const r = await post('vote', { target, on: !b.classList.contains('on') });
      b.textContent = '▲ ' + r.votes; b.classList.toggle('on', r.mine);
      r.mine ? pushed.add(target) : pushed.delete(target); store.set('op.pushed', JSON.stringify([...pushed].slice(-2000)));
    } catch (err) { b.title = err.message; }
  };
  return b;
}

// ---- rows ----
export const row = (...cells) => h('li', { class: 'row' }, cells);
export const head = (name, number) => h('li', { class: 'row head' }, h('span', { class: 'nm' }, name), h('span', { class: 'num' }, number));
export const empty = (text) => h('div', { class: 'empty' }, text);
export const tag = (text, cls = '') => text && h('span', { class: 'k ' + cls }, text);
export const proto = (demo) => (demo ? tag('prototype: no money moved', 'k-demo') : null);
export const member = (name, uid) => (uid ? a('work/member/' + uid, name) : name || '');
// what has been checked about an account, as small labels
export const checked = (u) => [u.email_ok ? tag(u.google ? 'address confirmed by Google' : 'address confirmed', 'k-ok') : tag('address not confirmed'), u.inst_ok ? tag('at ' + u.inst_ok.name, 'k-ok') : null, u.orcid_ok ? tag('ORCID iD verified', 'k-ok') : u.orcid ? tag('ORCID iD self-declared') : null, u.reviewer ? tag('reviewer', 'k-stage') : null, u.admin ? tag('admin', 'k-stage') : null];
export const bountyLine = (b) => h('div', { class: 'prop' }, h('div', {}, tag(b.status, 'k-stage'), tag(BOUNTY_KIND[b.kind] || b.kind, 'k-' + b.kind), h('a', { class: 't', href: 'work/bounty/' + b.id }, math(b.title)), h('span', { class: 'num' }, ' · ', bountyMoney(b)), ' ', proto(b.demo)),
  h('div', { class: 'm' }, sep([b.sponsor_name && 'from ' + b.sponsor_name, b.field_name, b.label && a(targetHref(b.target), cut(b.label, 90)), b.deadline && 'by ' + b.deadline])));
export const peopleLine = (people, total, label = 'on it: ') => (people?.length ? h('div', { class: 'm' }, label, sep(people.slice(0, 8).map((x) => (x.id ? a('p/' + x.id, x.name) : x.name)), ', '), (total || 0) > Math.min(people.length, 8) ? ' and others' : '') : null);
const KIND_CLASS = { 'never studied': 'k-never', unknown: 'k-unknown', 'conflicting evidence': 'k-conflict', 'missing resource': 'k-resource', 'unmet need': 'k-need', 'hard problem': 'k-hard', 'next step': 'k-next' };
// the unit of the whole site: one stated problem, with who is on it and what is behind it
export function problemCard(p, o = {}) {
  const s = p.s ?? p.sentence;
  return h('div', { class: 'prop problem' },
    h('div', { class: 'b' }, voteBtn('problem:' + p.pid, p.v || 0), ' ', p.money > 0 ? tag(money(p.money) + ' bounty', 'k-bounty') : null, tag(p.kind, KIND_CLASS[p.kind]), p.stage && p.stage !== 'stated' ? tag(p.stage, 'k-stage') : null, a('q/' + p.pid, math(s))),
    peopleLine(p.people, p.n ?? p.n_authors),
    h('div', { class: 'm' }, sep([p.usd > 0 && h('b', {}, usd(p.usd) + ' traced'), p.title && h('span', {}, '“', p.title.length > 110 ? p.title.slice(0, 108) + '…' : p.title, '”'), p.year, p.cites != null && p.cites < 10 ? `${full(p.cites)} citation${p.cites === 1 ? '' : 's'}` : p.fwci ? 'cited ' + times(p.fwci) + ' the norm' : null,
      p.n_same > 1 ? h('b', {}, `stated in ${full(p.n_same)} papers`) : null,
      p.wt && p.wt !== 'unspecified' ? p.wt : null, o.topic && p.topic_name ? a('n/t' + p.topic, p.topic_name) : null, a('q/' + p.pid + '#bounty', 'post a bounty')])),
    p.b || p.c || p.w || p.rv ? h('div', { class: 'm flags' }, sep([p.w ? `${p.w} working on it` : null, p.b ? `${p.b} open bount${p.b === 1 ? 'y' : 'ies'}` : null, p.c ? `${p.c} case${p.c === 1 ? '' : 's'} under way` : null,
      p.rv ? sep([p.rv.confirm && `${p.rv.confirm} confirm`, p.rv.wrong && `${p.rv.wrong} say wrong`, p.rv.solved && `${p.rv.solved} say solved`], ', ') : null])) : null);
}
// a problem someone submitted themselves: the same unit, with its author where a paper's authors would be
export const askCard = (q) => h('div', { class: 'prop problem' },
  h('div', { class: 'b' }, voteBtn(q.target, q.v || 0), ' ', q.money > 0 ? tag(money(q.money) + ' bounty', 'k-bounty') : null, tag('posted by a person', 'k-ask'), q.status && q.status !== 'open' ? tag(q.status, 'k-stage') : null, a('work/problem/' + q.id, math(q.statement))),
  h('div', { class: 'm' }, sep([['by ', member(q.by_name, q.by_uid)], q.field_name, q.w ? `${q.w} working on it` : null, q.b ? `${q.b} open bount${q.b === 1 ? 'y' : 'ies'}` : null, q.c ? `${q.c} case${q.c === 1 ? '' : 's'} under way` : null, when(q.created), q.status === 'open' || !q.status ? a('work/problem/' + q.id + '#bounty', 'post a bounty') : null])));
export const paperLine = (g) => h('div', { class: 'm' }, h('a', { href: 'https://openalex.org/W' + g.wid, target: '_blank', rel: 'noopener' }, math(g.title)), ' · ',
  sep([g.author_name ? [g.author ? a('p/' + g.author, g.author_name) : g.author_name, g.n_authors > 1 ? ' et al.' : ''] : null, g.type === 'preprint' ? 'preprint' : null, g.source_name, g.year, g.cites != null && full(g.cites) + ' citations', g.fwci ? 'cited ' + times(g.fwci) + ' the norm' : null]));
export const journalRow = (s) => row(nm('j/' + s.id, s.name), h('span', { class: 'sub' }, [s.type !== 'journal' && s.type, s.publisher, country(s.country), s.is_oa ? 'open access' : null].filter(Boolean).join(' · ')),
  h('span', { class: 'num' }, s.n != null ? short(s.n) : 'h ' + full(s.h)), ext(s.homepage));
export const uniRow = (i) => row(nm('u/' + i.id, i.name), h('span', { class: 'sub' }, [i.city, country(i.country), i.type].filter(Boolean).join(' · ')), h('span', { class: 'num' }, i.n != null ? short(i.n) : 'h ' + full(i.h)), ext(i.homepage));
export const personRow = (p) => row(nm('p/' + p.id, p.name), h('span', { class: 'sub' }, [p.inst_name, p.topic_name].filter(Boolean).join(' · ')), h('span', { class: 'num' }, p.n != null ? short(p.n) : 'h ' + full(p.h)), ext(p.homepage));
export const activeRow = (p) => h('div', { class: 'prop' },
  h('div', {}, h('a', { class: 't', href: 'p/' + p.id }, p.name), sep([p.inst_name && (p.inst ? a('u/' + p.inst, p.inst_name) : p.inst_name), country(p.country)], ', ').length ? [' · ', sep([p.inst_name && (p.inst ? a('u/' + p.inst, p.inst_name) : p.inst_name), country(p.country)], ', ')] : null, ' ', ext(p.homepage),
    h('span', { class: 'num' }, ' · ', sep([p.stage, `${full(p.n)} papers since 2023`, p.n_prob ? `${full(p.n_prob)} open problems carry their name here` : null, p.h != null ? 'h ' + full(p.h) : null, p.mail ? 'reachable' : null]))),
  p.kws?.length ? h('div', { class: 'b' }, 'working on: ', p.kws.join(' · ')) : null,
  (p.titles || (p.title ? [p.title] : [])).slice(0, 3).map((t) => h('div', { class: 'm' }, '— ', t)));
export const awardRow = (w, withFunder = true) => h('div', { class: 'prop' },
  h('div', {}, web(w.url) ? h('a', { class: 't', href: w.url, target: '_blank', rel: 'noopener' }, w.title || 'untitled award') : h('span', { class: 't' }, w.title || 'untitled award'), w.active ? [' ', tag('running', 'k-stage')] : null),
  h('div', { class: 'm' }, sep([withFunder && w.funder_name && (w.funder ? a('funder/' + w.funder, w.funder_name) : w.funder_name), w.scheme, w.usd > 0 ? usd(w.usd) : null, w.start_date && `${w.start_date.slice(0, 7)} → ${(w.end_date || '').slice(0, 7)}${w.est ? ' (end estimated)' : ''}`, w.n > 1 ? `${full(w.n)} records` : null,
    w.pi, w.inst ? a('u/' + w.inst, w.inst_name) : w.inst_name, country(w.country), w.topic_name && a('n/t' + w.topic, w.topic_name)])));
export const callRow = (c) => row(web(c.url) ? h('a', { class: 'nm', href: c.url, target: '_blank', rel: 'noopener' }, c.title) : h('span', { class: 'nm' }, c.title), h('span', { class: 'sub' }, [c.funder, c.feed].filter(Boolean).join(' · ')), h('span', { class: 'num' }, c.closes ? 'closes ' + c.closes : c.opens ? 'opened ' + c.opens : ''));
// declared dollars by start year, as bars
export function yearBars(by, n) {
  const ys = Object.keys(by || {}).map(Number).filter((y) => y >= 2014).sort(), max = Math.max(1, ...ys.map((y) => by[y]));
  return ys.length ? h('div', { class: 'bars' }, ys.map((y) => h('div', { class: 'bar-col', title: `${y}: ${usd(by[y])}${n?.[y] ? ', ' + full(n[y]) + ' awards' : ''}` }, h('i', { style: `height:${Math.max(2, (56 * by[y]) / max).toFixed(0)}px` }), h('span', {}, "'" + String(y).slice(2))))) : null;
}

// ---- lists that page themselves, tabs, lazy sections ----
export function pager(fetchRows, render, header, emptyText = 'nothing here', list = true) {
  const ul = h(list ? 'ul' : 'div', { class: list ? 'rows' : '' }), more = h('button', { class: 'more', hidden: true }, 'more'), gate = h('div', {}), box = h('div', {}, ul, more, gate);
  let off = 0, busy = false;
  const load = async () => {
    if (busy) return; busy = true; more.textContent = '…';
    try {
      const rows = await fetchRows(off), cut = rows.wall || 0;      // rows the wall kept back from a visitor: the list says so, not that it is empty
      if (!off) ul.replaceChildren(...(rows.length ? [header].filter(Boolean) : cut ? [] : [h(list ? 'li' : 'div', { class: 'empty' }, emptyText)]));
      ul.append(...rows.map(render)); off += rows.length; more.hidden = rows.length < 50;
      if (cut) gate.replaceChildren(signInToView(cut, off > 0));
    } catch (e) { e.wall ? gate.replaceChildren(signInToView(0)) : ul.append(h(list ? 'li' : 'div', { class: 'empty' }, e.message)); }
    more.textContent = 'more'; busy = false;
  };
  more.onclick = load; load();
  return box;
}
export function lazy(promise, render) {
  const box = h('div', {}, h('div', { class: 'empty' }, '…'));
  promise.then((r) => {
    box.replaceChildren(...[render(r)].flat(Infinity).filter(Boolean));
    // a list the wall cut says to sign in, where it would have said that there is nothing
    if (r?.wall?.hidden && !r.wall.page) { const some = !!box.querySelector('.prop, .row:not(.head)'); box.querySelectorAll('.empty').forEach((x) => x.remove()); box.append(signInToView(r.wall.hidden, some)); }
  }).catch((e) => box.replaceChildren(e.wall ? signInToView(0) : empty(e.message)));
  return box;
}
export function tabs(defs, current, hrefFor) {
  const d = defs.find((x) => x.id === current) || defs[0];
  return [h('div', { class: 'tabs' }, defs.map((x) => h('a', { class: x.id === d.id ? 'on' : '', href: hrefFor(x.id) }, x.label, x.count != null ? [' ', h('span', { class: 'num' }, short(x.count))] : null))), h('div', {}, d.draw())];
}
export const query = () => new URLSearchParams(location.search);
export const go = (path, replace) => { history[replace ? 'replaceState' : 'pushState']({}, '', BASE + path); dispatchEvent(new PopStateEvent('popstate')); };
// change one query parameter of the current page and re-render it (filters, tabs)
export const setQuery = (k, v) => { const sp = query(); if (v) sp.set(k, v); else sp.delete(k); go(location.pathname.slice(BASE.length) + (sp.size ? '?' + sp : ''), true); };
export const kv = (pairs) => h('dl', { class: 'kv' }, pairs.filter(([, v]) => v != null && v !== '' && v !== false).flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v)]));

// ---- result write-ups: a small markdown reader that builds elements and never sets HTML, so a write-up cannot inject anything ----
const inline = (s) => splitMath(s).flatMap((p) => (p.math === undefined ? inlineText(p.text) : [setMath(p)]));
const inlineText = (s) => {
  const out = [], re = /(``[^`]+``|`[^`]+`)|\*\*([^*]+)\*\*|\*([^*\s][^*]*)\*|\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)|(https?:\/\/[^\s<>)\]]*[^\s<>)\].,;:'"])/g;
  let i = 0;
  for (let m; (m = re.exec(s));) {
    if (m.index > i) out.push(s.slice(i, m.index));
    if (m[1]) out.push(h('code', {}, m[1].replace(/^`+ ?| ?`+$/g, '')));
    else if (m[2]) out.push(h('b', {}, inline(m[2])));
    else if (m[3]) out.push(h('i', {}, inline(m[3])));
    else out.push(h('a', { href: m[5] || m[6], target: '_blank', rel: 'noopener' }, m[4] || m[6]));
    i = m.index + m[0].length;
  }
  if (i < s.length) out.push(s.slice(i));
  return out;
};
export function md(text) {
  const L = String(text || '').replace(/\r/g, '').split('\n'), out = [], blank = (l) => !(l || '').trim(), item = /^\s*([-*]|\d+\.)\s+/;
  const cells = (r) => r.trim().replace(/^\||\|$/g, '').split('|').map((c) => c.trim());
  for (let i = 0, m; i < L.length;) {
    const l = L[i];
    if (blank(l)) { i++; continue; }
    if (/^```/.test(l)) { const b = []; for (i++; i < L.length && !/^```/.test(L[i]); i++) b.push(L[i]); i++; out.push(h('pre', {}, b.join('\n'))); continue; }
    if (/^\s*(\$\$|\\\[)/.test(l)) {                 // a formula set apart, which may run over several lines
      const dollars = /^\s*\$\$/.test(l), b = [l], shut = () => (dollars ? (b.join('\n').match(/\$\$/g) || []).length >= 2 : b.join('\n').includes('\\]'));
      while (!shut() && i + 1 < L.length && b.length < 80) b.push(L[++i]);
      i++; out.push(h('div', { class: 'texblock' }, inline(b.join('\n')))); continue;
    }
    if (/^ {4}\S/.test(l)) { const b = []; while (i < L.length && (/^ {4}/.test(L[i]) || (blank(L[i]) && /^ {4}\S/.test(L[i + 1] || '')))) b.push(L[i++].slice(4)); out.push(h('pre', {}, b.join('\n'))); continue; }
    if ((m = /^(#{1,4})\s+(.*)$/.exec(l))) { out.push(h('h' + Math.min(5, m[1].length + 2), {}, inline(m[2]))); i++; continue; }
    if (/^\s*\|/.test(l) && /^\s*\|?[\s:|-]*-{2,}[\s:|-]*$/.test(L[i + 1] || '')) {
      const rows = []; while (i < L.length && /^\s*\|/.test(L[i])) rows.push(L[i++]);
      out.push(h('div', { class: 'scroll' }, h('table', {}, h('thead', {}, h('tr', {}, cells(rows[0]).map((c) => h('th', {}, inline(c))))), h('tbody', {}, rows.slice(2).map((r) => h('tr', {}, cells(r).map((c) => h('td', {}, inline(c)))))))));
      continue;
    }
    if (/^>/.test(l)) { const b = []; while (i < L.length && /^>/.test(L[i])) b.push(L[i++].replace(/^>\s?/, '')); out.push(h('blockquote', {}, inline(b.join(' ')))); continue; }
    if (item.test(l)) {
      const ordered = /^\s*\d/.test(l), items = [];
      while (i < L.length && item.test(L[i])) {
        let t = L[i++].replace(item, '');
        while (i < L.length && !blank(L[i]) && /^\s{2,}\S/.test(L[i]) && !item.test(L[i])) t += ' ' + L[i++].trim();
        items.push(h('li', {}, inline(t)));
        if (blank(L[i]) && item.test(L[i + 1] || '')) i++;
      }
      out.push(h(ordered ? 'ol' : 'ul', {}, items)); continue;
    }
    const b = []; while (i < L.length && !blank(L[i]) && !/^(#{1,4}\s|```|>)/.test(L[i]) && !(b.length && (item.test(L[i]) || /^\s*\|/.test(L[i])))) b.push(L[i++].trim());
    out.push(h('p', {}, inline(b.join(' '))));
  }
  return h('div', { class: 'md' }, out);
}
export const RESULT_NOTE = { solved: 'settled here', 'partly solved': 'settled in part here', 'already solved elsewhere': 'found already settled by others', 'evidence added': 'evidence added, not settled', 'not feasible here': 'tried, not feasible with public data and a small machine', 'statement not recoverable': 'the exact statement could not be recovered' };
export const resultLine = (r, link = true) => r && h('div', { class: 'prop result' },
  h('div', {}, tag('result: ' + r.status, 'k-result'), tag((r.by || 'AI agent') + ' · not reviewed by a specialist', 'k-hard'), link ? h('a', { class: 't', href: 'work/result/' + r.pid }, 'read the work →') : null),
  h('div', { class: 'b' }, r.headline), r.adds ? h('div', { class: 'm' }, h('b', {}, 'adds: '), r.adds) : null);
// a labelled checkbox, and the little editor for "who is to be paid"
export const tick = (label, attrs = {}) => { const box = h('input', { type: 'checkbox', ...attrs }); return [h('label', { class: 'tick' }, box, h('span', {}, label)), box]; };
export function payeeEditor(p) {
  const type = select([['institution', 'pay my institution'], ['individual', 'pay me in person']], p?.type || 'institution', () => {}), name = h('input', { value: p?.name || '', maxlength: 160, placeholder: 'full legal name of who is to be paid' }), country = h('input', { value: p?.country || '', maxlength: 60, placeholder: 'country' });
  return { els: h('div', { class: 'inline' }, type, name, country), value: () => (name.value.trim() ? { type: type.value, name: name.value, country: country.value } : null) };
}
export const PAYEE_NOTE = 'paid to an institution, an award is money for your research there and is booked as the institution decides; paid to you in person it is your income. bank details are never asked for on this site: whoever pays arranges that with the payee.';
export const select = (options, value, onchange, first) => h('select', { onchange: (e) => onchange(e.target.value) }, first ? h('option', { value: '' }, first) : null, options.map((o) => { const [v, l] = Array.isArray(o) ? o : [o, o]; return h('option', { value: v, selected: String(value) === String(v) }, l); }));
