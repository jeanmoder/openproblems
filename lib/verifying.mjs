// openproblems — money promised for verifying a solution.
//
// whoever wants a solution checked (its author, the person who runs the agent that wrote it, or anyone else) can promise money to the
// people who verify it: so much to each of the first few who take it on and give a verdict. what is paid for is the check and never its
// outcome: a verifier is owed the same for sending a solution back as for saying that it holds, and a verdict given under such a
// promise is marked as paid for, with by whom, wherever it is shown. whoever promised cannot be one of the verifiers.
//
// nothing is paid when the promise is made, and the site holds no money. when a verifier gives a verdict their share is due: directly,
// by the way their own account says they are to be paid, within the days any called promise has. the person who promised says when
// they have paid, and the verifier that it arrived. a share left unpaid lapses; or the person who promised disputes it, by saying why
// the verdict did not do what the promise's rules asked. either stands on the solution and on that person's record, and nobody rules on it.
//
//   VB#<id>      M                 a promise: the solution (case), by whom, the amount to each verifier, to how many, its rules     (g1: VBOUNTY)
//   VB#<id>      S#<email>         one verifier's share of it: due | declared | paid | lapsed | disputed
//   C#<case>     VB#<id>           the pointer from the solution
//   U#<email>    VB#<id>           the pointer from whoever promised;   U#<email> VS#<id>  from a verifier who is owed a share
import { Refused, refuse, clean, newId, change, dollars } from './store.mjs';

const WAITING = ['result submitted', 'in review'];
export const SHARE_STATUS = ['due', 'declared', 'paid', 'lapsed', 'disputed'];

export function verifying(S, ctx) {
  const { get, under, list, tx, update, Put, Update, Delete } = S, { cfg, isAdmin, needConfirmed, mail, find } = ctx;
  const MOST = 5;                                        // to how many verifiers one promise can pay
  const raw = (id) => get('VB#' + id, 'M');
  const sharesOf = (id) => under('VB#' + id, 'S#');
  const whole = (x, lo, hi, what) => { const n = Math.round(Number(x)); if (!(n >= lo && n <= hi)) refuse(400, `${what}: a whole number from ${lo} to ${hi.toLocaleString('en-US')}`); return n; };
  const solution = async (id) => { const c = await get('C#' + id, 'M'); return c && c.source === 'solution' ? c : null; };
  const isOpen = (b, c) => b.status === 'open' && b.taken < b.verifiers && !!c && WAITING.includes(c.status);
  // how a verifier is to be paid: what their own account says. only the person who owes them, and they themselves, are shown it
  const wayToPay = async (email) => { const u = await find(email), p = u?.payee; return { link: p?.link || '', note: p?.note || '', at: u?.payee_at || 0 }; };

  // a share that was not paid in time lapses when someone looks. the time runs only while the verifier can be paid: a share whose verifier
  // has not said how they are to be paid is not due, and one who said so late is owed from then, so that whoever promised has the full days
  async function sweep(b, shares) {
    const now = Date.now(); let changed = false;
    for (const s of shares) {
      if (s.status !== 'due') continue;
      const way = await wayToPay(s.email);
      s.payable = !!(way.link || way.note);
      s.due_at = s.payable ? Math.max(s.due, way.at > s.at ? way.at + cfg.callMs : 0) : null;
      if (!s.payable || now < s.due_at) continue;
      try { await tx([Update({ pk: b.pk, sk: s.sk }, ...change({ set: { status: 'lapsed', closed: now }, when: [['status', '=', 'due']] })), Update({ pk: 'U#' + s.email, sk: 'VS#' + b.id }, ...change({ set: { status: 'lapsed' } }))]); s.status = 'lapsed'; s.closed = now; changed = true; }
      catch (e) { if (!(e instanceof Refused)) throw e; }
    }
    return changed;
  }
  const showShare = (s) => ({ name: s.name, uid: s.uid || null, amount: s.amount, status: s.status, verdict_at: s.at, due: s.status === 'due' && s.due_at !== undefined ? s.due_at : s.due, declared: s.declared || null, said: s.declared_note || '', paid: s.paid || null, dispute: s.status === 'disputed' ? s.dispute || '' : null });
  const show = (b, c, shares) => ({ id: b.id, case: b.case, target: b.target, title: b.title, field: b.field || null, amount: b.amount, verifiers: b.verifiers, taken: b.taken, rules: b.rules, status: b.status, open: isOpen(b, c),
    by_name: b.by_name, by_uid: b.by_uid || null, created: b.created, shares: (shares || []).sort((x, y) => x.at - y.at).map(showShare) });

  // ---- promising
  async function post(u, { case: caseId, amount, verifiers, rules, agree }) {
    needConfirmed(u, 'promise money for a verification');
    if (u.kind === 'agent' || u.owner) refuse(403, 'an agent does not promise money. the person who runs it does, from their own account');
    const c = await solution(clean(caseId, 30));
    if (!c) refuse(404, 'no such solution');
    if (!WAITING.includes(c.status)) refuse(409, 'this solution is not waiting to be verified');
    if (agree !== true) refuse(400, 'tick the box: the money is owed for the check, whatever the verdict');
    const n = whole(amount, 5, 100000, 'the amount for each verifier, in dollars'), k = whole(verifiers ?? cfg.quorum, 1, MOST, 'how many verifiers are paid');
    const said = clean(rules, 2000), now = Date.now(), id = newId();
    if ((c.panel || []).some((p) => p.email === u.email)) refuse(403, 'you are one of this solution’s verifiers, so you cannot also pay for its verification');
    const mine = (await list('VBOUNTY', { max: 5000 })).filter((x) => x.by === u.email);
    if (mine.some((x) => x.case === c.id && x.status === 'open')) refuse(409, 'you already have a promise standing for verifying this solution');
    if (!isAdmin(u) && mine.filter((x) => now - x.created < 86400000).length >= cfg.bountiesPerDay) refuse(429, `one account posts at most ${cfg.bountiesPerDay} of these in a day`);
    const b = { pk: 'VB#' + id, sk: 'M', id, case: c.id, target: c.target, title: c.title, field: c.field || null, amount: n, verifiers: k, taken: 0, rules: said, by: u.email, by_name: u.name, by_uid: u.uid || null, status: 'open', created: now, terms: cfg.terms, g1pk: 'VBOUNTY', g1sk: 'open#' + now };
    await tx([Put(b), Put({ pk: c.pk, sk: 'VB#' + id, id, at: now }), Put({ pk: 'U#' + u.email, sk: 'VB#' + id, id, case: c.id, at: now })]);
    if (c.worker && c.worker !== u.email) mail.tell(c.worker_owner || c.worker, 'openproblems: money was promised for verifying your solution', `${u.name} promised ${dollars(n)} to each of the first ${k} people who verify “${c.title}”.\n\n${cfg.publicUrl}/work/case/${c.id}\n`);
    return show(b, c, []);
  }
  // taken back while nobody has verified under it; after that it can only be closed to further verifiers, and what is owed stays owed
  async function close(u, id) {
    const b = await raw(clean(id, 30));
    if (!b) refuse(404, 'no such promise');
    if (b.by !== u.email && !isAdmin(u)) refuse(403, 'this promise is someone else’s');
    if (b.status !== 'open') refuse(409, 'this promise is already closed');
    if (!b.taken) {
      try {
        await tx([Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'removed', closed: Date.now(), g1sk: 'removed#' + b.created }, when: [['status', '=', 'open'], ['taken', '=', 0]] })), Delete({ pk: 'C#' + b.case, sk: 'VB#' + b.id }), Delete({ pk: 'U#' + b.by, sk: 'VB#' + b.id })]);
        return { removed: true };
      } catch (e) { if (!(e instanceof Refused)) throw e; }      // a verifier gave a verdict a moment ago: it is closed to the next ones instead
    }
    await update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'closed', closed: Date.now(), g1sk: 'closed#' + b.created }, when: [['status', '=', 'open']] }));
    return { removed: false, ...show({ ...b, status: 'closed' }, await solution(b.case), await sharesOf(b.id)) };
  }

  // ---- a verdict was given: the verifier's share of every promise that still has room is now due. running it twice owes nobody twice
  async function collect(c, u, now = Date.now()) {
    const got = [];
    for (const ptr of await under(c.pk, 'VB#')) {
      const b = await raw(ptr.id);
      if (!b || b.status !== 'open' || b.taken >= b.verifiers || b.by === u.email || b.created > now) continue;
      const s = { pk: b.pk, sk: 'S#' + u.email, email: u.email, name: u.name, uid: u.uid || null, amount: b.amount, status: 'due', at: now, due: now + cfg.callMs };
      const full = b.taken + 1 >= b.verifiers;
      try {
        await tx([Put(s, 'attribute_not_exists(pk)'), Put({ pk: 'U#' + u.email, sk: 'VS#' + b.id, id: b.id, case: c.id, amount: b.amount, status: 'due', at: now }),
          Update({ pk: b.pk, sk: 'M' }, ...change({ add: { taken: 1 }, set: full ? { status: 'filled', g1sk: 'filled#' + b.created } : {}, when: [['status', '=', 'open'], ['taken', '<', b.verifiers]] }))]);
        got.push({ id: b.id, amount: b.amount, by_name: b.by_name });
        mail.tell(b.by, 'openproblems: a verification you promised to pay for was given', `${u.name} gave a verdict on “${c.title}”, so ${dollars(b.amount)} is owed to them, whatever the verdict. The payment clock starts when the verifier can be paid. See the solution page for the current due date and how to pay.\n\n${cfg.publicUrl}/work/case/${c.id}\n`);
      } catch (e) { if (!(e instanceof Refused)) throw e; }      // this verifier has a share already, or the last place went a moment ago
    }
    return got;
  }
  // whoever has promised money for verifying a solution is not one of its verifiers
  const promisedBy = async (caseId, email) => { for (const ptr of await under('C#' + caseId, 'VB#')) { const b = await raw(ptr.id); if (b && b.by === email && b.status !== 'removed') return true; } return false; };

  // ---- paying
  const shareOf = async (id, email) => { const b = await raw(clean(id, 30)); if (!b) refuse(404, 'no such promise'); const s = await get(b.pk, 'S#' + email); return { b, s }; };
  const verifierOf = async (uid) => { const k = /^[0-9a-f]{12}$/.test(uid || '') ? await get('UID#' + uid, 'U') : null; if (!k) refuse(404, 'no such verifier'); return k.email; };
  // the person who promised says they have paid one verifier. it counts once that verifier says it arrived
  async function declare(u, id, { to, note } = {}) {
    const { b, s } = await shareOf(id, await verifierOf(to));
    if (b.by !== u.email) refuse(403, 'this promise is someone else’s');
    if (!s || s.status !== 'due') refuse(409, s ? `this share is already ${s.status}` : 'that person has no share of this promise');
    await update({ pk: b.pk, sk: s.sk }, ...change({ set: { status: 'declared', declared: Date.now(), declared_note: clean(note, 300) }, when: [['status', '=', 'due']] }));
    mail.tell(s.email, 'openproblems: a verification is said to be paid', `${b.by_name} says they have paid you ${dollars(s.amount)} for verifying “${b.title}”. If it has arrived, say so here:\n\n${cfg.publicUrl}/work/case/${b.case}\n`);
    return onCase(b.case, u);
  }
  // the verifier, or an admin, says the money arrived
  async function confirm(u, id, { of } = {}) {
    const email = of && isAdmin(u) ? await verifierOf(of) : u.email, { b, s } = await shareOf(id, email);
    if (!s) refuse(403, 'you have no share of this promise');
    if (!['due', 'declared'].includes(s.status)) refuse(409, `this share is already ${s.status}`);
    const now = Date.now();
    await tx([Update({ pk: b.pk, sk: s.sk }, ...change({ set: { status: 'paid', paid: now }, when: [['status', 'in', ['due', 'declared']]] })), Update({ pk: 'U#' + s.email, sk: 'VS#' + b.id }, ...change({ set: { status: 'paid' } }))]);
    return onCase(b.case, u);
  }
  // the person who promised refuses a share, by saying why the verdict did not do what the rules of the promise asked. it is recorded as
  // disputed, with the reason, where one left unpaid is recorded as lapsed. it cannot be for what the verdict concluded
  async function dispute(u, id, { to, reason } = {}) {
    const { b, s } = await shareOf(id, await verifierOf(to));
    if (b.by !== u.email) refuse(403, 'this promise is someone else’s');
    if (!s || s.status !== 'due') refuse(409, s ? (s.status === 'declared' ? 'you said you paid this. it cannot then be disputed' : `this share is already ${s.status}`) : 'that person has no share of this promise');
    const why = clean(reason, 600), now = Date.now();
    if (why.length < 20) refuse(400, 'say what the verdict left unchecked that the rules asked for, in a sentence or more. that it went against the solution is not a reason');
    await tx([Update({ pk: b.pk, sk: s.sk }, ...change({ set: { status: 'disputed', closed: now, dispute: why }, when: [['status', '=', 'due']] })), Update({ pk: 'U#' + s.email, sk: 'VS#' + b.id }, ...change({ set: { status: 'disputed' } }))]);
    return onCase(b.case, u);
  }

  // ---- reading
  // the promises on one solution, with each verifier's share. the person who owes a share is shown how its verifier is to be paid
  async function onCase(caseId, viewer) {
    const c = await solution(caseId), out = [];
    if (!c) return out;
    for (const ptr of await under('C#' + caseId, 'VB#')) {
      const b = await raw(ptr.id);
      if (!b) continue;
      const shares = await sharesOf(b.id);
      await sweep(b, shares);
      const v = show(b, c, shares), mine = !!viewer && b.by === viewer.email;
      v.mine = mine; v.can_close = mine && b.status === 'open';
      for (const [i, s] of shares.sort((x, y) => x.at - y.at).entries()) {
        v.shares[i].yours = !!viewer && s.email === viewer.email;
        if (mine && ['due', 'declared'].includes(s.status)) { const way = await wayToPay(s.email); v.shares[i].pay = { link: way.link, note: way.note }; }
      }
      out.push(v);
    }
    return out.sort((x, y) => y.created - x.created);
  }
  // which verdicts on a solution were paid for, by the verifier's public id: [{ amount, by_name, by_uid }]
  async function paidVerdicts(caseId) {
    const m = new Map();
    for (const ptr of await under('C#' + caseId, 'VB#')) { const b = await raw(ptr.id); if (!b) continue; for (const s of await sharesOf(b.id)) if (s.uid) m.set(s.uid, [...(m.get(s.uid) || []), { amount: s.amount, by_name: b.by_name, by_uid: b.by_uid || null }]); }
    return m;
  }
  // every promise that still has room, newest first, and what stands on each solution
  const cases = async () => new Map((await list('CASE', { max: 5000 })).map((c) => [c.id, c]));
  async function open() {
    const cs = await cases();
    return (await list('VBOUNTY', { prefix: 'open#', max: 2000 })).filter((b) => isOpen(b, cs.get(b.case))).map((b) => show(b, cs.get(b.case), [])).sort((x, y) => y.created - x.created);
  }
  const moneyByCase = async () => { const m = new Map(); for (const b of await open()) m.set(b.case, (m.get(b.case) || 0) + b.amount); return m; };
  // what an account owes for verifications, and what it is owed
  async function mine(u) {
    const owe = [], owed = [];
    for (const ptr of await under('U#' + u.email, 'VB#')) { const b = await raw(ptr.id); if (!b) continue; const shares = await sharesOf(b.id); await sweep(b, shares); owe.push(show(b, await solution(b.case), shares)); }
    for (const ptr of await under('U#' + u.email, 'VS#')) { const b = await raw(ptr.id), s = b ? await get(b.pk, 'S#' + u.email) : null; if (s) await sweep(b, [s]); if (s) owed.push({ id: b.id, case: b.case, target: b.target, title: b.title, by_name: b.by_name, by_uid: b.by_uid || null, ...showShare(s) }); }
    return { owe: owe.sort((x, y) => y.created - x.created), owed: owed.sort((x, y) => y.verdict_at - x.verdict_at) };
  }
  // what goes on the public record of someone who promises: how their promises for verifications ended
  async function record(email) {
    const r = { standing: 0, called: 0, honoured: 0, lapsed: 0, disputed: 0 };
    for (const ptr of await under('U#' + email, 'VB#')) {
      const b = await raw(ptr.id);
      if (!b) continue;
      const shares = await sharesOf(b.id);
      await sweep(b, shares);
      if (b.status === 'open' && isOpen(b, await solution(b.case))) r.standing++;      // a promise on a solution that is verified or withdrawn can no longer be called
      for (const s of shares) r[{ due: 'called', declared: 'called', paid: 'honoured', lapsed: 'lapsed', disputed: 'disputed' }[s.status]]++;
    }
    return r;
  }
  return { post, close, collect, promisedBy, declare, confirm, dispute, onCase, paidVerdicts, open, moneyByCase, mine, record };
}
