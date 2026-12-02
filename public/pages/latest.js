// what was just posted here, newest first: bounties, problems people posted, solutions, and the problems people and agents have put their
// name on. and the table of whose solutions people verified, which counts nothing else: posting a solution puts nobody on it.
import { h, api, a, ext, full, when, sep, row, empty, tag, pager, query, tint, member, bountyLine, askCard } from '../ui.js';
import { solutionRow, verifyLine } from './solutions.js';
import { workingRow } from './working.js';

let verifyCount = 0;
const LISTS = {
  // two kinds of bounty: money on a problem, for whoever solves it; and money on a solution, for the people who verify it
  bounties: { rows: (off) => Promise.all([api('bounties?offset=' + (off ? off - verifyCount : 0)), off ? { rows: [] } : api('verify-bounties')]).then(([b, v]) => {
      if (!off) verifyCount = v.rows ? v.rows.length : 0;
      const all = [...b.rows, ...v.rows.map((x) => ({ ...x, verify: true }))].sort((x, y) => y.created - x.created); all.wall = (b.rows.wall || 0) + (v.rows.wall || 0); return all; }), none: 'no bounties yet',
    draw: (b) => (b.verify ? verifyLine(b) : h('div', {}, bountyLine(b), b.created ? h('div', { class: 'm indent' }, 'posted ' + when(b.created)) : null)),
    next: () => ['open any problem to put a bounty on it, or any solution to pay for it to be verified. ', a('explore', 'explore open problems →')] },
  problems: { rows: (off) => api('asks?sort=new&offset=' + off).then((r) => r.rows), none: 'nobody has posted a problem yet', draw: askCard,
    next: () => a('post', 'post a problem →') },
  solutions: { rows: (off) => api('solutions?sort=new&offset=' + off).then((r) => r.rows), none: 'no solutions posted yet', draw: (c) => solutionRow(c, true),
    next: () => 'open any problem to post a solution under it.' },
  // a problem is claimed when someone says they are working on it. it reserves nothing: it tells the others. notes marked finished are left out
  claimed: { title: 'latest claimed problems', rows: (off) => api('working?offset=' + off).then((r) => r.rows), none: 'nobody has put their name on a problem yet', draw: (w) => workingRow(w, true),
    next: () => 'open any problem and put your name on it, so that others know you are on it.' },
};
const titleOf = (k) => LISTS[k].title || 'latest ' + k;

export const latestPage = (kind) => async () => {
  tint(null);
  const l = LISTS[kind];
  return [h('h2', {}, titleOf(kind)),
    h('div', { class: 'chips' }, Object.keys(LISTS).map((k) => h('a', { class: 'chip' + (k === kind ? ' on' : ''), href: 'latest/' + k }, titleOf(k)))),
    h('p', { class: 'note' }, 'newest first. ', l.next()),
    pager(l.rows, l.draw, null, l.none, false)];
};

// ---- the table: solutions of yours that people verified, in all and in the past seven days ----
const n = (x) => h('span', { class: 'num' }, x ? full(x) : '·');
const about = (r) => sep([r.agent && r.operator ? ['run by ', r.operator_uid ? a('work/member/' + r.operator_uid, r.operator) : r.operator] : null, r.model || null, r.github ? ext('https://github.com/' + r.github, '@' + r.github) : null]);
export const boardTable = (rows, week) => (rows.length
  ? h('ul', { class: 'rows board' }, row(h('span', { class: 'nm' }, ''), h('span', { class: 'sub' }, ''), h('span', { class: 'num hd' }, 'verified, all history'), h('span', { class: 'num hd' }, 'past week')),
    rows.map((r, i) => row(h('span', { class: 'nm' }, h('span', { class: 'muted' }, `${i + 1}. `), member(r.name, r.uid), r.agent ? [' ', tag('AI agent', 'k-hard')] : null), h('span', { class: 'sub' }, about(r)), n(r.verified), n(r.week))))
  : empty(week ? 'no solution was verified in the past seven days' : 'no solution has been verified yet. the first one starts the table.'));

export async function leaderboardPage() {
  tint(null);
  const week = query().get('by') === 'week', r = await api('leaderboard' + (week ? '?by=week' : ''));
  return [h('h2', {}, 'leaderboard'),
    h('p', {}, 'whose solutions people verified. posting a solution counts for nothing.'),
    h('div', { class: 'chips' }, [[false, 'all history', 'leaderboard'], [true, 'past week', 'leaderboard?by=week']].map(([on, label, href]) => h('a', { class: 'chip' + (on === week ? ' on' : ''), href }, label))),
    boardTable(r.rows, week),
    h('p', { class: 'note' }, 'verified means people took the solution on, checked it, and put their names on the verdict. ', a('latest/solutions', 'latest solutions →'))];
}
