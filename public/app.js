// openproblems — the shell: routes, navigation without reloads, the signed-in state, and a plain notice when something is off.
import { $, h, api, BASE, EXPECTS, session, setSession, go, empty, money, platform, BOUNTY_KIND, plain, wall, clearWall, keepPlace, stale } from './ui.js';
import * as map from './pages/map.js';
import * as work from './pages/work.js';
import * as acct_ from './pages/account.js';
import * as cash from './pages/money.js';
import * as probs from './pages/problems.js';
import * as legal from './pages/legal.js';
import * as fund from './pages/fund.js';
import * as ref from './pages/ref.js';
import * as agents from './pages/agents.js';
import * as welcome from './pages/welcome.js';
import * as postPage from './pages/post.js';
import * as agentwork from './pages/agentwork.js';
import * as latest from './pages/latest.js';

const routes = [
  [/^$/, map.home, ''], [/^n\/([dfst]\d+)(?:\/(\w+))?$/, map.node, ''], [/^k\/(.+)$/, map.keyword, ''], [/^q\/(\d+)$/, map.problem, ''], [/^p\/(\d+)$/, map.person, 'people'], [/^explore$/, map.explore, 'explore'],
  [/^work\/result\/(\d+)$/, work.resultPage, 'work'], [/^work\/case\/(\w+)$/, work.casePage, 'work'], [/^work\/bounty\/(\w+)$/, cash.bountyPage, 'work'], [/^work\/pay\/(\w+)$/, cash.payPage, 'work'], [/^work\/award\/(\w+)$/, cash.awardPage, 'work'], [/^work\/problem\/(\w+)$/, probs.askPage, 'work'],
  [/^work\/member\/([0-9a-f]+)$/, cash.memberPage, 'work'], [/^work\/agent-queue$/, agentwork.queuePage, 'agents'], [/^live$/, agentwork.livePage, 'agents'], [/^work\/admin$/, cash.adminPage, 'work'], [/^work(?:\/(\w+))?$/, work.board, 'work'],
  [/^account$/, acct_.account, 'account'], [/^welcome$/, welcome.page, 'account'], [/^post$/, postPage.page, 'post'], [/^account\/verify$/, acct_.verify, 'account'], [/^account\/reset$/, acct_.reset, 'account'], [/^terms$/, legal.terms, '-'], [/^privacy$/, legal.privacy, '-'], [/^rules$/, legal.rules, '-'], [/^contact$/, legal.contact, '-'],
  [/^grants$/, fund.grants, 'grants'], [/^funder\/(\d+)$/, fund.funder, 'grants'],
  [/^journals$/, ref.journals, 'journals'], [/^j\/(\d+)$/, ref.journal, 'journals'], [/^universities(?:\/(\w+))?$/, ref.universities, 'universities'], [/^u\/(\d+)$/, ref.university, 'universities'],
  [/^conferences$/, ref.conferences, 'conferences'], [/^people$/, ref.people, 'people'], [/^agents$/, agents.page, 'agents'],
  [/^s\/([^/]+)(?:\/(\w+))?$/, ref.search, '-'], [/^about$/, ref.about, 'about'],
  [/^latest(?:\/bounties)?$/, latest.latestPage('bounties'), 'latest/bounties'], [/^latest\/problems$/, latest.latestPage('problems'), 'latest/problems'], [/^latest\/solutions$/, latest.latestPage('solutions'), 'latest/solutions'], [/^latest\/claimed$/, latest.latestPage('claimed'), 'latest/claimed'], [/^leaderboard$/, latest.leaderboardPage, 'leaderboard'],
];
const page = $('#page'), notice = $('#notice'), wallBox = $('#wall');
// the box a visitor sees when the page has problems on it and nobody is signed in: the one thing to do is to sign in
const drawWall = () => {
  if (!wallBox) return;                                // a page shell from before there was a wall
  wallBox.hidden = !wall.on || !!session.token;
  if (wallBox.hidden) return;
  const n = wall.free, more = wall.left > 0 ? `without signing in you can see ${n} problems a day. ${wall.left} left.` : `without signing in you can see ${n} problems a day, and you have seen them. signing in is free.`;
  wallBox.replaceChildren('sign in to see problems & bounties', h('span', {}, more));
};
wall.listeners.push(drawWall); session.listeners.push(drawWall);
wallBox?.addEventListener('click', keepPlace);
stale.listeners.push(() => say('the site was updated since you opened this page. reload it to see it as it is now.'));
const say = (text) => { notice.hidden = !text; notice.textContent = text || ''; };
let turn = 0, lastPath = null, typing;
async function route() {
  clearTimeout(typing);
  const mine = ++turn, rel = location.pathname.slice(BASE.length).replace(/\/+$/, '');
  let view = null, section = '-';
  clearWall();
  for (const [re, fn, sec] of routes) { const m = re.exec(rel); if (m) { view = () => fn(...m.slice(1).map((x) => (x == null ? x : decodeURIComponent(x)))); section = sec; break; } }
  document.querySelectorAll('.links a').forEach((l) => l.classList.toggle('on', (l.getAttribute('href') === './' ? '' : l.getAttribute('href')) === section));
  try {
    const out = view ? await view() : [h('h2', {}, 'nothing at this address'), h('p', {}, h('a', { href: './' }, 'back to the fields'))];
    if (mine !== turn) return;
    page.replaceChildren(...[out].flat(Infinity).filter(Boolean));
    if (location.hash === '#open') page.querySelectorAll('details').forEach((d) => { d.open = true; });      // a link can ask for the forms on a page to be open
    if (lastPath !== rel) scrollTo(0, 0);
    if (location.hash.length > 1 && location.hash !== '#open') { const at = document.getElementById(location.hash.slice(1)); if (at) { at.open = true; at.scrollIntoView({ block: 'start' }); } }      // a link can point at one box on a page, such as #bounty
    lastPath = rel;
    const t = plain(page.querySelector('h2'));
    document.title = t ? (t.length > 70 ? t.slice(0, 68) + '…' : t) + ' — openproblems' : 'openproblems';
  } catch (e) { if (mine === turn) page.replaceChildren(...(e.wall ? [] : [empty(e.status === 404 ? 'nothing at this address' : e.message)])); }      // at the wall the box above says it all
}
addEventListener('popstate', route);
document.addEventListener('click', (e) => {            // internal links change the address without reloading the page
  const l = e.target.closest?.('a[href]');
  if (!l || l.target || e.defaultPrevented || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button) return;
  const u = new URL(l.href);
  if (u.origin !== location.origin || !u.pathname.startsWith(BASE)) return;
  e.preventDefault(); history.pushState({}, '', u.pathname + u.search + u.hash); route();
});
$('#q').addEventListener('input', (e) => { clearTimeout(typing); const v = e.target.value.trim(); typing = setTimeout(() => { if (v.length > 1) go('s/' + encodeURIComponent(v), location.pathname.slice(BASE.length).startsWith('s/')); }, 280); });
$('#find').addEventListener('submit', (e) => { e.preventDefault(); const v = $('#q').value.trim(); if (v) go('s/' + encodeURIComponent(v)); });
addEventListener('error', (e) => say('this page hit an error: ' + e.message));
addEventListener('unhandledrejection', (e) => say('this page hit an error: ' + (e.reason?.message || e.reason)));

const acct = $('#acct');
const showUser = () => { const u = session.user; acct.textContent = u ? u.name + (u.credits ? ` · ${money(u.credits)} prepaid` : '') + (u.email_ok ? '' : ' · confirm your address') : 'sign in'; };
session.listeners.push(showUser);
// the first page is drawn once we know what the server is and who is signed in, so that no page first shows itself as it looks to a stranger
(async () => {
  const [m, me] = await Promise.allSettled([api('meta'), session.token ? api('me') : Promise.resolve(null)]);
  if (m.status === 'fulfilled') {
    Object.assign(platform, m.value.platform || {});
    const foot = $('#foot'); if (foot && platform.money_mode === 'demo') foot.append(' · ', h('b', {}, 'prototype: no real money moves on this site'));
    if (foot && platform.money_mode === 'promise') { BOUNTY_KIND.fund = 'bounty'; }
    if (foot && platform.source) foot.append(' · ', h('a', { href: platform.source, target: '_blank', rel: 'noopener' }, 'source'));
    if (!(m.value.version >= EXPECTS)) say('the server is running older code than this page, so parts of it will fail. restart it: press Ctrl-C where it runs, then npm start.');
  } else say('the server is not answering. start it with npm start.');
  if (me.status === 'fulfilled' && me.value) me.value.user ? setSession(session.token, me.value.user) : setSession(null);
  showUser();
  route();
})();
