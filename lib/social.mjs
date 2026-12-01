// openproblems — the human layer on any page of the map: pushes, posts, expert review, and requests about a person's page.
import { newId, clean, refuse, Refused, change } from './store.mjs';

export const POST_KINDS = ['problem', 'offer', 'direction', 'correction', 'homepage'];
export const VERDICTS = ['confirm', 'wrong', 'solved', 'stale'];
export const REQUEST_KINDS = ['correct', 'remove'];

export async function social(S, ctx) {
  const { get, put, del, under, list, tx, update, Put, Update } = S, { needAdmin, bump, flags } = ctx;

  // ---- tallies live in memory too, so lists can show them without a read per row ----
  const tally = new Map();                              // target -> {n, confirm, wrong, solved, stale}
  const pick = (c) => ({ n: c.n || 0, confirm: c.rv_confirm || 0, wrong: c.rv_wrong || 0, solved: c.rv_solved || 0, stale: c.rv_stale || 0 });
  for (const c of await list('COUNT', { max: 200000 })) tally.set(c.g1sk, pick(c));
  for (const b of await list('BOUNTY', { max: 50000 })) if (b.status === 'open' || b.status === 'claimed') bump(b.target, 'b', 1);
  for (const c of await list('CASE', { max: 50000 })) if (!['accepted', 'withdrawn'].includes(c.status)) bump(c.target, 'c', 1);
  const countKey = (target) => ({ pk: 'T#' + target, sk: 'C' });
  const addCount = (target, label, field, d) => Update(countKey(target), `add ${field} :d set g1pk = :c, g1sk = :t, label = if_not_exists(label, :l)`, { ':d': d, ':c': 'COUNT', ':t': target, ':l': label || target });
  const mem = (target, field, d) => { const c = tally.get(target) || pick({}); c[field] = Math.max(0, (c[field] || 0) + d); tally.set(target, c); };

  // ---- pushes: one per reader per thing ----
  async function vote(who, target, label, on) {
    const key = { pk: 'T#' + target, sk: 'V#' + who };
    try {
      if (on) await tx([Put({ ...key, at: Date.now() }, 'attribute_not_exists(pk)'), addCount(target, label, 'n', 1)]);
      else await tx([{ Delete: { TableName: S.T, Key: key, ConditionExpression: 'attribute_exists(pk)' } }, addCount(target, label, 'n', -1)]);
      mem(target, 'n', on ? 1 : -1);
    } catch (e) { if (!(e instanceof Refused)) throw e; }   // already in the state asked for
    return { votes: (tally.get(target) || {}).n || 0, mine: !!on };
  }
  const voted = async (who, target) => !!(who && (await get('T#' + target, 'V#' + who)));

  // ---- posts ----
  const showPost = (p) => ({ id: p.id, target: p.target, label: p.label, kind: p.kind, title: p.title, body: p.body, url: p.url, name: p.name, who: p.who, uid: p.uid || null, created: p.created, votes: (tally.get('post:' + p.id) || {}).n || 0 });
  async function post(u, { target, label, kind, title, body, url }) {
    const id = newId(), item = { pk: 'T#' + target, sk: 'P#' + id, id, target, label, kind, title, body, url, by: u.email, name: u.name, who: u.kind, uid: u.uid || null, created: Date.now(), g1pk: 'FEED', g1sk: Date.now().toString().padStart(15, '0') + '#' + id };
    await put(item);
    return showPost(item);
  }
  async function hidePost(admin, target, id, hidden = true) {     // moderation: the post stays on record and stops being shown
    needAdmin(admin);
    try { await update({ pk: 'T#' + target, sk: 'P#' + id }, ...change({ set: { hidden, hidden_by: admin.email }, remove: hidden ? ['g1pk', 'g1sk'] : [], when: [['pk', 'exists']] })); }
    catch (e) { if (e.name === 'ConditionalCheckFailedException') refuse(404, 'no such post'); throw e; }
    return { ok: true };
  }

  // ---- expert review: confirm / wrong / solved / stale, one verdict per reviewer per thing ----
  async function review(u, { target, label, verdict, note, author = false }) {
    const key = { pk: 'T#' + target, sk: 'R#' + u.email }, old = await get(key.pk, key.sk), items = [];
    if (old && old.verdict === verdict && (old.note || '') === (note || '')) return { ok: true };
    items.push(Put({ ...key, verdict, note, by: u.email, name: u.name, who: u.kind, uid: u.uid || null, orcid: u.orcid || '', orcid_ok: !!u.orcid_ok, author: !!author, at: Date.now() }));
    if (!old || old.verdict !== verdict) {
      items.push(addCount(target, label, 'rv_' + verdict, 1));
      // the two count updates touch one item, which a transaction refuses: apply the decrement first when there is one
      if (old) { await update(countKey(target), `add rv_${old.verdict} :d`, { ':d': -1 }); mem(target, old.verdict, -1); }
    }
    await tx(items);
    if (!old || old.verdict !== verdict) mem(target, verdict, 1);
    return { ok: true };
  }

  // ---- everything hung on one thing, for its page ----
  async function about(target, who) {
    const items = await S.query({ KeyConditionExpression: 'pk = :p and sk between :a and :z', ExpressionAttributeValues: { ':p': 'T#' + target, ':a': 'B#', ':z': 'S' } });
    const t = tally.get(target) || pick({});
    return { target, votes: t.n, mine: await voted(who, target), reviews: { confirm: t.confirm, wrong: t.wrong, solved: t.solved, stale: t.stale },
      review_list: items.filter((i) => i.sk.startsWith('R#')).map((r) => ({ verdict: r.verdict, note: r.note, name: r.name, who: r.who, uid: r.uid || null, orcid: r.orcid, orcid_ok: !!r.orcid_ok, author: !!r.author, at: r.at })).sort((a, b) => b.at - a.at),
      posts: items.filter((i) => i.sk.startsWith('P#') && !i.hidden).map(showPost).sort((a, b) => b.votes - a.votes || b.created - a.created),
      bounties: items.filter((i) => i.sk.startsWith('B#')).map((b) => ({ id: b.id, kind: b.kind || 'commission', title: b.title, amount: b.amount, status: b.status })),
      cases: items.filter((i) => i.sk.startsWith('D#')).map((c) => ({ id: c.id, title: c.title, status: c.status, worker_name: c.worker_name, worker_uid: c.worker_uid || null, source: c.source })) };
  }
  const feed = async (limit = 60) => (await list('FEED', { limit })).map(showPost);
  const pushed = (limit = 60) => [...tally].filter(([t, c]) => c.n > 0 && !t.startsWith('post:')).sort((a, b) => b[1].n - a[1].n).slice(0, limit).map(([target, c]) => ({ target, votes: c.n }));

  // ---- a person's page: anyone may ask for it to be corrected or taken down; an admin acts on it. a page taken down stays down across rebuilds of the map ----
  const hidden = new Set((await under('HIDE', 'author:')).map((x) => +x.sk.slice(7)));
  async function personRequest({ person, name, kind, text, contact, by }) {
    if (!REQUEST_KINDS.includes(kind)) refuse(400, 'say whether the page should be corrected or removed');
    if (clean(text, 2000).length < 10) refuse(400, 'say what is wrong, or why the page should come down, in a sentence');
    const id = newId(), now = Date.now();
    await put({ pk: 'REQ#' + id, sk: 'M', id, person, name, kind, text: clean(text, 2000), contact: clean(contact, 200), by: by || null, status: 'open', created: now, g1pk: 'REQUEST', g1sk: 'open#' + now });
    return { ok: true, id };
  }
  const requests = async (admin, status = 'open') => { needAdmin(admin); return (await list('REQUEST', { prefix: status + '#', max: 2000 })).map(({ pk, sk, g1pk, g1sk, ...r }) => r); };
  async function requestDone(admin, id, { note, hide } = {}) {
    needAdmin(admin);
    const r = await get('REQ#' + id, 'M');
    if (!r) refuse(404, 'no such request');
    if (hide) await hidePerson(admin, r.person, true);
    await update({ pk: r.pk, sk: 'M' }, ...change({ set: { status: 'done', done: Date.now(), done_by: admin.email, note: clean(note, 500), g1sk: 'done#' + r.created } }));
    return { ok: true };
  }
  async function hidePerson(admin, id, on = true) {
    needAdmin(admin);
    if (on) { await put({ pk: 'HIDE', sk: 'author:' + id, by: admin.email, at: Date.now() }); hidden.add(+id); } else { await del({ pk: 'HIDE', sk: 'author:' + id }); hidden.delete(+id); }
    return { ok: true, hidden: on };
  }

  return { vote, voted, post, hidePost, review, about, feed, pushed, personRequest, requests, requestDone, hidePerson, isHidden: (id) => hidden.has(+id), hiddenCount: () => hidden.size,
    tally: (t) => tally.get(t) || null, flags: (t) => flags.get(t) || null, totals: () => ({ pushes: [...tally.values()].reduce((n, c) => n + c.n, 0), things: tally.size }) };
}
