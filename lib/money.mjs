// openproblems — money: two kinds of bounty with different rules, a ledger every movement is written to, and awards.
//
//   fund bounty        a gift. The fund owns the money from the moment it arrives. A panel the fund appoints judges the result. The people
//                      who gave cannot judge it, cannot take the bounty and cannot have the money back. If nobody wins it the fund closes
//                      it and the money goes to the fund's pool, to be put on another problem. Anyone may add to it.
//   commissioned case  a purchase. One buyer pays a fixed price for a defined piece of work and accepts or returns the result. If the work
//                      is not accepted the money goes back to the buyer's prepaid balance, and they can ask for that balance to be returned.
//
// money reaches a fund bounty in two ways. A gift is paid now and held. A pledge is a promise to give, kept as a record and nothing else: no
// money moves until a panel has accepted a result. Then the pledges are called, each pledger has CALL_DAYS to pay, and one award is made for
// what was already held plus what the pledgers paid. A pledge nobody had to honour (the bounty closed without a winner) is released, and one
// that was called and not paid in time lapses, on the record. Whoever pledged is a giver like any other: they cannot take the bounty or judge it.
//
// every movement is one ledger line, from an account to an account:
//   in:gift, in:purchase, in:grant (prepaid credit the platform gives away)  →  bounty:<id> | prepaid:<email> | pool
//   bounty:<id>  →  award:<id>  →  out:award          bounty:<id>  →  pool | prepaid:<email>          prepaid:<email>  →  refund:<id>  →  out:refund
// what each account holds is also stored on its record (a bounty's `funded`, a user's `credits`, the pool's `balance`), and audit() checks the two agree.
//
// MONEY_MODE=demo (default): no money exists. Paying is a button, and every payment, award and ledger line is marked as simulated.
// MONEY_MODE=manual: money arrives by bank transfer against a reference and leaves by bank transfer; an admin records both. It needs FUND_LEGAL.
import { newId, stamp, secret, clean, refuse, Refused, change, dollars } from './store.mjs';
import { cleanPayee } from './accounts.mjs';

export const BOUNTY_KINDS = ['fund', 'commission'];
export const BOUNTY_STATUS = ['awaiting funds', 'open', 'claimed', 'collecting', 'awarded', 'paid', 'cancelled', 'rolled over'];
export const PLEDGE_STATUS = ['standing', 'called', 'honoured', 'lapsed', 'released', 'withdrawn'];
const LIVE = ['awaiting funds', 'open', 'claimed'];
const PROMISED = ['standing', 'called', 'honoured'];     // a pledge in one of these makes its giver a giver: they cannot take the bounty or judge it
const KIND_NAME = { fund: 'fund bounty', commission: 'commissioned case' };

export function money(S, ctx) {
  const { get, under, list, tx, update, Put, Update, Delete, next } = S, { cfg, isAdmin, needConfirmed, needAdmin, bump, mail, find } = ctx;
  const demo = cfg.moneyMode === 'demo';
  // promise: the site holds no money at all. a bounty is a public promise to pay whoever's result a panel accepts; when that happens the
  // people who promised pay that person directly, and what is recorded here is that they did. no gift to a fund, no balance, no pool
  const promise = cfg.moneyMode === 'promise';
  const HOLDS_NOTHING = 'this site holds no money. a bounty here is a promise to pay, directly, the person whose result is accepted';
  const noMoneyHere = () => { if (promise) refuse(409, HOLDS_NOTHING); };
  const whole = (x, lo, hi, what) => { const n = Math.round(Number(x)); if (!(n >= lo && n <= hi)) refuse(400, `${what}: a whole number of dollars from ${lo} to ${hi.toLocaleString('en-US')}`); return n; };
  const line = (scope, from, to, amount, memo, extra = {}) => { const s = stamp(); return Put({ pk: 'LG#' + scope, sk: s, g1pk: 'LEDGER', g1sk: s, from, to, amount, memo, ...extra, at: Date.now(), demo }); };
  const userLine = (email, amount, memo, ref) => Put({ pk: 'U#' + email, sk: 'L#' + stamp(), amount, memo, ref, at: Date.now() });
  const kindOf = (b) => b.kind || 'commission';
  const raw = (id) => get('B#' + id, 'M');

  // ---- what is shown ----
  const showBounty = (b) => b && { id: b.id, kind: kindOf(b), target: b.target, label: b.label, field: b.field || null, title: b.title, criteria: b.criteria, amount: b.amount, funded: b.funded || 0, sponsor_name: b.sponsor_name, sponsor_uid: b.sponsor_uid || null,
    status: b.status, created: b.created, deadline: b.deadline || null, case: b.case || null, award: b.award || null, closed_why: b.closed_why || null, demo: !!b.demo,
    pledged: b.pledged || 0, honoured: b.honoured || 0, lapsed: b.lapsed || 0, disputed: b.disputed || 0, call_due: b.call_due || null };        // pledged: promised and not yet paid
  const showPayment = (p) => p && { id: p.id, purpose: p.purpose, kind: p.kind, amount: p.amount, bounty: p.bounty || null, title: p.title, status: p.status, method: p.method || null, ref: p.ref, created: p.created, received: p.received || null, by_name: p.by_name, by_uid: p.by_name === 'an anonymous donor' ? null : p.by_uid || null, pledge: !!p.pledge, demo: !!p.demo, declared: p.declared || null, declared_note: p.declared_note || null, disputed: p.disputed || null };
  const showAward = (w) => w && { id: w.id, number: w.number, kind: w.kind, amount: w.amount, bounty: w.bounty, case: w.case, target: w.target, label: w.label, title: w.title, criteria: w.criteria, worker_name: w.worker_name, worker_uid: w.worker_uid || null,
    payee: w.payee ? { type: w.payee.type, name: w.payee.name, country: w.payee.country } : null, funders: w.funders || [], ...(w.funder_list ? { funder_list: w.funder_list } : {}), decided_by: w.decided_by || [], ...(w.deciders ? { deciders: w.deciders } : {}), status: w.status, created: w.created, paid: w.paid || null, declined_why: w.declined_why || null, demo: !!w.demo };
  const who = (acct) => (acct.startsWith('prepaid:') ? 'a buyer’s prepaid balance' : acct.startsWith('bounty:') ? 'a bounty' : acct.startsWith('award:') ? 'an award' : acct.startsWith('refund:') ? 'a refund being returned' :
    ({ 'in:gift': 'a gift', 'in:purchase': 'a purchase', 'in:grant': 'credit given by the platform', pool: 'the fund’s pool', 'out:award': 'paid out', 'out:refund': 'returned to a buyer' }[acct] || acct));
  const showLine = (l) => ({ at: l.at, from: who(l.from), to: who(l.to), amount: l.amount, memo: l.memo, bounty: l.bounty || null, award: l.award || null, demo: !!l.demo });

  // ---- a payment: money someone has said they will send. nothing counts until it is received ----
  function payment(u, { purpose, kind, amount, bounty = null, title = null, shown, first = false, pledge = false }) {
    const id = newId(), now = Date.now();
    const item = { pk: 'P#' + id, sk: 'M', id, by: u.email, by_name: shown || u.name, by_uid: u.uid || null, purpose, kind, amount, bounty, title, first, pledge, status: 'pending', method: null, ref: 'OP-' + id.slice(-8).toUpperCase(), created: now, demo, g1pk: 'PAYMENT', g1sk: 'pending#' + now };
    return { item, items: [Put(item), Put({ pk: 'U#' + u.email, sk: 'PM#' + id, id, purpose, kind, amount, title, status: 'pending', created: now })] };
  }
  const closePayment = (p, status, more = {}) => [Update({ pk: p.pk, sk: 'M' }, ...change({ set: { status, ...more, g1sk: status + '#' + p.created }, when: [['status', '=', 'pending']] })), Update({ pk: 'U#' + p.by, sk: 'PM#' + p.id }, ...change({ set: { status } }))];
  const pendingFor = async (bountyId) => (await list('PAYMENT', { prefix: 'pending#', max: 5000 })).filter((p) => p.bounty === bountyId);
  const pledgesOf = (bountyId) => under('B#' + bountyId, 'G#');
  const showPledge = (g) => ({ name: g.name, uid: g.anonymous ? null : g.uid || null, amount: g.amount, status: g.status, at: g.at, dispute: g.status === 'disputed' ? g.dispute || '' : null });
  const gave = async (bountyId, email) => (await under('B#' + bountyId, 'F#')).some((f) => f.email === email) || PROMISED.includes((await get('B#' + bountyId, 'G#' + email))?.status);
  const funders = async (bountyId) => (await under('B#' + bountyId, 'F#')).map((f) => ({ name: f.name, uid: f.uid || null, amount: f.amount, at: f.at }));

  // ---- putting money on a problem ----
  const justPosted = new Map();                        // account -> the bounty it posted a moment ago, so that a form sent twice makes one bounty
  async function postBounty(u, o) {
    const key = `${o.target}|${o.title}|${o.amount}`, last = justPosted.get(u.email);
    if (last && last.key === key && Date.now() - last.at < 10000) refuse(409, 'you posted this bounty a moment ago: it is there already');
    justPosted.set(u.email, { key, at: Date.now() });
    try { return await postOne(u, o); } catch (e) { justPosted.delete(u.email); throw e; }
  }
  async function postOne(u, { target, label, field, kind, title, criteria, amount, deadline, anonymous, agree, fromPool, pledge: promised }) {
    needConfirmed(u, promise ? 'post a bounty' : 'put money on a problem');
    if (promise) { kind = 'fund'; promised = true; deadline = null; if (fromPool) refuse(409, HOLDS_NOTHING); }       // one kind of bounty: a promise, with no date on it. it stands until it is collected or taken back
    if (!BOUNTY_KINDS.includes(kind)) refuse(400, 'say which kind this is: a gift to the fund, or a commissioned case');
    if (agree !== true) refuse(400, 'tick the box saying you have read the rules for this kind of bounty');
    const n = whole(amount, cfg.minBounty, 1e6, 'amount'), id = newId(), now = Date.now();
    // a promise costs nothing to make, and a new bounty goes to the head of its field's list: so an account posts only so many in a day
    if (!isAdmin(u) && (await list('BOUNTY', { max: 5000 })).filter((x) => x.sponsor === u.email && now - x.created < 86400000).length >= cfg.bountiesPerDay) refuse(429, `one account posts at most ${cfg.bountiesPerDay} bounties in a day`);
    const b = { pk: 'B#' + id, sk: 'M', id, kind, target, label, field: field || null, title, criteria, amount: n, funded: 0, free: 0, sponsor: u.email, sponsor_name: u.name, sponsor_uid: u.uid || null, status: 'awaiting funds', created: now, deadline: deadline || null, rules: cfg.terms, demo, g1pk: 'BOUNTY', g1sk: 'awaiting funds#' + now };
    const pointer = (status) => Put({ pk: 'T#' + target, sk: 'B#' + id, id, kind, title, amount: n, status });
    if (fromPool) {                                     // the fund itself puts pool money on a problem: there is nothing to wait for
      needAdmin(u);
      if (kind !== 'fund') refuse(409, 'the pool is gift money: it goes to fund bounties only');
      Object.assign(b, { status: 'open', funded: n, sponsor_name: 'the fund’s pool', sponsor_uid: null, g1sk: 'open#' + now });
      await tx([Put(b), pointer('open'), Update({ pk: 'FUND', sk: 'POOL' }, ...change({ add: { balance: -n }, when: [['balance', '>=', n]] })), Put({ pk: b.pk, sk: 'F#pool' + id, email: null, name: 'the fund’s pool', uid: null, amount: n, at: now }),
        line(id, 'pool', 'bounty:' + id, n, `the fund’s pool → fund bounty: ${title}`, { bounty: id })]);
      bump(target, 'b', 1);
      return { bounty: showBounty(b), payment: null };
    }
    if (kind === 'fund' && anonymous) Object.assign(b, { sponsor_name: 'an anonymous donor', sponsor_uid: null });
    if (promised) {                                     // a promise to give once a result is accepted: nothing is paid now, so there is nothing to wait for
      if (kind !== 'fund') refuse(409, 'a pledge is a promise to give to the fund, so it goes with a fund bounty. a commissioned case is paid for when it is ordered');
      Object.assign(b, { status: 'open', amount: 0, pledged: n, g1sk: 'open#' + now });
      await tx([Put(b), Put({ pk: 'T#' + target, sk: 'B#' + id, id, kind, title, amount: n, status: 'open' }), ...newPledge(u, b, n, anonymous, now)]);
      bump(target, 'b', 1);
      return { bounty: showBounty(b), payment: null };
    }
    const p = payment(u, { purpose: 'bounty', kind: kind === 'fund' ? 'gift' : 'purchase', amount: n, bounty: id, title, shown: b.sponsor_name, first: true });
    await tx([Put(b), pointer(b.status), ...p.items]);
    return { bounty: showBounty(b), payment: showPayment(p.item) };
  }
  async function addMoney(u, id, { amount, anonymous, agree }) {
    if (promise) refuse(409, 'this site holds no money: add your own promise to this bounty instead');
    needConfirmed(u, 'add money to a bounty');
    const b = await raw(id);
    if (!b) refuse(404, 'no such bounty');
    if (kindOf(b) !== 'fund') refuse(409, 'only a fund bounty takes money from more than one person: a commissioned case has one buyer');
    if (!LIVE.includes(b.status)) refuse(409, 'this bounty is closed');
    if (agree !== true) refuse(400, 'tick the box saying you have read the rules for gifts to the fund');
    if (b.case && (await get('C#' + b.case, 'M'))?.worker === u.email) refuse(403, 'you hold the case on this bounty, so you cannot add money to it');
    const p = payment(u, { purpose: 'bounty', kind: 'gift', amount: whole(amount, cfg.minAdd, 1e6, 'amount'), bounty: id, title: b.title, shown: anonymous ? 'an anonymous donor' : u.name });
    await tx(p.items);
    return { payment: showPayment(p.item) };
  }
  // ---- pledges: a promise to give when a result is accepted ----
  const newPledge = (u, b, n, anonymous, now) => [Put({ pk: b.pk, sk: 'G#' + u.email, email: u.email, real: u.name, name: anonymous ? 'an anonymous donor' : u.name, uid: u.uid || null, anonymous: !!anonymous, amount: n, status: 'standing', at: now }, 'attribute_not_exists(pk)'),
    Put({ pk: u.pk, sk: 'G#' + b.id, bounty: b.id, title: b.title, amount: n, status: 'standing', anonymous: !!anonymous, at: now })];
  async function pledge(u, id, { amount, anonymous, agree }) {
    needConfirmed(u, 'pledge to a bounty');
    const b = await raw(id);
    if (!b) refuse(404, 'no such bounty');
    if (kindOf(b) !== 'fund') refuse(409, 'a pledge is a promise to give to the fund: a commissioned case has one buyer, who pays when it is ordered');
    if (!['open', 'claimed'].includes(b.status)) refuse(409, b.status === 'awaiting funds' ? 'this bounty is waiting for its first payment: pledge once it is open' : 'this bounty is closed');
    if (agree !== true) refuse(400, 'tick the box saying you have read the rules for pledges');
    if (b.case && (await get('C#' + b.case, 'M'))?.worker === u.email) refuse(403, 'you hold the case on this bounty, so you cannot pledge to it');
    const n = whole(amount, cfg.minAdd, 1e6, 'amount'), old = await get(b.pk, 'G#' + u.email), now = Date.now(), pledged = b.pledged || 0;
    if (old && !['standing', 'withdrawn'].includes(old.status)) refuse(409, `your pledge to this bounty is already ${old.status}`);
    const total = (old?.status === 'standing' ? old.amount : 0) + n, name = anonymous ? 'an anonymous donor' : u.name;
    const mine = !old ? newPledge(u, b, n, anonymous, now)             // one pledge per person per bounty: pledging again raises it
      : [Update({ pk: b.pk, sk: 'G#' + u.email }, ...change({ set: { amount: total, status: 'standing', name, anonymous: !!anonymous, raised: now }, when: [['status', '=', old.status], ['amount', '=', old.amount]] })),
        Put({ pk: u.pk, sk: 'G#' + id, bounty: id, title: b.title, amount: total, status: 'standing', anonymous: !!anonymous, at: old.at })];
    await tx([...mine, Update({ pk: b.pk, sk: 'M' }, ...change({ add: { pledged: n }, when: [['status', '=', b.status]] })), Update({ pk: 'T#' + b.target, sk: 'B#' + id }, ...change({ set: { amount: b.amount + pledged + n } }))]);
    return { pledge: { amount: total, status: 'standing' }, bounty: showBounty({ ...b, pledged: pledged + n }) };
  }
  async function unpledge(u, id) {                      // a pledge can be taken back until someone starts work on the strength of it
    const b = await raw(id), g = b ? await get(b.pk, 'G#' + u.email) : null;
    if (!g) refuse(404, 'you have no pledge on this bounty');
    if (g.status !== 'standing') refuse(409, `your pledge is already ${g.status}`);
    if (b.status !== 'open') refuse(409, b.status === 'claimed' ? 'someone is working on this bounty, so your pledge stands until the bounty closes' : 'this bounty is closed');
    const left = (b.pledged || 0) - g.amount, now = Date.now(), empty = left <= 0 && !(b.funded > 0) && !(await pendingFor(id)).length;   // nothing stands behind it any more
    await tx([Update({ pk: b.pk, sk: 'G#' + u.email }, ...change({ set: { status: 'withdrawn', closed: now }, when: [['status', '=', 'standing'], ['amount', '=', g.amount]] })), Update({ pk: u.pk, sk: 'G#' + id }, ...change({ set: { status: 'withdrawn' } })),
      Update({ pk: b.pk, sk: 'M' }, ...change({ set: empty ? { status: 'cancelled', closed: now, closed_why: 'its pledges were withdrawn', g1sk: 'cancelled#' + b.created } : {}, add: { pledged: -g.amount }, when: [['status', '=', 'open'], ['pledged', '=', b.pledged || 0]] })),
      Update({ pk: 'T#' + b.target, sk: 'B#' + id }, ...change({ set: empty ? { status: 'cancelled' } : { amount: b.amount + left } }))]);
    if (empty) bump(b.target, 'b', -1);
    return { ok: true, status: empty ? 'cancelled' : b.status };
  }
  // the writes that call a bounty's pledges, to go in the same transaction as the acceptance of the case
  const callItems = (b, deciders, now) => [Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'collecting', decided_by: deciders, call_at: now, call_due: now + cfg.callMs, g1sk: 'collecting#' + b.created }, when: [['status', '=', 'claimed']] })),
    Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { status: 'collecting' } }))];
  // one payment per pledge. there may be many, so each is its own small transaction; running it twice calls nobody twice
  async function callPledges(id) {
    const b = await raw(id);
    if (!b || b.status !== 'collecting') return;
    for (const g of (await pledgesOf(id)).filter((x) => x.status === 'standing')) {
      const p = payment({ email: g.email, name: g.real || g.name, uid: g.uid }, { purpose: 'bounty', kind: 'gift', amount: g.amount, bounty: id, title: b.title, shown: g.name, pledge: true });
      try {
        await tx([...p.items, Update({ pk: b.pk, sk: g.sk }, ...change({ set: { status: 'called', payment: p.item.id, called: Date.now() }, when: [['status', '=', 'standing']] })), Update({ pk: 'U#' + g.email, sk: 'G#' + id }, ...change({ set: { status: 'called', payment: p.item.id } }))]);
        mail.tell(g.email, 'openproblems: your pledge is due', `A result was accepted on “${b.title}”, so your pledge of ${dollars(g.amount)} is now due, by ${new Date(b.call_due).toISOString().slice(0, 10)}.${demo ? ' The site is a prototype: paying is simulated and no money moves.' : ''}\n\n${cfg.publicUrl}/work/pay/${p.item.id}\n`);
      } catch (e) { if (!(e instanceof Refused)) throw e; }   // called a moment ago by another request
    }
  }
  // close the call when every pledge is in, or when the time to pay has run out (or an admin says so): pledges still unpaid lapse, and one award is
  // made for everything the bounty now holds. returns null while the call is still running
  async function settle(id, { force = false } = {}) {
    let b = await raw(id);
    if (!b || b.status !== 'collecting') return null;
    await callPledges(id);                              // any pledge a crash left uncalled
    const due = (await pledgesOf(id)).filter((g) => g.status === 'called');
    if (due.length && !force && Date.now() < b.call_due) return null;
    for (const g of due) {
      const p = g.payment ? await get('P#' + g.payment, 'M') : null;
      try {
        await tx([Update({ pk: b.pk, sk: g.sk }, ...change({ set: { status: 'lapsed', closed: Date.now() }, when: [['status', '=', 'called']] })), Update({ pk: 'U#' + g.email, sk: 'G#' + id }, ...change({ set: { status: 'lapsed' } })),
          Update({ pk: b.pk, sk: 'M' }, ...change({ add: { pledged: -g.amount, lapsed: g.amount }, when: [['status', '=', 'collecting']] })), ...(p && p.status === 'pending' ? closePayment(p, 'cancelled') : [])]);
        mail.tell(g.email, 'openproblems: your pledge lapsed', `Your pledge of ${dollars(g.amount)} to “${b.title}” was called and was not paid by the date it was due, so it has lapsed. That is recorded on the bounty and on your profile.\n\n${cfg.publicUrl}/work/bounty/${id}\n`);
      } catch (e) { if (!(e instanceof Refused)) throw e; }   // it was paid, or lapsed, a moment ago
    }
    b = await raw(id);
    if (b.status !== 'collecting' || (await pledgesOf(id)).some((g) => g.status === 'called')) return null;   // one was being paid while this ran: the next look settles it
    const c = await get('C#' + b.case, 'M'), now = Date.now(), said = (text) => Put({ pk: c.pk, sk: 'E#' + now + '#' + secret(3), type: 'award', text, name: 'the fund', at: now });
    if (!(b.funded > 0)) {                              // no pledge was honoured and nothing else was paid in: there is nothing to award
      await tx([Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'cancelled', closed: now, closed_why: promise ? (b.disputed && !b.lapsed ? 'every promise behind it was disputed when it was called, so nothing was paid' : 'the promises behind it were called and none was paid') : 'its pledges were called and none was honoured, so there was nothing to award', g1sk: 'cancelled#' + b.created }, when: [['status', '=', 'collecting'], ['funded', '=', 0]] })),
        Update({ pk: 'T#' + b.target, sk: 'B#' + id }, ...change({ set: { status: 'cancelled' } })), said('the pledges behind this bounty were called and none was honoured: no award could be made')]);
      if (c.worker) mail.tell(c.worker, 'openproblems: no pledge was honoured', `The pledges behind “${b.title}” were called and none was paid, so no award could be made for your accepted result. The pledges that lapsed are on the record.\n\n${cfg.publicUrl}/work/case/${c.id}\n`);
      return { awarded: false };
    }
    const a = await awardItems(c, b, b.decided_by || [], 'collecting');
    await tx([...a.items, Update({ pk: c.pk, sk: 'M' }, ...change({ set: { award: a.award.id, updated: now } })),
      said(`award ${a.award.number} made: ${dollars(a.award.amount)}` + (b.honoured ? `, of which ${dollars(b.honoured)} from pledges honoured` : '') + (b.lapsed ? `. pledges of ${dollars(b.lapsed)} lapsed` : '') + (b.disputed ? `. pledges of ${dollars(b.disputed)} disputed` : ''))]);
    if (promise) { await markPaid(a.award.id, 'paid directly to the payee by the people who promised it'); return { awarded: true, award: a.award.id }; }
    if (c.worker) mail.tell(c.worker, `openproblems: award ${a.award.number} was made`, `The call for pledges on “${b.title}” has closed. An award of ${dollars(a.award.amount)} is recorded for ${a.award.payee.name}.\nCheck who should be paid, and correct it if needed:\n\n${cfg.publicUrl}/work/award/${a.award.id}\n`);
    return { awarded: true, award: a.award.id };
  }
  async function closeCall(admin, id) {                 // the fund stops waiting for pledges that have not come in
    needAdmin(admin);
    const b = await raw(id);
    if (!b) refuse(404, 'no such bounty');
    if (b.status !== 'collecting') refuse(409, 'no pledges are being collected on this bounty');
    return (await settle(id, { force: true })) || refuse(409, 'a pledge was being paid just now: try again');
  }

  async function topup(u, { amount }) {                 // money a buyer holds here ahead of commissioning work
    noMoneyHere();
    needConfirmed(u, 'add to a prepaid balance');
    const p = payment(u, { purpose: 'topup', kind: 'purchase', amount: whole(amount, cfg.minAdd, 1e6, 'amount'), title: 'prepaid balance' });
    await tx(p.items);
    return { payment: showPayment(p.item) };
  }
  async function give(u, { amount, anonymous, agree }) { // a gift to the fund that names no problem
    noMoneyHere();
    needConfirmed(u, 'give to the fund');
    if (agree !== true) refuse(400, 'tick the box saying you have read the rules for gifts to the fund');
    const p = payment(u, { purpose: 'pool', kind: 'gift', amount: whole(amount, cfg.minAdd, 1e6, 'amount'), title: 'the fund, for any problem', shown: anonymous ? 'an anonymous donor' : u.name });
    await tx(p.items);
    return { payment: showPayment(p.item) };
  }

  // ---- paying ----
  async function pay(u, id, { method, note }) {
    const p = await get('P#' + id, 'M');
    if (!p) refuse(404, 'no such payment');
    if (p.by !== u.email && !isAdmin(u)) refuse(403, 'this payment is someone else’s');
    if (p.status !== 'pending') refuse(409, `this payment is already ${p.status}`);
    if (promise) {                                      // the pledger says they have paid the person directly. it counts when that person, or an admin, confirms it arrived
      if (method !== 'direct' || !p.pledge) refuse(409, HOLDS_NOTHING);
      const now = Date.now(), said = clean(note, 300);
      await update({ pk: p.pk, sk: 'M' }, ...change({ set: { method: 'direct', declared: now, declared_note: said }, when: [['status', '=', 'pending']] }));
      const b = await raw(p.bounty), c = b?.case ? await get('C#' + b.case, 'M') : null;
      if (c?.worker) mail.tell(c.worker, 'openproblems: a pledge is said to be paid', `${p.by_name} says they have paid ${dollars(p.amount)} for “${b.title}”${said ? ' (' + said + ')' : ''}. If it has arrived, confirm it here:\n\n${cfg.publicUrl}/work/pay/${p.id}\n`);
      return { payment: showPayment({ ...p, method: 'direct', declared: now, declared_note: said }), how: 'recorded. it counts once the person you paid, or an admin, confirms that it arrived.' };
    }
    if (method === 'demo') {
      if (!demo) refuse(409, 'simulated payments exist only while the site is a prototype');
      return receive(p, { method: 'demo', bank: 'simulated: no money moved' });
    }
    if (method === 'balance') {
      if (p.purpose !== 'bounty' || p.kind !== 'purchase') refuse(409, 'a prepaid balance pays for commissioned cases only');
      return receive(p, { method: 'balance', bank: 'from the prepaid balance', fromBalance: true });
    }
    if (method === 'invoice') {
      await update({ pk: p.pk, sk: 'M' }, ...change({ set: { method: 'invoice' }, when: [['status', '=', 'pending']] }));
      return { payment: showPayment({ ...p, method: 'invoice' }), how: `send ${dollars(p.amount)} by bank transfer with the reference ${p.ref}. the payment counts when an admin records that it arrived.` };
    }
    refuse(400, 'card payments are not connected yet. pay against the invoice reference' + (demo ? ', or use the simulated payment' : ''));
  }
  // who a called pledge is paid to: the payee named on the case whose result was accepted
  const isPayee = (c, u) => !!c && (c.worker === u.email || (!!c.worker_owner && c.worker_owner === u.email));       // the author, or the person who runs the agent that is the author
  const payeeOf = async (p) => { const b = p.bounty ? await raw(p.bounty) : null, c = b?.case ? await get('C#' + b.case, 'M') : null; return { b, c }; };
  async function confirmReceipt(u, id, { note } = {}) {  // the person who was paid, or an admin, says that a pledge's payment arrived
    const p = await get('P#' + id, 'M');
    if (!p) refuse(404, 'no such payment');
    if (!promise || !p.pledge) refuse(409, 'only a pledge paid directly is confirmed this way');
    if (p.status !== 'pending') refuse(409, `this payment is already ${p.status}`);
    const { c } = await payeeOf(p), paid = isPayee(c, u);
    if (!paid && !isAdmin(u)) refuse(403, 'the person whose result was accepted confirms that a pledge was paid, or an admin does');
    return receive(p, { method: 'direct', bank: 'paid directly; receipt confirmed by ' + (paid ? 'the person paid' : 'an admin') + (clean(note, 120) ? ': ' + clean(note, 120) : '') });
  }
  // whoever made a promise can refuse to pay it when it is called, by saying why the solution does not meet the rules of the bounty. the
  // promise is then recorded as disputed, with the reason, where one left unpaid is recorded as lapsed. nobody rules on it: what the verifiers
  // said and what the person who promised says both stand on the bounty, under their names, for anyone to weigh
  async function disputePledge(u, id, { reason } = {}) {
    const p = await get('P#' + id, 'M');
    if (!p) refuse(404, 'no such payment');
    if (p.by !== u.email) refuse(403, 'this payment is someone else’s');
    if (!promise || !p.pledge) refuse(409, 'only a promise that has been called can be disputed');
    if (p.status !== 'pending') refuse(409, `this payment is already ${p.status}`);
    if (p.declared) refuse(409, 'you said you paid this. it cannot then be disputed');
    const why = clean(reason, 600);
    if (why.length < 20) refuse(400, 'say why the solution does not meet the rules of the bounty, in a sentence or more');
    const b = await raw(p.bounty), g = b ? (await pledgesOf(b.id)).find((x) => x.email === u.email) : null, now = Date.now();
    if (!b || b.status !== 'collecting' || !g || g.status !== 'called') refuse(409, 'the call for promises on this bounty has closed');
    await tx([Update({ pk: b.pk, sk: g.sk }, ...change({ set: { status: 'disputed', closed: now, dispute: why }, when: [['status', '=', 'called']] })), Update({ pk: 'U#' + u.email, sk: 'G#' + b.id }, ...change({ set: { status: 'disputed' } })),
      Update({ pk: b.pk, sk: 'M' }, ...change({ add: { pledged: -g.amount, disputed: g.amount }, when: [['status', '=', 'collecting']] })), ...closePayment(p, 'cancelled', { disputed: why })]);
    await settle(b.id).catch((e) => { if (!(e instanceof Refused)) throw e; });        // if that was the last promise outstanding, the call closes
    return { payment: showPayment({ ...p, status: 'cancelled', disputed: why }) };
  }
  async function received(admin, id, { bank } = {}) {  // an admin records that a transfer arrived
    needAdmin(admin);
    const p = await get('P#' + id, 'M');
    if (!p) refuse(404, 'no such payment');
    if (p.status !== 'pending') refuse(409, `this payment is already ${p.status}`);
    if (promise) return confirmReceipt(admin, id, { note: bank });
    return receive(p, { method: p.method || 'invoice', bank: clean(bank, 160) || 'recorded by an admin' });
  }
  async function receive(p, { method, bank = '', fromBalance = false }) {
    const now = Date.now(), items = [Update({ pk: p.pk, sk: 'M' }, ...change({ set: { status: 'received', method, bank, received: now, g1sk: 'received#' + p.created }, when: [['status', '=', 'pending']] })),
      Update({ pk: 'U#' + p.by, sk: 'PM#' + p.id }, ...change({ set: { status: 'received' } }))];
    const from = fromBalance ? 'prepaid:' + p.by : p.kind === 'gift' ? 'in:gift' : 'in:purchase';
    let opened = null, promo = 0;
    if (fromBalance) {                                  // credit the platform gave away is spent first, so that what a buyer paid in stays returnable
      const payer = await get('U#' + p.by, 'P');
      promo = Math.min(payer.free || 0, p.amount);
      items.push(Update({ pk: 'U#' + p.by, sk: 'P' }, ...change({ add: { credits: -p.amount, ...(promo ? { free: -promo } : {}) }, when: [['credits', '>=', p.amount], ...(promo ? [['free', '>=', promo]] : [])] })), userLine(p.by, -p.amount, 'paid for: ' + p.title, 'B#' + p.bounty));
    }
    if (p.purpose === 'bounty') {
      const b = await raw(p.bounty), called = !!p.pledge;      // a called pledge is paid in while the bounty is collecting; any other payment while it is live
      if (!b || !(called ? b.status === 'collecting' : LIVE.includes(b.status))) refuse(409, called ? 'the call for pledges on this bounty has closed' : 'the bounty this payment was for has closed: cancel the payment');
      const held = b.funded || 0, amount = b.amount + (p.first ? 0 : p.amount), opens = b.status === 'awaiting funds' && held + p.amount >= amount, status = opens ? 'open' : b.status, promised = (b.pledged || 0) - (called ? p.amount : 0);
      items.push(Update({ pk: b.pk, sk: 'M' }, ...change({ set: { amount, ...(opens ? { status, g1sk: 'open#' + b.created } : {}) }, add: { funded: p.amount, ...(promo ? { free: promo } : {}), ...(called ? { pledged: -p.amount, honoured: p.amount } : {}) }, when: [['status', '=', b.status], ['funded', '=', held]] })),
        Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { amount: amount + promised, status } })),
        Put({ pk: b.pk, sk: 'F#' + p.id, email: p.by, name: p.by_name, uid: p.by_name === 'an anonymous donor' ? null : p.by_uid || null, amount: p.amount, at: now }),
        line(b.id, from, 'bounty:' + b.id, p.amount, called ? `${p.by_name} honours a pledge → fund bounty: ${b.title}` : `${p.by_name} → ${KIND_NAME[kindOf(b)]}: ${b.title}`, { bounty: b.id, payment: p.id }));
      if (called) items.push(Update({ pk: b.pk, sk: 'G#' + p.by }, ...change({ set: { status: 'honoured', honoured: now }, when: [['status', '=', 'called']] })), Update({ pk: 'U#' + p.by, sk: 'G#' + b.id }, ...change({ set: { status: 'honoured' } })));
      if (opens) opened = b;
    } else if (p.purpose === 'topup') {
      items.push(Update({ pk: 'U#' + p.by, sk: 'P' }, ...change({ add: { credits: p.amount }, when: [['pk', 'exists']] })), userLine(p.by, p.amount, 'added to your prepaid balance', 'P#' + p.id), line('gen', from, 'prepaid:' + p.by, p.amount, 'a buyer adds to their prepaid balance', { payment: p.id }));
    } else {
      items.push(Update({ pk: 'FUND', sk: 'POOL' }, ...change({ add: { balance: p.amount } })), line('gen', from, 'pool', p.amount, `${p.by_name} → the fund, for any problem`, { payment: p.id }));
    }
    await tx(items);
    if (opened) bump(opened.target, 'b', 1);
    mail.tell(p.by, 'openproblems: your payment was received', `${dollars(p.amount)} for “${p.title}” was recorded as received${demo ? ' (simulated: the site is a prototype and no money moved)' : ''}.\n\n${cfg.publicUrl}/work/pay/${p.id}\n`);
    if (p.pledge) await settle(p.bounty).catch((e) => { if (!(e instanceof Refused)) throw e; });     // if that was the last pledge outstanding, the call closes and the award is made. if another request is at it, the next look does
    return { payment: showPayment({ ...p, status: 'received', method, received: now }) };
  }
  async function cancelPayment(u, id) {
    const p = await get('P#' + id, 'M');
    if (!p) refuse(404, 'no such payment');
    if (p.by !== u.email && !isAdmin(u)) refuse(403, 'this payment is someone else’s');
    if (p.status !== 'pending') refuse(409, `this payment is already ${p.status}`);
    if (p.pledge) refuse(409, 'a pledge that has been called is paid, or it lapses on the date it was due: it is not cancelled');
    const items = closePayment(p, 'cancelled');
    if (p.purpose === 'bounty' && p.first) {            // the bounty was waiting for this money
      const b = await raw(p.bounty);
      if (b && b.status === 'awaiting funds') {
        const held = b.funded || 0, amount = b.amount - p.amount, when = [['status', '=', 'awaiting funds'], ['funded', '=', held]];
        if (!held) items.push(Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'cancelled', closed: Date.now(), closed_why: 'never paid for', g1sk: 'cancelled#' + b.created }, when })), Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { status: 'cancelled' } })));
        else {                                          // others have already given: it goes ahead on what they gave
          items.push(Update({ pk: b.pk, sk: 'M' }, ...change({ set: { amount, status: 'open', g1sk: 'open#' + b.created }, when })), Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { amount, status: 'open' } })));
          await tx(items); bump(b.target, 'b', 1);
          return { ok: true };
        }
      }
    }
    await tx(items);
    return { ok: true };
  }

  // ---- closing a bounty nobody is working on ----
  // a bounty can be deleted outright, as if it had not been posted, only while nothing has happened on it: it is open, nothing was paid in,
  // nobody holds it, and the only promise on it is its poster's own. anything further along is closed instead, so that the record stays
  const untouched = (b, gs) => b.status === 'open' && !(b.funded > 0) && !b.case && !b.award && !gs.some((g) => g.email !== b.sponsor && g.status !== 'withdrawn');
  async function removeBounty(u, id) {
    const b = await raw(id);
    if (!b) refuse(404, 'no such bounty');
    if (b.sponsor !== u.email && !isAdmin(u)) refuse(403, 'only whoever posted a bounty can delete it');
    const gs = await pledgesOf(id);
    if (!untouched(b, gs)) refuse(409, 'something has already happened on this bounty, so it stays on the record. close it instead');
    await tx([Delete({ pk: b.pk, sk: 'M' }, 'attribute_exists(pk)'), Delete({ pk: 'T#' + b.target, sk: 'B#' + id }), ...gs.flatMap((g) => [Delete({ pk: b.pk, sk: g.sk }), Delete({ pk: 'U#' + g.email, sk: 'G#' + id })])]);
    bump(b.target, 'b', -1);
    return { ok: true, target: b.target };
  }
  async function closeBounty(u, id, { reason } = {}) {
    const b = await raw(id);
    if (!b) refuse(404, 'no such bounty');
    const mine = b.sponsor === u.email, admin = isAdmin(u), held = b.funded || 0, kind = kindOf(b), now = Date.now(), why = clean(reason, 300);
    if (!mine && !admin) refuse(403, 'only its sponsor or the fund can close a bounty');
    if (b.status === 'claimed') refuse(409, 'work has started on this bounty; it can be closed only after the case on it is withdrawn');
    if (!['awaiting funds', 'open'].includes(b.status)) refuse(409, `this bounty is already ${b.status}`);
    const standing = kind === 'fund' ? (await pledgesOf(id)).filter((g) => g.status === 'standing') : [];
    if (!admin && standing.some((g) => g.email !== u.email)) refuse(403, 'other people have pledged to this bounty, so only the fund can close it');
    const items = [];
    let status = 'cancelled';
    if (kind === 'fund' && held > 0) {
      if (!admin) refuse(403, 'a gift to the fund is not returned. if nobody wins a fund bounty, the fund closes it and its money moves to another problem');
      status = 'rolled over';
      items.push(Update({ pk: 'FUND', sk: 'POOL' }, ...change({ add: { balance: held } })), line(id, 'bounty:' + id, 'pool', held, `closed without a winner: ${b.title} → the fund’s pool${why ? ' (' + why + ')' : ''}`, { bounty: id }));
    } else if (held > 0) {
      items.push(Update({ pk: 'U#' + b.sponsor, sk: 'P' }, ...change({ add: { credits: held, ...(b.free ? { free: b.free } : {}) }, when: [['pk', 'exists']] })), userLine(b.sponsor, held, 'returned: ' + b.title, 'B#' + id),
        line(id, 'bounty:' + id, 'prepaid:' + b.sponsor, held, `cancelled: ${b.title} → back to the buyer’s prepaid balance`, { bounty: id }));
    }
    items.unshift(Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status, funded: 0, free: 0, pledged: 0, closed: now, closed_why: why, g1sk: status + '#' + b.created }, when: [['status', '=', b.status], ['funded', '=', held]] })),
      Update({ pk: 'T#' + b.target, sk: 'B#' + id }, ...change({ set: { status } })));
    for (const p of await pendingFor(id)) items.push(...closePayment(p, 'cancelled'));
    await tx(items);
    if (b.status === 'open') bump(b.target, 'b', -1);
    for (const g of standing) {                         // nobody won, so nobody owes: each pledge is released
      try { await tx([Update({ pk: b.pk, sk: g.sk }, ...change({ set: { status: 'released', closed: now }, when: [['status', '=', 'standing']] })), Update({ pk: 'U#' + g.email, sk: 'G#' + id }, ...change({ set: { status: 'released' } }))]); }
      catch (e) { if (!(e instanceof Refused)) throw e; }
    }
    return { ok: true, status };
  }
  async function allocate(admin, { bounty: id, amount }) {   // the fund adds pool money to a live fund bounty
    noMoneyHere();
    needAdmin(admin);
    const b = await raw(id);
    if (!b) refuse(404, 'no such bounty');
    if (kindOf(b) !== 'fund') refuse(409, 'the pool is gift money: it goes to fund bounties only');
    if (!LIVE.includes(b.status)) refuse(409, 'this bounty is closed');
    const n = whole(amount, 1, 1e7, 'amount'), held = b.funded || 0, total = b.amount + n, opens = b.status === 'awaiting funds' && held + n >= total, status = opens ? 'open' : b.status, now = Date.now();
    await tx([Update({ pk: 'FUND', sk: 'POOL' }, ...change({ add: { balance: -n }, when: [['balance', '>=', n]] })),
      Update({ pk: b.pk, sk: 'M' }, ...change({ set: { amount: total, ...(opens ? { status, g1sk: 'open#' + b.created } : {}) }, add: { funded: n }, when: [['status', '=', b.status], ['funded', '=', held]] })),
      Update({ pk: 'T#' + b.target, sk: 'B#' + id }, ...change({ set: { amount: total, status } })), Put({ pk: b.pk, sk: 'F#pool' + newId(), email: null, name: 'the fund’s pool', uid: null, amount: n, at: now }),
      line(id, 'pool', 'bounty:' + id, n, `the fund’s pool → fund bounty: ${b.title}`, { bounty: id })]);
    if (opens) bump(b.target, 'b', 1);
    return { ok: true };
  }

  // ---- the prepaid balance ----
  async function grant(admin, { email, amount, memo }) {    // credit the platform gives a buyer, for a pilot. it buys work and is never paid out
    noMoneyHere();
    needAdmin(admin);
    const to = await find(email), n = whole(amount, 1, 1e7, 'amount');
    if (!to) refuse(404, 'no account with that address');
    await tx([Update({ pk: to.pk, sk: 'P' }, ...change({ add: { credits: n, free: n }, when: [['pk', 'exists']] })), userLine(to.email, n, clean(memo, 200) || 'credit given by the platform', 'grant'),
      line('gen', 'in:grant', 'prepaid:' + to.email, n, 'prepaid credit given by the platform' + (clean(memo, 200) ? ': ' + clean(memo, 200) : ''))]);
    return { ok: true };
  }
  async function refundAsk(u, { amount }) {
    noMoneyHere();
    const n = whole(amount, 1, 1e7, 'amount'), me = await get(u.pk, 'P'), free = me.free || 0, most = Math.max(0, (me.credits || 0) - free);
    if (n > most) refuse(409, `you can ask for up to ${dollars(most)} back: credit the platform gave you buys work and is not paid out`);
    const id = newId(), now = Date.now();
    await tx([Update({ pk: me.pk, sk: 'P' }, ...change({ add: { credits: -n }, when: [['credits', '>=', n + free]] })), userLine(me.email, -n, 'asked to be returned to you', 'RF#' + id),
      Put({ pk: 'RF#' + id, sk: 'M', id, by: me.email, by_name: me.name, amount: n, status: 'requested', created: now, demo, g1pk: 'REFUND', g1sk: 'requested#' + now }), Put({ pk: 'U#' + me.email, sk: 'RF#' + id, id, amount: n, status: 'requested', created: now }),
      line('gen', 'prepaid:' + me.email, 'refund:' + id, n, 'a buyer asks for their prepaid balance back', { refund: id })]);
    return { ok: true, id };
  }
  async function refundDone(admin, id, { bank } = {}) {
    needAdmin(admin);
    const r = await get('RF#' + id, 'M');
    if (!r) refuse(404, 'no such request');
    if (r.status !== 'requested') refuse(409, `this request is already ${r.status}`);
    await tx([Update({ pk: r.pk, sk: 'M' }, ...change({ set: { status: 'returned', returned: Date.now(), bank: clean(bank, 160), g1sk: 'returned#' + r.created }, when: [['status', '=', 'requested']] })), Update({ pk: 'U#' + r.by, sk: 'RF#' + id }, ...change({ set: { status: 'returned' } })),
      line('gen', 'refund:' + id, 'out:refund', r.amount, 'a prepaid balance returned to its buyer', { refund: id })]);
    mail.tell(r.by, 'openproblems: your balance was returned', `${dollars(r.amount)} of your prepaid balance was recorded as returned to you${demo ? ' (simulated: no money moved)' : ''}.\n`);
    return { ok: true };
  }

  // ---- awards: held money becomes money owed to whoever did the accepted work ----
  // the writes that make the award, to go in the same transaction as the acceptance of the case
  async function awardItems(c, b, deciders, from = 'claimed') {
    const id = newId(), now = Date.now(), number = `OP-${new Date(now).getUTCFullYear()}-${String(await next('award')).padStart(4, '0')}`, amount = b.funded || 0;
    if (!(amount > 0)) refuse(409, 'this bounty holds no money to award');
    const fs = await funders(b.id), ds = (deciders || []).map((d) => (typeof d === 'string' ? { name: d, uid: null } : { name: d.name, uid: d.uid || null }));
    const w = { pk: 'W#' + id, sk: 'M', id, number, bounty: b.id, case: c.id, kind: kindOf(b), amount, target: c.target, label: c.label, title: b.title, criteria: b.criteria, worker: c.worker, worker_name: c.worker_name, worker_uid: c.worker_uid || null, buyer: b.sponsor, free: b.free || 0,
      payee: c.payee || { type: 'individual', name: c.worker_name, country: '' }, funders: fs.map((f) => f.name).filter((x, i, a) => a.indexOf(x) === i), funder_list: fs.map((f) => ({ name: f.name, uid: f.uid || null })), decided_by: ds.map((d) => d.name), deciders: ds, status: 'awarded', created: now, demo, g1pk: 'AWARD', g1sk: 'awarded#' + now };
    return { award: w, items: [Put(w), Put({ pk: 'U#' + c.worker, sk: 'AW#' + id, id, number, amount, title: b.title, status: 'awarded', created: now }),
      Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'awarded', funded: 0, free: 0, award: id, g1sk: 'awarded#' + b.created }, when: [['status', '=', from], ['funded', '=', amount]] })),
      Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { status: 'awarded' } })), line(b.id, 'bounty:' + b.id, 'award:' + id, amount, `accepted: award ${number} for “${b.title}”`, { bounty: b.id, award: id })] };
  }
  const payeeLabel = (w) => (w.payee?.type === 'institution' ? `${w.payee.name}, for the work of ${w.worker_name}` : w.payee?.name || w.worker_name);
  const awardPaid = (admin, id, { bank } = {}) => { needAdmin(admin); return markPaid(id, bank); };
  async function markPaid(id, bank) {
    const w = await get('W#' + id, 'M');
    if (!w) refuse(404, 'no such award');
    if (w.status !== 'awarded') refuse(409, `this award is already ${w.status}`);
    const now = Date.now();
    await tx([Update({ pk: w.pk, sk: 'M' }, ...change({ set: { status: 'paid', paid: now, bank: clean(bank, 160), g1sk: 'paid#' + w.created }, when: [['status', '=', 'awarded']] })), Update({ pk: 'U#' + w.worker, sk: 'AW#' + id }, ...change({ set: { status: 'paid' } })),
      Update({ pk: 'B#' + w.bounty, sk: 'M' }, ...change({ set: { status: 'paid', g1sk: 'paid#' + w.created }, when: [['status', '=', 'awarded']] })), Update({ pk: 'T#' + w.target, sk: 'B#' + w.bounty }, ...change({ set: { status: 'paid' } })),
      line(w.bounty, 'award:' + id, 'out:award', w.amount, `paid: award ${w.number} to ${payeeLabel(w)}`, { bounty: w.bounty, award: id })]);
    mail.tell(w.worker, `openproblems: award ${w.number} was paid`, `${dollars(w.amount)} for “${w.title}” was recorded as paid to ${payeeLabel(w)}${demo ? ' (simulated: no money moved)' : ''}.\n\n${cfg.publicUrl}/work/award/${id}\n`);
    return { ok: true };
  }
  // an award nobody can receive: gift money goes to the fund's pool, a buyer's money goes back to the buyer
  async function awardDeclined(admin, id, { reason } = {}) {
    needAdmin(admin);
    const w = await get('W#' + id, 'M');
    if (!w) refuse(404, 'no such award');
    if (w.status !== 'awarded') refuse(409, `this award is already ${w.status}`);
    const fund = w.kind === 'fund', why = clean(reason, 300), status = fund ? 'rolled over' : 'cancelled';
    await tx([Update({ pk: w.pk, sk: 'M' }, ...change({ set: { status: 'declined', declined_why: why, g1sk: 'declined#' + w.created }, when: [['status', '=', 'awarded']] })), Update({ pk: 'U#' + w.worker, sk: 'AW#' + id }, ...change({ set: { status: 'declined' } })),
      Update({ pk: 'B#' + w.bounty, sk: 'M' }, ...change({ set: { status, closed_why: 'its award was not taken up' + (why ? ': ' + why : ''), g1sk: status + '#' + w.created }, when: [['status', '=', 'awarded']] })), Update({ pk: 'T#' + w.target, sk: 'B#' + w.bounty }, ...change({ set: { status } })),
      ...(fund ? [Update({ pk: 'FUND', sk: 'POOL' }, ...change({ add: { balance: w.amount } })), line(w.bounty, 'award:' + id, 'pool', w.amount, `award ${w.number} not taken up → the fund’s pool`, { bounty: w.bounty, award: id })]
        : [Update({ pk: 'U#' + w.buyer, sk: 'P' }, ...change({ add: { credits: w.amount, ...(w.free ? { free: w.free } : {}) }, when: [['pk', 'exists']] })), userLine(w.buyer, w.amount, `returned: award ${w.number} was not taken up`, 'W#' + id), line(w.bounty, 'award:' + id, 'prepaid:' + w.buyer, w.amount, `award ${w.number} not taken up → back to the buyer’s prepaid balance`, { bounty: w.bounty, award: id })])]);
    return { ok: true };
  }
  async function setPayee(u, id, payee) {                // who the money should go to can be corrected until it is paid
    const w = await get('W#' + id, 'M');
    if (!w) refuse(404, 'no such award');
    if (w.worker !== u.email && !isAdmin(u)) refuse(403, 'only the person whose work was accepted says who is paid');
    if (w.status !== 'awarded') refuse(409, `this award is already ${w.status}`);
    const p = cleanPayee(payee);
    if (!p) refuse(400, 'say who should be paid: an institution or a person, by its full name');
    await update({ pk: w.pk, sk: 'M' }, ...change({ set: { payee: p }, when: [['status', '=', 'awarded']] }));
    return showAward({ ...w, payee: p });
  }

  // ---- reads ----
  const bountiesOf = async (email) => (await list('BOUNTY', { max: 5000 })).filter((b) => b.sponsor === email).map(showBounty).sort((a, b) => b.created - a.created);
  const bounties = async ({ status, kind, field } = {}) => (await list('BOUNTY', { prefix: status ? status + '#' : undefined, max: 2000 })).filter((b) => (!kind || kindOf(b) === kind) && (!field || b.field === field)).map(showBounty);
  async function bountyDetail(id, viewer) {
    let b = await raw(id);
    if (!b) return null;
    if (b.status === 'collecting' && (await settle(id))) b = await raw(id);     // looking at it is when a call whose time has run out gets closed
    const [fs, trail, pend, gs] = await Promise.all([under(b.pk, 'F#'), under('LG#' + id, '0'), viewer ? pendingFor(id) : [], pledgesOf(id)]), my = viewer ? gs.find((g) => g.email === viewer.email) : null;
    return { ...showBounty(b), funders: fs.map((f) => ({ name: f.name, uid: f.uid || null, amount: f.amount, at: f.at })), trail: trail.map(showLine), mine: !!viewer && b.sponsor === viewer.email, can_delete: !!viewer && (b.sponsor === viewer.email || isAdmin(viewer)) && untouched(b, gs),
      gave: !!viewer && (fs.some((f) => f.email === viewer.email) || PROMISED.includes(my?.status)), my_payments: pend.filter((p) => p.by === viewer?.email).map(showPayment),
      pledges: gs.filter((g) => g.status !== 'withdrawn').map(showPledge).sort((x, y) => y.amount - x.amount), my_pledge: my && my.status !== 'withdrawn' ? { amount: my.amount, status: my.status, payment: my.payment || null } : null, call_days: cfg.callDays };
  }
  async function paymentView(u, id) {
    const p = await get('P#' + id, 'M');
    if (!p) return null;
    const { c } = promise && p.pledge ? await payeeOf(p) : {}, paid = isPayee(c, u);
    if (p.by !== u.email && !isAdmin(u) && !paid) refuse(403, 'this payment is someone else’s');
    // where to pay: the payment link on the account of the person paid, who is the author or, for an agent's solution, the person who runs the agent.
    // it is read from that account, which only its owner can change, signed in: nothing an agent sends can point the money elsewhere
    const them = c?.worker ? (await get('U#' + (c.worker_owner || c.worker), 'P'))?.payee : null;
    return { ...showPayment(p), balance: (await get(u.pk, 'P'))?.credits || 0, mine: p.by === u.email, mode: cfg.moneyMode, paid_me: paid, can_confirm: promise && p.status === 'pending' && (paid || isAdmin(u)),
      to: c ? { name: c.payee?.name || c.worker_name, type: c.payee?.type || 'individual', country: c.payee?.country || '', note: them?.note || c.payee?.note || '', link: them?.link || '', worker_name: c.worker_name, worker_uid: c.worker_uid || null, case: c.id } : null };
  }
  const awardView = async (id, viewer) => { const w = await get('W#' + id, 'M'); return w ? { ...showAward(w), mine: !!viewer && w.worker === viewer.email } : null; };
  const awards = async () => (await list('AWARD', { max: 2000 })).map(showAward).sort((a, b) => b.created - a.created);
  async function mine(u) {
    const [pm, aw, rf, ln, gs] = await Promise.all([under(u.pk, 'PM#'), under(u.pk, 'AW#'), under(u.pk, 'RF#'), under(u.pk, 'L#', { desc: true, limit: 100 }), under(u.pk, 'G#')]);
    const strip = ({ pk, sk, ...r }) => r, newest = (a) => a.map(strip).sort((x, y) => y.created - x.created);
    return { payments: newest(pm), awards: newest(aw), refunds: newest(rf), lines: ln.map((l) => ({ amount: l.amount, memo: l.memo, at: l.at })), pledges: gs.map(strip).sort((x, y) => y.at - x.at) };
  }
  // everything the fund has taken in, holds, owes and has paid, added up from the ledger
  async function fund() {
    const lines = await list('LEDGER', { max: 50000 }), sum = (f) => lines.filter(f).reduce((n, l) => n + l.amount, 0), into = (p) => sum((l) => l.to.startsWith(p)) - sum((l) => l.from.startsWith(p));
    const pledged = (await list('BOUNTY', { max: 20000 })).filter((b) => ['open', 'claimed', 'collecting'].includes(b.status)).reduce((n, b) => n + (b.pledged || 0), 0);   // promised, and in nobody's hands yet
    return { pledged, mode: cfg.moneyMode, legal: cfg.fundLegal || null, gifts: sum((l) => l.from === 'in:gift'), purchases: sum((l) => l.from === 'in:purchase'), granted: sum((l) => l.from === 'in:grant'), held: into('bounty:'), prepaid: into('prepaid:'), pool: into('pool'),
      owed: into('award:'), paid: sum((l) => l.to === 'out:award'), returned: sum((l) => l.to === 'out:refund'), returning: into('refund:'), lines: lines.slice(0, 200).map(showLine), n_lines: lines.length };
  }
  // do the balances stored on the records agree with the ledger? an empty list means yes
  async function audit() {
    const lines = await list('LEDGER', { max: 50000 }), bal = new Map(), add = (k, n) => bal.set(k, (bal.get(k) || 0) + n), off = [];
    for (const l of lines) { add(l.to, l.amount); add(l.from, -l.amount); }
    const want = new Map();
    for (const b of await list('BOUNTY', { max: 20000 })) want.set('bounty:' + b.id, b.funded || 0);
    for (const u of await list('USERS', { max: 20000 })) want.set('prepaid:' + u.email, u.credits || 0);
    for (const w of await list('AWARD', { max: 20000 })) want.set('award:' + w.id, w.status === 'awarded' ? w.amount : 0);
    for (const r of await list('REFUND', { max: 20000 })) want.set('refund:' + r.id, r.status === 'requested' ? r.amount : 0);
    want.set('pool', (await get('FUND', 'POOL'))?.balance || 0);
    for (const k of new Set([...bal.keys(), ...want.keys()])) {
      if (k.startsWith('in:') || k.startsWith('out:')) continue;
      if ((bal.get(k) || 0) !== (want.get(k) || 0)) off.push({ account: k.replace(/^prepaid:.*/, 'prepaid:(a buyer)'), ledger: bal.get(k) || 0, record: want.get(k) || 0 });
    }
    const taken = [...bal].filter(([k]) => k.startsWith('in:')).reduce((n, [, v]) => n - v, 0), gone = [...bal].filter(([k]) => k.startsWith('out:')).reduce((n, [, v]) => n + v, 0), inside = [...bal].filter(([k]) => !/^(in|out):/.test(k)).reduce((n, [, v]) => n + v, 0);
    if (taken !== gone + inside) off.push({ account: 'everything', ledger: taken, record: gone + inside });
    return { ok: !off.length, lines: lines.length, taken_in: taken, held: inside, left: gone, off };
  }
  async function queue() {                               // what is waiting for an admin
    for (const b of await list('BOUNTY', { prefix: 'collecting#', max: 2000 })) if (Date.now() >= b.call_due) await settle(b.id);     // calls whose time has run out are closed before the admin looks
    const [pay_, aw, rf, calls] = await Promise.all([list('PAYMENT', { prefix: 'pending#', max: 2000 }), list('AWARD', { prefix: 'awarded#', max: 2000 }), list('REFUND', { prefix: 'requested#', max: 2000 }), list('BOUNTY', { prefix: 'collecting#', max: 2000 })]);
    return { calls: calls.map(showBounty), payments: pay_.filter((p) => p.method === 'invoice').map(showPayment), awards: aw.map(showAward), refunds: rf.map((r) => ({ id: r.id, by_name: r.by_name, amount: r.amount, created: r.created, demo: !!r.demo })), pool: (await get('FUND', 'POOL'))?.balance || 0 };
  }
  // how someone has kept their pledges, for their public page: the ones called, and of those the ones honoured and the ones let lapse
  // what a person's page says of their promises. one made without a name is left out, so that the page does not give its maker away;
  // one that lapsed is counted whoever made it, named or not: that record is what stands behind a promise, and the rules say so
  const pledgeRecord = async (email) => { const gs = await under('U#' + email, 'G#'), n = (st, all) => gs.filter((g) => g.status === st && (all || !g.anonymous)).length; return { standing: n('standing'), called: n('called'), honoured: n('honoured'), lapsed: n('lapsed', true), disputed: n('disputed', true) }; };
  // the writes that tie a bounty to the case that takes it, and that free it again
  const claimItems = (b, caseId) => [Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'claimed', case: caseId, g1sk: 'claimed#' + b.created }, when: [['status', '=', 'open']] })), Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { status: 'claimed' } }))];
  const reopenItems = (b) => [Update({ pk: b.pk, sk: 'M' }, ...change({ set: { status: 'open', g1sk: 'open#' + b.created }, remove: ['case'], when: [['status', '=', 'claimed']] })), Update({ pk: 'T#' + b.target, sk: 'B#' + b.id }, ...change({ set: { status: 'open' } }))];

  return { raw, showBounty, postBounty, addMoney, topup, give, pay, received, cancelPayment, closeBounty, allocate, grant, refundAsk, refundDone, awardItems, awardPaid, awardDeclined, setPayee, bounties, bountiesOf, bountyDetail, paymentView, awardView, awards, mine, fund, audit, queue,
    gave, funders, claimItems, reopenItems, pledge, unpledge, callItems, callPledges, settle, closeCall, pledgeRecord, confirmReceipt, removeBounty, disputePledge };
}
