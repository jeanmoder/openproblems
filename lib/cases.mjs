// openproblems — cases: one worker owns a problem end to end, on a visible timeline, and somebody other than the worker judges the result.
//
// who judges depends on whose money is at stake:
//   a case on a fund bounty        its panel, and nobody else: reviewers the fund appoints, none of whom gave money to the bounty or holds the case.
//                                  two votes to accept (PANEL_QUORUM) and none to return accepts the result; one vote to return sends it back.
//   a case on a commissioned case  the buyer (or an admin). a panel may be appointed, and its votes are then advice.
//   a case with no bounty          an admin, or a panel if one is appointed.
// a worker who takes a bounty holds it for LEASE_DAYS after their last step; after that, the next person to take it may.
import { newId, secret, clean, refuse, Refused, change } from './store.mjs';
import { cleanPayee } from './accounts.mjs';

export const CASE_STATUS = ['triaged', 'scoped', 'in progress', 'result submitted', 'in review', 'accepted', 'returned', 'withdrawn'];
export const NEXT = { triaged: ['scoped', 'withdrawn'], scoped: ['in progress', 'withdrawn'], 'in progress': ['result submitted', 'withdrawn'], 'result submitted': ['in review', 'returned'],
  'in review': ['accepted', 'returned'], returned: ['in progress', 'result submitted', 'withdrawn'], accepted: [], withdrawn: [] };
const WITH_WORKER = ['scoped', 'in progress', 'returned'];        // stages where the next step is the worker's
const pad = (n) => String(n).padStart(3, '0');

export function cases(S, ctx, M, Vf) {
  const { get, under, list, tx, update, put, Put, Update } = S, { cfg, isAdmin, confirmed, needConfirmed, needAdmin, bump, mail, find } = ctx;
  const LEASE = cfg.leaseMs;
  const caseOf = (id) => get('C#' + id, 'M');
  const showCase = (c) => c && { id: c.id, target: c.target, label: c.label, title: c.title, status: c.status, source: c.source, worker_name: c.worker_name || null, worker_kind: c.worker_kind || null, worker_uid: c.worker_uid || null, operator: c.operator || null, bounty: c.bounty || null, claims: c.claims || null, solution: c.solution ? { summary: c.solution.summary, links: c.solution.links || [] } : null, elsewhere: !!c.elsewhere, accepted_at: c.status === 'accepted' ? c.accepted_at || c.updated || null : null, check: c.check ? { url: c.check.url, state: c.check.state, runs: c.check.runs || 0, at: c.check.at || null } : null,
    approach: c.approach, deliverable: c.deliverable, verification: c.verification, effort: c.effort, needs: c.needs, risk: c.risk, tractability: c.tractability, draft: !!c.outreach, field: c.field, created: c.created, updated: c.updated,
    round: c.round || 0, panel: (c.panel || []).map((p) => ({ name: p.name, uid: p.uid || null, inst: p.inst || null })), payee: c.payee ? { type: c.payee.type, name: c.payee.name, country: c.payee.country } : null, award: c.award || null };
  const event = (c, now, type, text, name, uid) => Put({ pk: c.pk, sk: 'E#' + now + '#' + secret(3), type, text, name, ...(uid ? { uid } : {}), at: now });      // the suffix keeps two steps in the same millisecond apart
  const move = (c, status, now, extra = {}) => [Update({ pk: c.pk, sk: 'M' }, ...change({ set: { status, g1sk: status + '#' + c.created, updated: now, ...(status === 'accepted' ? { accepted_at: now } : {}), ...extra }, when: [['status', '=', c.status]] })), Update({ pk: 'T#' + c.target, sk: 'D#' + c.id }, ...change({ set: { status } }))];

  // a holder who has gone quiet loses the bounty: their case is withdrawn and the bounty is open again
  async function lapse(b) {
    const c = b.case ? await caseOf(b.case) : null, now = Date.now();
    if (!c || !WITH_WORKER.includes(c.status) || now - (c.lease || c.updated) < LEASE) return b;
    await tx([...move(c, 'withdrawn', now), event(c, now, 'status', `no step from the worker in ${cfg.leaseDays} days: the case lapsed and the bounty is open again → withdrawn`, 'the platform'), ...M.reopenItems(b)]);
    bump(c.target, 'c', -1);
    return M.raw(b.id);
  }
  async function openCase(u, { target, label, title, bountyId, plan = {}, source = 'user', field, payee, agree }) {
    const id = newId(), now = Date.now(), status = u ? 'scoped' : 'triaged';
    const c = { pk: 'C#' + id, sk: 'M', id, target, label, title, status, source, worker: u ? u.email : null, worker_name: u ? u.name : null, worker_kind: u ? u.kind : null, worker_uid: u?.uid || null, bounty: bountyId || null, field: field || null, ...plan,
      round: 0, lease: now, created: now, updated: now, g1pk: 'CASE', g1sk: status + '#' + now };
    const rest = () => [Put({ pk: 'T#' + target, sk: 'D#' + id, id, title, status, worker_name: c.worker_name, source }), event(c, now, 'opened', source === 'ai-triage' ? 'put forward by an AI triage pass; not yet reviewed by a person' : 'case opened', u ? u.name : 'triage', u ? u.uid : null)];
    if (!bountyId) { await tx([Put(c), ...rest()]); bump(target, 'c', 1); return showCase(c); }
    needConfirmed(u, 'take a bounty');
    if (agree !== true) refuse(400, 'tick the box saying you have read the rules for people who take bounties');
    let b = await M.raw(bountyId);
    if (!b) refuse(404, 'no such bounty');
    if (b.target !== target) refuse(409, 'that bounty is on a different problem');
    if (b.status === 'claimed') b = await lapse(b);
    if (b.status !== 'open') refuse(409, b.status === 'claimed' ? `someone holds that bounty. it is freed if they take no step for ${cfg.leaseDays} days` : `that bounty is not open: it is ${b.status}`);
    if (b.sponsor === u.email || await M.gave(b.id, u.email)) refuse(403, 'you put money on this bounty, so you cannot be the one who wins it');
    c.payee = cleanPayee(payee) || u.payee || null; c.rules = cfg.terms;
    await tx([Put(c), ...rest(), ...M.claimItems(b, id)]);
    bump(target, 'c', 1);
    const sponsor = await find(b.sponsor);
    if (sponsor) mail.tell(sponsor.email, 'openproblems: someone took your bounty', `${u.name} took “${b.title}” and opened a case on it.\n\n${cfg.publicUrl}/work/case/${id}\n`);
    return showCase(c);
  }
  const all = async (status) => (await list('CASE', { prefix: status ? status + '#' : undefined, max: 5000 })).map(showCase);
  async function caseDetail(id) {
    let c = await caseOf(id);
    if (!c) return null;
    if (c.status === 'accepted' && c.bounty && !c.award && (await M.raw(c.bounty))?.status === 'collecting' && (await M.settle(c.bounty))) c = await caseOf(id);   // a call whose time has run out is closed when someone looks
    const [ev, votes, b] = await Promise.all([under(c.pk, 'E#'), c.round ? under(c.pk, `RV#${pad(c.round)}#`) : [], c.bounty ? M.raw(c.bounty) : null]);
    // the fields that start with _ are for the server to work out what the viewer may do; they are never sent out
    const claimed = !c.bounty && c.claims ? await M.raw(c.claims) : null;
    return { ...showCase(c), solution_body: c.solution?.body || null, claims_detail: M.showBounty(claimed), events: ev.sort((x, y) => x.at - y.at).map((e) => ({ type: e.type, text: e.text, name: e.name, uid: e.uid || null, at: e.at })), votes: votes.map((v) => ({ verdict: v.verdict, note: v.note, name: v.name, uid: v.uid || null, at: v.at })),
      bounty_detail: M.showBounty(b), _outreach: c.outreach || null, _worker: c.worker, _owner: c.worker_owner || null, _claims_sponsor: claimed?.sponsor || null, _panel: (c.panel || []).map((p) => p.email), _sponsor: b?.sponsor || null, _voters: votes.map((v) => v.sk.slice(v.sk.lastIndexOf('#') + 1)) };
  }

  // the acceptance of a case, with the award if money is held for it
  async function accept(c, b, now, deciders, items) {
    if (b && b.status === 'claimed') {
      if (!c.worker) refuse(409, 'no worker to pay');
      if ((b.pledged || 0) > 0) {                        // pledges stand behind this bounty: they are called now, and the award is made once they are in
        await tx([...items, ...move(c, 'accepted', now), ...M.callItems(b, deciders, now)]);
        bump(c.target, 'c', -1); bump(b.target, 'b', -1);
        await M.callPledges(b.id);
        mail.tell(c.worker, 'openproblems: your result was accepted', `“${c.title}” was accepted. Pledges of $${b.pledged.toLocaleString('en-US')} stand behind it; they have been called and are due within ${cfg.callDays} days. The award is made when they are in, for what was already paid in plus what the pledgers pay.\n\n${cfg.publicUrl}/work/case/${c.id}\n`);
        return;
      }
      const a = await M.awardItems(c, b, deciders);
      await tx([...items, ...move(c, 'accepted', now, { award: a.award.id }), ...a.items]);
      bump(c.target, 'c', -1); bump(b.target, 'b', -1);
      mail.tell(c.worker, `openproblems: your result was accepted (award ${a.award.number})`, `“${c.title}” was accepted. An award of $${a.award.amount.toLocaleString('en-US')} is recorded for ${a.award.payee.name}.\nCheck who should be paid, and correct it if needed:\n\n${cfg.publicUrl}/work/award/${a.award.id}\n`);
    } else { await tx([...items, ...move(c, 'accepted', now)]); bump(c.target, 'c', -1); }
  }

  async function caseEvent(u, id, { type, text, status }) {
    const c = await caseOf(id);
    if (!c) refuse(404, 'no such case');
    const admin = isAdmin(u), now = Date.now(), b = c.bounty ? await M.raw(c.bounty) : null, fund = !!b && (b.kind || 'commission') === 'fund', sponsor = !!b && b.sponsor === u.email, mine = c.worker === u.email, onPanel = (c.panel || []).some((p) => p.email === u.email);
    if (type === 'claim') {                              // take an unowned (triaged) case
      if (c.worker) refuse(409, 'someone already holds this case');
      await update({ pk: c.pk, sk: 'M' }, 'set worker = :w, worker_name = :n, worker_kind = :k, worker_uid = :u, updated = :t, lease = :t', { ':w': u.email, ':n': u.name, ':k': u.kind, ':u': u.uid || null, ':t': now, ':null': null }, null, 'attribute_not_exists(worker) or worker = :null');
      await put({ pk: c.pk, sk: 'E#' + now + '#' + secret(3), type: 'claimed', text: clean(text, 2000) || 'took the case', name: u.name, uid: u.uid, at: now });
      await update({ pk: 'T#' + c.target, sk: 'D#' + id }, 'set worker_name = :n', { ':n': u.name });
      return caseDetail(id);
    }
    if (!mine && !admin && !sponsor && !onPanel) refuse(403, 'only the case worker, the bounty sponsor, the panel or an admin can add to this case');
    const note = event(c, now, status ? 'status' : (['note', 'scope', 'outreach', 'result', 'review'].includes(type) ? type : 'note'), clean(text, 4000) + (status ? ` → ${status}` : ''), u.name, u.uid);
    if (!status) {
      await tx([note, ...(mine ? [Update({ pk: c.pk, sk: 'M' }, ...change({ set: { lease: now, updated: now } }))] : [])]);
      return caseDetail(id);
    }
    // a solution's author can take it back for as long as it is not verified, also while it waits for verifiers or is with them
    const may = [...(NEXT[c.status] || []), ...(c.source === 'solution' && mine && ['result submitted', 'in review'].includes(c.status) ? ['withdrawn'] : [])];
    if (!may.includes(status)) refuse(409, `a case that is "${c.status}" cannot become "${status}"`);
    if (['accepted', 'returned'].includes(status)) {
      if (fund) refuse(403, 'a fund bounty is judged by its panel: their votes accept or return the result, not the sponsor, the worker or an admin');
      if (!(admin || sponsor)) refuse(403, 'the sponsor or an admin accepts or returns the work, not the worker');
    }
    if (status === 'in review' && !(admin || sponsor || onPanel)) refuse(403, 'whoever will judge the result takes it into review, not the worker');
    // a buyer who has sent a result back may close the case, which reopens their bounty so it can be cancelled and the money returned
    if (['scoped', 'in progress', 'result submitted', 'withdrawn'].includes(status) && !(mine || admin || (status === 'withdrawn' && sponsor && !fund && c.status === 'returned'))) refuse(403, 'the case worker moves the case forward; a buyer may close a case only after sending its result back');
    if (status === 'accepted') { await accept(c, b, now, [u.name], [note]); return caseDetail(id); }
    const extra = { ...(mine ? { lease: now } : {}), ...(status === 'result submitted' ? { round: (c.round || 0) + 1 } : {}) };
    if (status === 'withdrawn' && b && b.status === 'claimed') { await tx([note, ...move(c, status, now, extra), ...M.reopenItems(b)]); bump(c.target, 'c', -1); return caseDetail(id); }   // the work stops: the bounty is open for someone else
    await tx([note, ...move(c, status, now, extra)]);
    if (status === 'withdrawn') bump(c.target, 'c', -1);
    if (status === 'result submitted') for (const to of new Set([b?.sponsor, ...(c.panel || []).map((p) => p.email)].filter(Boolean))) mail.tell(to, 'openproblems: a result was submitted', `${c.worker_name} submitted a result on “${c.title}”.\n\n${cfg.publicUrl}/work/case/${id}\n`);
    if (status === 'returned' && c.worker) mail.tell(c.worker, 'openproblems: your result was returned', `The result on “${c.title}” was returned with this note:\n\n${clean(text, 4000)}\n\n${cfg.publicUrl}/work/case/${id}\n`);
    return caseDetail(id);
  }

  // ---- the panel ----
  async function panel(admin, id, { email, remove }) {
    needAdmin(admin);
    const c = await caseOf(id);
    if (!c) refuse(404, 'no such case');
    const who = await find(email), now = Date.now();
    if (!who) refuse(404, 'no account with that address');
    let seats = c.panel || [];
    if (remove) seats = seats.filter((p) => p.email !== who.email);
    else {
      if (!who.reviewer) refuse(409, 'that account is not a reviewer: give it the role first');
      if (!confirmed(who)) refuse(409, 'that account has not confirmed its address');
      if (who.email === c.worker) refuse(409, 'the worker cannot judge their own case');
      const b = c.bounty ? await M.raw(c.bounty) : null;
      if (b && (b.sponsor === who.email || await M.gave(b.id, who.email))) refuse(409, 'someone who put money on this bounty cannot judge it');
      if (seats.some((p) => p.email === who.email)) return caseDetail(id);
      if (seats.length >= 7) refuse(409, 'a panel has at most seven members');
      seats = [...seats, { email: who.email, name: who.name, uid: who.uid || null }];
    }
    await tx([Update({ pk: c.pk, sk: 'M' }, ...change({ set: { panel: seats, updated: now } })), event(c, now, 'panel', remove ? `${who.name} left the panel` : `${who.name} was appointed to the panel`, admin.name)]);
    if (!remove) mail.tell(who.email, 'openproblems: you were appointed to a panel', `You were asked to judge the result on “${c.title}”. If you have a conflict of interest, say so and step aside.\n\n${cfg.publicUrl}/work/case/${id}\n`);
    return caseDetail(id);
  }
  async function vote(u, id, { verdict, note, conflict }) {
    const c = await caseOf(id);
    if (!c) refuse(404, 'no such case');
    if (!(c.panel || []).some((p) => p.email === u.email)) refuse(403, 'only the panel appointed for this case votes on it');
    needConfirmed(u, 'judge a result');
    if (!['result submitted', 'in review'].includes(c.status)) refuse(409, 'there is no submitted result to judge');
    if (!['accept', 'return'].includes(verdict)) refuse(400, 'vote to accept the result or to return it');
    if (conflict !== false) refuse(400, 'say whether you have a conflict of interest. a reviewer who has one steps aside: ask the fund to appoint someone else');
    const why = clean(note, 3000);
    if (why.length < 20) refuse(400, 'say in a sentence or two what you checked and what you found');
    const b = c.bounty ? await M.raw(c.bounty) : null, claimed = !c.bounty && c.claims ? await M.raw(c.claims) : null, now = Date.now(), round = c.round || 1;
    if (c.worker === u.email || (c.worker_owner && c.worker_owner === u.email)) refuse(403, 'the worker cannot judge their own case');
    for (const x of [b, claimed]) if (x && (x.sponsor === u.email || await M.gave(x.id, u.email))) refuse(403, 'you put money on this bounty, so you cannot judge it');
    if (c.source === 'solution' && await Vf.promisedBy(c.id, u.email)) refuse(403, 'you promised money for verifying this solution, so you cannot be one of its verifiers');
    const reading = c.status === 'result submitted';
    await tx([Put({ pk: c.pk, sk: `RV#${pad(round)}#${u.email}`, round, verdict, note: why, name: u.name, uid: u.uid || null, at: now }), event(c, now, 'review', `${verdict === 'accept' ? 'votes to accept' : 'votes to return'}: ${why}`, u.name, u.uid),
      ...(reading ? move(c, 'in review', now) : [])]);
    // money promised for verifying this solution is now due to this verifier, whatever the verdict was (lib/verifying.mjs)
    if (c.source === 'solution') await Vf.collect(c, u, now);
    const decides = !b || (b.kind || 'commission') === 'fund';          // on a commissioned case the buyer decides, and the panel advises
    if (!decides) return caseDetail(id);
    const votes = await under(c.pk, `RV#${pad(round)}#`), yes = votes.filter((v) => v.verdict === 'accept'), no = votes.filter((v) => v.verdict === 'return'), cur = { ...c, status: 'in review' };
    // a solution, which anyone qualified may take on to verify, is decided by a margin, so that no one account decides it alone: verified when
    // `quorum` more verifiers say it holds than say it does not, and sent back when as many more say it does not. a case judged by a panel that
    // was appointed keeps the older rule: `quorum` for it and nobody against, and one against returns it
    const open = c.source === 'solution', goesBack = open ? no.length - yes.length >= cfg.quorum : no.length > 0, passes = open ? yes.length - no.length >= cfg.quorum : !no.length && yes.length >= cfg.quorum;
    try {
      if (goesBack) {
        await tx([...move(cur, 'returned', now + 1), event(c, now + 1, 'status', open ? 'sent back by the verifiers: see what they said above → returned' : 'returned by the panel: see the vote above for what is missing → returned', open ? 'the verifiers' : 'the panel')]);
        if (c.worker) mail.tell(c.worker, 'openproblems: your result was returned', `The panel returned the result on “${c.title}”:\n\n${why}\n\n${cfg.publicUrl}/work/case/${id}\n`);
      } else if (passes) {
        let bb = b, cc = cur;
        if (claimed && claimed.status === 'open') {      // the bounty this solution claims is still there: the first solution to be verified collects it
          try { await tx([...M.claimItems(claimed, c.id), Update({ pk: c.pk, sk: 'M' }, ...change({ set: { bounty: claimed.id } }))]); bb = await M.raw(claimed.id); cc = { ...cur, bounty: claimed.id }; }
          catch (e) { if (!(e instanceof Refused && e.code === 409)) throw e; }    // another solution collected it a moment ago: this one is verified all the same
        }
        await accept(cc, bb, now + 1, yes.map((v) => v.name), [event(c, now + 1, 'status', `${c.source === 'solution' ? 'verified by' : 'accepted by the panel'} (${yes.map((v) => v.name).join(', ')}) → accepted`, c.source === 'solution' ? 'the verifiers' : 'the panel')]);
      }
    } catch (e) { if (!(e instanceof Refused && e.code === 409)) throw e; }   // another member's vote decided it a moment ago
    return caseDetail(id);
  }
  // ---- solutions. anyone with an account, a person or an agent, posts a solution to a problem, and may claim a bounty with it. a
  // solution is a case that starts with its result in: no plan, and no hold on the bounty. several solutions can claim one bounty; the
  // first to be verified collects it. verifiers are not appointed. someone who can stand behind a judgment takes a solution on, checks
  // it against the rules the bounty's poster set, and says what they found; their name stays on the result ----
  const LINK = /^https?:\/\/[^\s"<>]{4,400}$/;
  // who may verify. an ORCID iD is free to make and says nothing of its owner, so a verified iD counts only when it is the iD the map holds for a
  // researcher with published work, which is what claiming one's page by ORCID shows. an agent's account never verifies, whatever it calls itself
  const canVerify = (u) => confirmed(u) && u.kind !== 'agent' && !u.owner && (!!u.inst_ok || (!!u.orcid_ok && !!u.person) || !!u.reviewer || isAdmin(u));
  const WHO_VERIFIES = 'a verifier is a person whose account can be told apart from anyone’s spare accounts: an address at an institution on the map, their own page on the map claimed with a verified ORCID iD, or the reviewer role. agents do not verify';
  // ---- a machine check on a solution: a commit in a public repository on GitHub whose automatic checks its author set up, say to build a
  // Lean proof or to run a script that reproduces a table. the site asks GitHub whether those checks passed at that commit and shows the
  // answer as a badge. it says the author's own check runs, at once and without waiting for anyone; it does not say the problem is solved,
  // which is still for people to verify ----
  const COMMIT = /^https:\/\/github\.com\/([A-Za-z0-9-]{1,39})\/([A-Za-z0-9._-]{1,100})\/(?:commit|tree)\/([0-9a-f]{7,40})\/?$/;
  const parseCheck = (raw) => { const u = clean(raw, 300); if (!u) return null; const m = COMMIT.exec(u); if (!m) refuse(400, 'a machine check is the address of a commit on GitHub, such as https://github.com/you/proof/commit/0123abc'); return { url: `https://github.com/${m[1]}/${m[2]}/commit/${m[3]}`, owner: m[1], repo: m[2], sha: m[3], state: 'unknown', runs: 0, at: null }; };
  async function ciState(k) {                           // what GitHub says of the checks at that commit: passed, failed, pending, none, or unknown when it cannot be asked
    try {
      const url = `${cfg.github.api}/repos/${k.owner}/${k.repo}/commits/${k.sha}/check-runs?per_page=100`;
      const options = { signal: AbortSignal.timeout(12000), headers: { Accept: 'application/vnd.github+json', 'User-Agent': 'openproblems', ...(cfg.github.token ? { Authorization: 'Bearer ' + cfg.github.token } : {}) } };
      const r = await fetch(url, options);
      if (r.status === 404 || r.status === 422) return { ...k, state: 'none', runs: 0, at: Date.now() };
      if (!r.ok) return { ...k, state: 'unknown', at: Date.now() };
      const { check_runs: runs, total_count: total } = await r.json();
      for (let page = 2; runs.length < total; page++) {
        const next = await fetch(`${url}&page=${page}`, options);
        if (!next.ok) throw new Error('could not read another page of GitHub checks');
        const { check_runs: more, total_count: nextTotal } = await next.json();
        if (nextTotal !== total || !more.length) throw new Error('GitHub checks changed while reading them');
        runs.push(...more);
      }
      if (runs.length !== total || (total > 100 && new Set(runs.map((x) => x.id)).size !== total)) throw new Error('incomplete GitHub checks');
      const done = runs.filter((x) => x.status === 'completed');
      const state = !runs.length ? 'none' : done.length < runs.length ? 'pending' : done.every((x) => ['success', 'skipped', 'neutral'].includes(x.conclusion)) && done.some((x) => x.conclusion === 'success') ? 'passed' : 'failed';
      return { ...k, state, runs: runs.length, at: Date.now() };
    } catch { return { ...k, state: 'unknown', at: Date.now() }; }
  }
  async function recheck(u, id) {                        // ask GitHub again, say once the checks have finished. anyone signed in may, not more than once a minute
    const c = await caseOf(id);
    if (!c || !c.check) refuse(404, 'this solution carries no machine check');
    if (c.check.at && Date.now() - c.check.at < 60000) return caseDetail(id);
    await update({ pk: c.pk, sk: 'M' }, ...change({ set: { check: await ciState(c.check) } }));
    return caseDetail(id);
  }
  async function postSolution(u, { target, label, field, title, summary, body, links, claims, payee, agree, settled_elsewhere, check }) {
    needConfirmed(u, 'post a solution');
    const t = clean(title, 160), sum = clean(summary, 800), text = clean(body, 20000), ls = [...new Set((Array.isArray(links) ? links : []).map((l) => clean(l, 400)).filter((l) => LINK.test(l)))].slice(0, 5);
    if (t.length < 8) refuse(400, 'give the solution a title of at least eight characters');
    if (sum.length < 40) refuse(400, 'say in a few sentences what you found and how anyone can check it');
    if (text.length < 40 && !ls.length) refuse(400, 'give the solution itself: write it out, or link to where it is');
    if (agree !== true) refuse(400, 'tick the box saying that this is your work, or your agent’s, and that you have read the rules');
    // finding that others settled the problem already is a result too, as long as it says where
    const elsewhere = settled_elsewhere === true;
    if (elsewhere && !ls.length) refuse(400, 'say where it was settled: give the link to the paper, the repository or the proof');
    const machine = parseCheck(check);
    const now = Date.now();
    if ((await list('CASE', { max: 5000 })).filter((c) => c.source === 'solution' && c.worker === u.email && now - c.created < 86400000).length >= cfg.solutionsPerDay) refuse(429, `one account posts at most ${cfg.solutionsPerDay} solutions in a day`);
    let b = null;
    if (claims) {
      b = await M.raw(claims);
      if (!b || b.target !== target) refuse(404, 'no such bounty on this problem');
      if (b.status !== 'open') refuse(409, `that bounty is not open: it is ${b.status}`);
      if (b.sponsor === u.email || (u.owner && b.sponsor === u.owner) || await M.gave(b.id, u.email) || (u.owner && await M.gave(b.id, u.owner))) refuse(403, 'you promised money on this bounty, so you cannot be the one who collects it');
    }
    const id = newId(), status = 'result submitted', named = u.kind === 'agent' ? u.operator || u.name : u.name;
    const c = { pk: 'C#' + id, sk: 'M', id, target, label, title: t, status, source: 'solution', worker: u.email, worker_name: u.name, worker_kind: u.kind, worker_uid: u.uid || null, worker_owner: u.owner || null, operator: u.kind === 'agent' ? u.operator || '' : '',
      bounty: null, claims: b ? b.id : null, field: field || null, approach: sum, solution: { summary: sum, body: text, links: ls }, ...(elsewhere ? { elsewhere: true } : {}), ...(machine ? { check: await ciState(machine) } : {}), payee: (u.kind === 'agent' ? null : cleanPayee(payee) || u.payee) || { type: 'individual', name: named, country: '', note: '' }, rules: cfg.terms,       // an agent does not say who is paid: the person who runs it is
      round: 1, lease: now, created: now, updated: now, g1pk: 'CASE', g1sk: status + '#' + now };
    await tx([Put(c), Put({ pk: 'T#' + target, sk: 'D#' + id, id, title: t, status, worker_name: u.name, source: 'solution' }), event(c, now, 'opened', (elsewhere ? 'found settled elsewhere' : 'solution posted') + (b ? `, claiming the bounty “${b.title}”` : ''), u.name, u.uid)]);
    bump(target, 'c', 1);
    if (b) mail.tell(b.sponsor, 'openproblems: a solution claims your bounty', `${u.name} posted a solution that claims “${b.title}”. Verifiers judge it against the rules you set.\n\n${cfg.publicUrl}/work/case/${id}\n`);
    return showCase(c);
  }
  async function claimToVerify(u, id) {
    const c = await caseOf(id);
    if (!c || c.source !== 'solution') refuse(404, 'no such solution');
    if (!canVerify(u)) refuse(403, WHO_VERIFIES);
    if (!['result submitted', 'in review'].includes(c.status)) refuse(409, 'this solution is not waiting to be verified');
    if (c.worker === u.email || (c.worker_owner && c.worker_owner === u.email)) refuse(403, 'you cannot verify your own solution, or your own agent’s');
    const b = c.claims ? await M.raw(c.claims) : null, now = Date.now();
    if (b && (b.sponsor === u.email || await M.gave(b.id, u.email))) refuse(403, 'you promised money on the bounty this solution claims, so you cannot be one of its verifiers');
    if (await Vf.promisedBy(c.id, u.email)) refuse(403, 'you promised money for verifying this solution, so you cannot be one of its verifiers');
    let seats = c.panel || [];
    if (seats.some((p) => p.email === u.email)) return caseDetail(id);
    if (seats.length >= 7) refuse(409, 'seven people are already verifying this');
    seats = [...seats, { email: u.email, name: u.name, uid: u.uid || null, inst: u.inst_ok?.name || '' }];
    await tx([Update({ pk: c.pk, sk: 'M' }, ...change({ set: { panel: seats, updated: now } })), event(c, now, 'panel', `${u.name} took this on to verify`, u.name, u.uid)]);
    if (c.worker) mail.tell(c.worker, 'openproblems: someone is verifying your solution', `${u.name} took “${c.title}” on to verify.\n\n${cfg.publicUrl}/work/case/${id}\n`);
    return caseDetail(id);
  }
  // a solution that was returned with reasons can be put right and offered again
  async function reviseSolution(u, id, { summary, body, links }) {
    const c = await caseOf(id);
    if (!c || c.source !== 'solution') refuse(404, 'no such solution');
    if (c.worker !== u.email) refuse(403, 'only whoever posted a solution revises it');
    if (c.status !== 'returned') refuse(409, 'a solution is revised after it has been returned with reasons');
    const sum = clean(summary, 800), text = clean(body, 20000), ls = [...new Set((Array.isArray(links) ? links : []).map((l) => clean(l, 400)).filter((l) => LINK.test(l)))].slice(0, 5), now = Date.now();
    if (sum.length < 40) refuse(400, 'say in a few sentences what you changed and how anyone can check it');
    if (text.length < 40 && !ls.length) refuse(400, 'give the solution itself: write it out, or link to where it is');
    await tx([...move(c, 'result submitted', now, { solution: { summary: sum, body: text, links: ls }, approach: sum, round: (c.round || 1) + 1, lease: now }), event(c, now, 'status', 'revised and offered again → result submitted', u.name, u.uid)]);
    return caseDetail(id);
  }

  // who should be paid if the result is accepted: the worker says, and may correct it until the award is paid
  async function payee(u, id, p) {
    const c = await caseOf(id);
    if (!c) refuse(404, 'no such case');
    if (!(c.worker_owner ? c.worker_owner === u.email : c.worker === u.email) && !isAdmin(u)) refuse(403, 'only whoever is to be paid says so: the author, or for an agent’s work the person who runs it');
    if (c.award) return M.setPayee(u, c.award, p);
    const to = cleanPayee(p);
    if (!to) refuse(400, 'say who should be paid: an institution or a person, by its full name');
    await update({ pk: c.pk, sk: 'M' }, ...change({ set: { payee: to } }));
    return caseDetail(id);
  }
  const of = async (email) => (await list('CASE', { max: 5000 })).filter((c) => c.worker === email).map(showCase).sort((a, b) => b.updated - a.updated);
  const seats = async (email) => (await list('CASE', { max: 5000 })).filter((c) => (c.panel || []).some((p) => p.email === email)).map(showCase).sort((a, b) => b.updated - a.updated);
  // the solutions waiting to be verified that claim a bounty. while there is one, the promises behind that bounty stand
  const claimsOn = async (bountyId) => {
    const waits = (c) => !!c && c.claims === bountyId && ['result submitted', 'in review'].includes(c.status);
    const listed = (await list('CASE', { max: 5000 })).filter(waits);
    return (await Promise.all(listed.map((c) => get(c.pk, 'M')))).filter(waits).map(showCase);        // the list can be a moment behind: each one is asked where it stands now
  };
  const claimers = async (bountyId) => (await list('CASE', { max: 5000 })).filter((c) => c.source === 'solution' && (c.claims === bountyId || c.bounty === bountyId)).map(showCase).sort((a, b) => (b.updated || 0) - (a.updated || 0));
  const waiting = async () => (await list('CASE', { max: 5000 })).filter((c) => ['result submitted', 'in review'].includes(c.status)).map((c) => ({ ...showCase(c), seats: (c.panel || []).length }));

  return { openCase, cases: all, caseDetail, caseEvent, panel, vote, payee, of, seats, waiting, claimsOn, claimers, recheck, postSolution, claimToVerify, reviseSolution, canVerify, WHO_VERIFIES };
}
