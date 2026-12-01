// openproblems — problems people submit themselves. The map lists what papers leave open; this is the other door: someone says, in their
// own words and under their own name, "this is unsolved and I want it solved". A submitted problem is a thing like any other on the site
// (its target is ask:<id>): it can be upvoted, posted under, reviewed, have money put on it, and be taken on as a case.
//
// nobody checks a submitted problem before it shows. What stands behind it is the name of an account with a confirmed address; what can be
// done about a bad one is that its author withdraws it, or an admin takes it down. A problem with money on it or work under way stays.
import { newId, clean, refuse, change } from './store.mjs';

export const ASK_STATUS = ['open', 'withdrawn', 'hidden'];
export const ASK_RELATION = ['mine', 'need', 'paper'];      // "I work on this" · "I need this answered for my own work" · "a paper states it and leaves it open"
const LINK = /^https?:\/\/[^\s"<>]{4,400}$/;
const LIVE_BOUNTY = ['awaiting funds', 'open', 'claimed', 'collecting'], DEAD_CASE = ['accepted', 'withdrawn'];

export async function asks(S, ctx) {
  const { under, list, tx, Put, Update } = S, { cfg, isAdmin, needConfirmed, needAdmin } = ctx;
  // every submitted problem is kept in memory too: lists are sorted by upvotes, which live in memory, and a label is needed wherever one is shown.
  // one server process writes them, so the copy here is always the newest
  const all = new Map();
  for (const q of await list('ASK', { max: 50000 })) all.set(q.id, q);
  const show = (q) => q && { id: q.id, target: 'ask:' + q.id, statement: q.statement, context: q.context || '', done: q.done || '', field: q.field, topic: q.topic || null, links: q.links || [], relation: q.relation,
    by_name: q.by_name, by_uid: q.by_uid || null, by_kind: q.by_kind || null, status: q.status, created: q.created, closed_why: q.closed_why || null };
  const norm = (s) => s.toLowerCase().replace(/[^\p{L}\p{N}]+/gu, ' ').trim();
  const stampOf = (q) => String(q.created).padStart(15, '0');

  async function submit(u, { statement, context, done, field, topic, links, relation, agree }) {
    needConfirmed(u, 'submit a problem');
    const s = clean(statement, 600), ls = [...new Set((Array.isArray(links) ? links : []).map((l) => clean(l, 400)).filter(Boolean))].slice(0, 3);
    if (s.length < 30) refuse(400, 'state the problem in a sentence or two: at least thirty characters');
    if (!field) refuse(400, 'say which field it belongs to');
    if (!ASK_RELATION.includes(relation)) refuse(400, 'say how you come to this problem');
    if (ls.some((l) => !LINK.test(l))) refuse(400, 'one of the links looks off: a link starts with https://');
    if (relation === 'paper' && !ls.length) refuse(400, 'link the paper that states it');
    if (agree !== true) refuse(400, 'tick the box: what you submit is public, under your name');
    const day = Date.now() - 86400000;
    if ((await under(u.pk, 'Q#')).filter((q) => q.created > day).length >= cfg.asksPerDay) refuse(429, `an account can submit ${cfg.asksPerDay} problems a day; come back tomorrow`);
    if ([...all.values()].some((q) => q.status === 'open' && norm(q.statement) === norm(s))) refuse(409, 'that problem is already here, in the same words: upvote it instead');
    const id = newId(), now = Date.now();
    const q = { pk: 'Q#' + id, sk: 'M', id, statement: s, context: clean(context, 3000), done: clean(done, 2000), field, topic: topic || null, links: ls, relation, by: u.email, by_name: u.name, by_uid: u.uid || null, by_kind: u.kind, status: 'open', rules: cfg.terms,
      created: now, g1pk: 'ASK', g1sk: 'open#' + String(now).padStart(15, '0') };
    await tx([Put(q), Put({ pk: u.pk, sk: 'Q#' + id, id, statement: s.slice(0, 200), status: 'open', created: now })]);
    all.set(id, q);
    return show(q);
  }
  async function setStatus(q, status, extra = {}) {
    const g1sk = status + '#' + stampOf(q);
    await tx([Update({ pk: q.pk, sk: 'M' }, ...change({ set: { status, g1sk, updated: Date.now(), ...extra }, when: [['status', '=', q.status]] })), Update({ pk: 'U#' + q.by, sk: 'Q#' + q.id }, ...change({ set: { status } }))]);
    const next = { ...q, status, g1sk, ...extra };
    all.set(q.id, next);
    return show(next);
  }
  // is anything alive hanging on it: a bounty that holds or awaits money, or a case somebody is working
  const busy = async (id) => (await under('T#ask:' + id, 'B#')).some((b) => LIVE_BOUNTY.includes(b.status)) || (await under('T#ask:' + id, 'D#')).some((c) => !DEAD_CASE.includes(c.status));
  async function withdraw(u, id) {
    const q = all.get(id);
    if (!q) refuse(404, 'no such problem');
    if (q.by !== u.email && !isAdmin(u)) refuse(403, 'only whoever submitted a problem withdraws it');
    if (q.status !== 'open') refuse(409, `this problem is already ${q.status}`);
    if (await busy(id)) refuse(409, 'there is money on this problem or someone is working on it, so it stays');
    return setStatus(q, 'withdrawn');
  }
  async function hide(admin, id, { hidden = true, reason } = {}) {     // moderation: the record stays, and the problem stops being shown or acted on
    needAdmin(admin);
    const q = all.get(id);
    if (!q) refuse(404, 'no such problem');
    if (hidden ? q.status === 'hidden' : q.status !== 'hidden') return show(q);
    return setStatus(q, hidden ? 'hidden' : 'open', hidden ? { closed_why: clean(reason, 300), hidden_by: admin.email } : { closed_why: '' });
  }

  const one = (id, viewer) => {
    const q = all.get(id);
    if (!q) return null;
    const mine = !!viewer && viewer.email === q.by;
    if (q.status === 'hidden' && !mine && !(viewer && isAdmin(viewer))) return { id: q.id, gone: true };
    return { ...show(q), mine };
  };
  const open = ({ field } = {}) => [...all.values()].filter((q) => q.status === 'open' && (!field || q.field === field)).map(show);
  const of = (email, onlyOpen = false) => [...all.values()].filter((q) => q.by === email && (!onlyOpen || q.status === 'open')).map(show).sort((a, b) => b.created - a.created);
  const recent = (n = 30) => [...all.values()].sort((a, b) => b.created - a.created).slice(0, n).map(show);
  // the words a submitted problem goes by elsewhere. null once it is withdrawn or taken down, so that nothing new can be hung on it
  const label = (id) => { const q = all.get(id); return q && q.status === 'open' ? q.statement.slice(0, 200) : null; };

  return { submitAsk: submit, withdrawAsk: withdraw, hideAsk: hide, ask: one, openAsks: open, asksOf: of, recentAsks: recent, askLabel: label, askField: (id) => all.get(id)?.field || null,
    askCount: () => [...all.values()].filter((q) => q.status === 'open').length };
}
