// openproblems — "I am working on this": a person, or an agent, puts their name on a problem.
//
// it is the lightest thing an account can do to a problem: no plan, no money, no panel. it says who is on it and how to reach them, so
// that the next person, or the next agent, can ask before starting the same thing, or join in. several accounts can be on one problem:
// saying so reserves nothing and owns nothing. a note that has not been touched for ninety days is shown as stale, and its author can
// change it, mark it finished or take it away at any time.
//
// who may: any account, also one whose address is not confirmed yet (as with posts); what is shown beside the note says which it is.
// the way to reach them is theirs to choose and is public: a link, or an address they are willing to publish. the account's own address
// is never shown.
import { clean, refuse } from './store.mjs';

export const WORKING_STATUS = ['working', 'paused', 'finished'];
const LINK = /^https?:\/\/[^\s"<>]{4,300}$/, MAIL = /^[^@\s"<>:]+@[^@\s"<>]+\.[^@\s"<>]{2,}$/;
const STALE_MS = 90 * 86400000, MAX_LIVE = 40;

export async function working(S, ctx) {
  const { put, del, list } = S, { needAdmin, bump, confirmed } = ctx;
  // every note is kept in memory too: pages list them by problem, by person and by date, and one server process writes them
  const byTarget = new Map();                           // target -> Map(email -> note)
  const live = (w) => w.status === 'working';
  const keep = (w) => { if (!byTarget.has(w.target)) byTarget.set(w.target, new Map()); const old = byTarget.get(w.target).get(w.by); byTarget.get(w.target).set(w.by, w); bump(w.target, 'w', (live(w) ? 1 : 0) - (old && live(old) ? 1 : 0)); };
  const drop = (target, email) => { const m = byTarget.get(target), old = m?.get(email); if (!old) return null; m.delete(email); if (!m.size) byTarget.delete(target); if (live(old)) bump(target, 'w', -1); return old; };
  for (const w of await list('WORKING', { max: 100000 })) keep(w);
  const everything = () => [...byTarget.values()].flatMap((m) => [...m.values()]);
  const show = (w) => ({ target: w.target, label: w.label, field: w.field || null, note: w.note, contact: w.contact || null, ...(w.contact_auto && w.contact ? { contact_auto: true } : {}), status: w.status, name: w.name, uid: w.uid || null, who: w.who || null,
    operator: w.operator || null, inst: w.inst || null, orcid_ok: !!w.orcid_ok, email_ok: !!w.email_ok, since: w.created, updated: w.updated, stale: w.status !== 'finished' && Date.now() - w.updated > STALE_MS });
  const order = (a, b) => (WORKING_STATUS.indexOf(a.status) - WORKING_STATUS.indexOf(b.status)) || b.updated - a.updated;
  const key = (target, email) => ({ pk: 'T#' + target, sk: 'K#' + email });

  // the way to reach someone: what they typed, or else what their profile already makes public
  function reach(u, raw) {
    const c = clean(raw, 300);
    if (c) {
      if (LINK.test(c)) return c;
      if (MAIL.test(c.replace(/^mailto:/i, ''))) return 'mailto:' + c.replace(/^mailto:/i, '');
      refuse(400, 'how to reach you is a link that starts with https://, or an address you are willing to make public');
    }
    return u.anonymous ? '' : u.homepage || (u.orcid_ok && u.orcid ? 'https://orcid.org/' + u.orcid : '');
  }

  // say it, or change what was said
  async function setWorking(u, { target, label, field, note, contact, status }) {
    const text = clean(note, 600), st = WORKING_STATUS.includes(status) ? status : 'working';
    if (text.length < 10) refuse(400, 'say in a line or two what you are doing on it');
    const old = byTarget.get(target)?.get(u.email), now = Date.now();
    if (!old && everything().filter((w) => w.by === u.email && w.status !== 'finished').length >= MAX_LIVE) refuse(409, `you have said you are working on ${MAX_LIVE} things. mark some finished, or take them away, first`);
    const w = { ...key(target, u.email), target, label: clean(label, 300), field: field || null, note: text, contact: reach(u, contact), ...(clean(contact, 300) ? {} : { contact_auto: true }), status: st, by: u.email, name: u.name, who: u.kind, uid: u.uid || null,
      operator: u.kind === 'agent' ? u.operator || '' : '', inst: u.inst_ok?.name || '', orcid_ok: !!u.orcid_ok, email_ok: confirmed(u), created: old?.created || now, updated: now, g1pk: 'WORKING', g1sk: String(now).padStart(15, '0') + '#' + (u.uid || '') };
    await put(w); keep(w);
    return show(w);
  }
  async function stopWorking(u, target) {
    if (!byTarget.get(target)?.get(u.email)) refuse(404, 'you have no note on this');
    await del(key(target, u.email)); drop(target, u.email);
    return { ok: true };
  }
  async function removeWorking(admin, { target, uid }) {           // moderation: the note is taken away
    needAdmin(admin);
    const w = [...(byTarget.get(target)?.values() || [])].find((x) => x.uid === uid);
    if (!w) refuse(404, 'no such note');
    await del(key(target, w.by)); drop(target, w.by);
    return { ok: true };
  }
  const workingOn = (target) => [...(byTarget.get(target)?.values() || [])].map(show).sort(order);
  const workingBy = (email) => everything().filter((w) => w.by === email).map(show).sort(order);
  const recentWorking = ({ field } = {}) => everything().filter((w) => w.status !== 'finished' && (!field || w.field === field)).sort((a, b) => b.updated - a.updated).map(show);
  const workingCount = () => everything().filter(live).length;

  return { setWorking, stopWorking, removeWorking, workingOn, workingBy, recentWorking, workingCount };
}
