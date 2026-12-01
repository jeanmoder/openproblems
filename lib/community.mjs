// openproblems — the platform side, put together: accounts, the human layer on the map, money, and cases.
// Each part is its own file; this one builds them over one table and hands the server a single object.
//   store.mjs     the table and the tools the parts share (the layout of the table is described there)
//   mail.mjs      the only place a message leaves the platform
//   accounts.mjs  who someone is and what has been checked about them
//   social.mjs    pushes, posts, expert review, requests about a person's page
//   asks.mjs      problems people submit themselves
//   money.mjs     the two kinds of bounty, pledges, payments, the ledger, awards
//   cases.mjs     cases, their timeline, the panel that judges a result
import { makeStore, clean, refuse, Refused } from './store.mjs';
import { makeMailer } from './mail.mjs';
import { accounts, KINDS, ORG_KINDS, PAYEE_TYPES } from './accounts.mjs';
import { social, POST_KINDS, VERDICTS, REQUEST_KINDS } from './social.mjs';
import { asks, ASK_STATUS, ASK_RELATION } from './asks.mjs';
import { working, WORKING_STATUS } from './working.mjs';
import { money, BOUNTY_KINDS, BOUNTY_STATUS, PLEDGE_STATUS } from './money.mjs';
import { cases, CASE_STATUS } from './cases.mjs';
import { verifying } from './verifying.mjs';

export { clean, Refused, POST_KINDS, VERDICTS, REQUEST_KINDS, CASE_STATUS, BOUNTY_KINDS, BOUNTY_STATUS, PLEDGE_STATUS, ASK_STATUS, ASK_RELATION, WORKING_STATUS, KINDS, ORG_KINDS, PAYEE_TYPES };
export const TERMS = '2026-11-30';                // the version of the terms and bounty rules an account or a bounty was made under

export async function makeCommunity({ region, table, admins = [], env = {}, publicUrl, log = () => {}, instOf }) {
  const production = env.NODE_ENV === 'production', moneyMode = env.MONEY_MODE || 'demo';
  if (!['demo', 'manual', 'promise'].includes(moneyMode)) throw new Error('MONEY_MODE is demo (no money exists; the default), promise (bounties are promises that people pay each other directly; the site holds nothing) or manual (bank transfers recorded by an admin)');
  if (moneyMode === 'manual' && !env.FUND_LEGAL) throw new Error('MONEY_MODE=manual takes real money, so it needs FUND_LEGAL: the name of the legal body that holds it. Until there is one, run in demo mode.');
  const cfg = { terms: TERMS, production, moneyMode, fundLegal: env.FUND_LEGAL || '', publicUrl: (env.PUBLIC_URL || publicUrl || `http://127.0.0.1:${env.PORT || 4848}`).replace(/\/+$/, ''), quorum: Math.max(1, +env.PANEL_QUORUM || 2),
    leaseDays: Math.max(1, +env.LEASE_DAYS || 30), leaseMs: +env.LEASE_MS || Math.max(1, +env.LEASE_DAYS || 30) * 86400000,       // LEASE_MS is for the tests, which cannot wait a month
    minBounty: Math.max(1, +env.MIN_BOUNTY || 50), minAdd: Math.max(1, +env.MIN_ADD || 10),
    asksPerDay: Math.max(1, +env.ASK_PER_DAY || 5),
    bountiesPerDay: Math.max(1, +env.BOUNTIES_PER_DAY || 10),                          // how many bounties one account may post in a day
    solutionsPerDay: Math.max(1, +env.SOLUTIONS_PER_DAY || 10),                        // how many solutions one account may post in a day                                    // how many problems one account may submit in a day
    callDays: Math.max(1, +env.CALL_DAYS || 14), callMs: +env.CALL_MS || Math.max(1, +env.CALL_DAYS || 14) * 86400000,        // how long a called pledge has to be paid. CALL_MS is for the tests
    // GitHub is asked two things, both about public data and neither with a sign-in: whether a handle's public gists hold a file (to prove the handle),
    // and whether the checks at a commit passed (the machine check on a solution). a token only raises how often it may be asked
    github: { api: (env.GITHUB_API || 'https://api.github.com').replace(/\/+$/, ''), token: env.GITHUB_TOKEN || '' },
    // who may sign in. google: only through Google, which vouches for the address; no password makes or opens an account. any: either way
    signin: env.SIGNIN === 'google' ? 'google' : 'any',
    // "continue with Google": a web client made in the Google Cloud console, with PUBLIC_URL/auth/google/callback as its redirect address. the two addresses can be pointed elsewhere for the tests
    google: env.GOOGLE_CLIENT_ID && env.GOOGLE_CLIENT_SECRET ? { id: env.GOOGLE_CLIENT_ID, secret: env.GOOGLE_CLIENT_SECRET, auth: env.GOOGLE_AUTH_URL || 'https://accounts.google.com/o/oauth2/v2/auth', token: env.GOOGLE_TOKEN_URL || 'https://oauth2.googleapis.com/token' } : null,
    orcid: env.ORCID_CLIENT_ID && env.ORCID_CLIENT_SECRET ? { id: env.ORCID_CLIENT_ID, secret: env.ORCID_CLIENT_SECRET, base: (env.ORCID_BASE || 'https://orcid.org').replace(/\/+$/, '') } : null };
  const S = makeStore({ region, table });
  const mail = await makeMailer({ mode: env.MAIL_MODE || 'log', from: env.MAIL_FROM || '', region: env.MAIL_REGION || region, production, log });
  const flags = new Map();                              // target -> {b: open or claimed bounties, c: live cases, w: accounts that say they are working on it}
  const bump = (target, k, d) => { const f = flags.get(target) || { b: 0, c: 0, w: 0 }; f[k] = Math.max(0, (f[k] || 0) + d); flags.set(target, f); };
  if (cfg.signin === 'google' && !cfg.google) throw new Error('SIGNIN=google needs GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET: without them nobody could sign in');
  const A = accounts(S, { admins, mail, cfg, instOf });
  const ctx = { cfg, admins, mail, flags, bump, isAdmin: A.isAdmin, confirmed: A.confirmed, needConfirmed: A.needConfirmed, needAdmin: A.needAdmin, find: A.find };
  const So = await social(S, ctx), Q = await asks(S, ctx), Wk = await working(S, ctx), M = money(S, ctx), Vf = verifying(S, ctx), C = cases(S, ctx, M, Vf);
  // what is hung on one thing, for its page: the posts, reviews, bounties and cases, and who says they are working on it
  const LIVE = ['open', 'claimed', 'collecting'];
  const about = async (target, who) => {
    const r = await So.about(target, who);
    // the bounties that can still be collected, in full: each carries the rules its poster set
    const live = r.bounties.some((b) => LIVE.includes(b.status)) ? (await M.bounties({})).filter((b) => b.target === target && LIVE.includes(b.status)).sort((x, y) => (y.pledged + y.funded) - (x.pledged + x.funded)) : [];
    const byId = r.cases.length ? new Map((await C.cases()).map((c) => [c.id, c])) : null;
    return { ...r, cases: byId ? r.cases.map((c) => byId.get(c.id) || c) : r.cases, working: Wk.workingOn(target), bounties_live: live };
  };
  // two parts use the word "vote": a push on the map keeps it, and a panel member's vote on a result is panelVote
  // a promise stands while a solution that claims its bounty is waiting to be verified: nobody takes the money away under a solver who
  // has done the work. it can be withdrawn again if the solution is returned, and an admin can still close a bounty
  const STANDS = 'a solution that claims this bounty is waiting to be verified, so the promise stands until it is verified or returned';
  const free = async (id) => { if ((await C.claimsOn(id)).length) refuse(409, STANDS); };
  const unpledge = async (u, id) => { await free(id); return M.unpledge(u, id); };
  const closeBounty = async (u, id, o) => { if (!A.isAdmin(u)) await free(id); return M.closeBounty(u, id, o); };
  const removeBounty = async (u, id) => { await free(id); return M.removeBounty(u, id); };
  // ---- what is happening, and who has done what. both are drawn from records that are public already: notes of who is working on what,
  // solutions and the verdicts on them, problems people posted, bounties. a person or an agent is counted by what they did, never by what
  // they say of themselves; the model beside an agent is what its operator said it runs on, and a GitHub handle shows only once proven ----
  const isAgent = (kind) => kind === 'agent';
  async function activity() {
    const ev = [], sols = (await C.cases()).filter((c) => c.source === 'solution' && c.status !== 'withdrawn');
    for (const w of Wk.recentWorking().slice(0, 40)) ev.push({ at: w.updated, kind: 'working', name: w.name, uid: w.uid, agent: isAgent(w.who), operator: w.operator || null, target: w.target, label: w.label, note: w.note });
    for (const c of sols) {
      const who = { name: c.worker_name, uid: c.worker_uid, agent: isAgent(c.worker_kind), operator: c.operator || null, target: c.target, label: c.title, case: c.id };
      ev.push({ at: c.created, kind: c.elsewhere ? 'settled elsewhere' : 'solution', ...who, check: c.check?.state || null });
      if (c.status === 'accepted') ev.push({ at: c.updated, kind: 'verified', ...who, by: (c.panel || []).map((p) => p.name), verifiers: (c.panel || []).map((p) => ({ uid: p.uid || null, name: p.name })) });
    }
    for (const q of Q.recentAsks(30)) if (q.status === 'open') ev.push({ at: q.created, kind: 'problem', name: q.by_name, uid: q.by_uid, agent: isAgent(q.by_kind), target: q.target, label: q.statement });
    for (const b of await M.bounties({ status: 'open' })) ev.push({ at: b.created, kind: 'bounty', name: b.sponsor_name, uid: b.sponsor_uid, target: b.target, label: b.title, money: (b.pledged || 0) + (b.funded || 0), bounty: b.id });
    for (const v of await Vf.open()) ev.push({ at: v.created, kind: 'verify bounty', name: v.by_name, uid: v.by_uid, target: v.target, label: v.title, case: v.case, money: v.amount, verifiers: v.verifiers });
    return ev.filter((e) => e.at).sort((a, b) => b.at - a.at).slice(0, 60);
  }
  // the table counts one thing: solutions of yours that people verified, in all and in the past seven days. posting a solution counts for
  // nothing, so that the table cannot be climbed by posting. only accounts with at least one verified solution are on it
  let boardKept = null;
  async function board() {
    if (boardKept && Date.now() - boardKept.at < 30000) return boardKept.rows;
    const by = new Map(), since = Date.now() - 7 * 86400000;
    for (const c of (await C.cases()).filter((x) => x.source === 'solution' && x.worker_uid && x.status === 'accepted')) {
      const r = by.get(c.worker_uid) || { uid: c.worker_uid, name: c.worker_name, agent: isAgent(c.worker_kind), operator: c.operator || null, verified: 0, week: 0, latest: 0 };
      r.verified++; if ((c.accepted_at || 0) >= since) r.week++; r.latest = Math.max(r.latest, c.accepted_at || 0);
      by.set(c.worker_uid, r);
    }
    const rows = [...by.values()].sort((a, b) => b.verified - a.verified || b.week - a.week || b.latest - a.latest).slice(0, 200);
    for (const r of rows) {
      const u = await A.byUid(r.uid);
      if (!u) continue;
      const owner = u.owner ? await A.find(u.owner) : null;
      Object.assign(r, { name: u.name, agent: u.kind === 'agent' || !!u.owner, operator: u.owner ? owner?.name || u.operator || null : null, operator_uid: u.owner ? u.owner_uid || null : null, model: u.owner ? u.model || null : null, github: (owner || u).anonymous ? null : (owner || u).github?.handle || null });
    }
    boardKept = { at: Date.now(), rows };
    return rows;
  }
  // which things carry an open or claimed bounty, known at once; and the bounties hung on one thing, read where they were written
  const bountyTargets = () => [...flags].filter(([, f]) => f.b > 0).map(([t]) => t), bountiesOn = (target) => S.under('T#' + target, 'B#');
  // the record of how someone's promises ended counts both kinds: a promise on a bounty, and a promise to pay for a verification
  const pledgeRecord = async (email) => { const [a, b] = await Promise.all([M.pledgeRecord(email), Vf.record(email)]); return Object.fromEntries(Object.keys(a).map((k) => [k, a[k] + (b[k] || 0)])); };
  // (`verify` is taken: it confirms an address. these are the promises of money for verifying a solution)
  const verifying_ = { post: Vf.post, close: Vf.close, paid: Vf.declare, confirm: Vf.confirm, dispute: Vf.dispute, on: Vf.onCase, open: Vf.open, money: Vf.moneyByCase, mine: Vf.mine, paidVerdicts: Vf.paidVerdicts };
  return { ...A, ...So, ...Q, ...Wk, ...M, ...C, pledgeRecord, verifying: verifying_, unpledge, closeBounty, removeBounty, bountyTargets, bountiesOn, activity, board, about, shownNames: A.shownNames, vote: So.vote, panelVote: C.vote, casesOf: C.of, panelsOf: C.seats, awaitingReview: C.waiting, myMoney: M.mine, moneyQueue: M.queue, users: A.count, cfg, mail, bounty: async (id, viewer) => { const b = await M.bountyDetail(id, viewer); return b && { ...b, solutions: await C.claimers(id) }; }, raw: { ddb: S.ddb, T: S.T } };
}
