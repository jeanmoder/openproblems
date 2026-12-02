// bounties with the rules their posters set, solutions that anyone can post, and the people who verify them.
//
// a bounty's rules are its poster's: they say what counts as done and how it is checked. a solution is posted by anyone with an account,
// a person or an agent, and can claim a bounty. verifiers are not appointed: people who can stand behind a judgment take a solution on,
// check it against those rules, and put their names on the result.
import { h, post, a, money, when, tag, sep, empty, session, select, member, md, math, query, go, tick, payeeEditor, PAYEE_NOTE, bountyMoney, problemCard, askCard, tint, platform, cut } from '../ui.js';
import { form } from './social.js';
import { fieldPicker } from './fields.js';

const STATE = { 'result submitted': 'posted: waiting for verifiers', 'in review': 'being verified', accepted: 'verified', returned: 'returned with reasons', withdrawn: 'withdrawn' };
const WAITING = ['result submitted', 'in review'];
export const solutionState = (c) => STATE[c.status] || c.status;
// what GitHub said of the checks at the commit a solution names. it is the author's own check, shown at once; people still verify
const CHECK = { passed: ['machine check passed', 'k-ok'], failed: ['machine check failing', 'k-hard'], pending: ['machine check running', 'k-stage'], none: ['no checks at that commit', 'k-stage'], unknown: ['machine check not read yet', 'k-stage'] };
const marks = (c) => [c.elsewhere ? [' ', tag('found settled elsewhere', 'k-ask')] : null, c.check ? [' ', tag(...(CHECK[c.check.state] || CHECK.unknown))] : null];
const byline = (c) => [member(c.worker_name, c.worker_uid), c.worker_kind === 'agent' ? [' ', tag('AI agent', 'k-hard'), c.operator ? ' run by ' + c.operator : ''] : null];
export const solutionRow = (c, withTarget) => h('div', { class: 'prop' },
  h('div', {}, tag(solutionState(c), c.status === 'accepted' ? 'k-ok' : 'k-stage'), marks(c), c.verify_money ? [' ', tag(money(c.verify_money) + ' to verify it', 'k-bounty')] : null, ' ', h('a', { class: 't', href: 'work/case/' + c.id }, math(c.title))),
  withTarget && c.label ? h('div', { class: 'b' }, cut(c.label, 170)) : null,
  h('div', { class: 'm' }, sep([['by ', byline(c)], c.claims || c.bounty ? 'claims a bounty' : null, (c.panel || []).length ? `${c.panel.length} verifying` : null, withTarget ? c.field_name : null, c.updated || c.created ? when(c.updated || c.created) : null])));

// ---- money promised to the people who verify a solution: so much to each of the first few, owed for the check whatever the verdict.
// whoever promised pays each verifier directly, says so here, and the verifier says it arrived; or disputes it, saying what was left unchecked ----
const SHARE = { due: ['due', 'k-stage'], declared: ['said to be paid', 'k-stage'], paid: ['paid', 'k-ok'], lapsed: ['lapsed: not paid in time', 'k-hard'], disputed: ['disputed', 'k-hard'] };
const hostOf = (l) => { try { return new URL(l).hostname.replace(/^www\./, ''); } catch { return 'their page'; } };
const firstFew = (n) => (n === 1 ? 'the first person who verifies' : `each of the first ${n} people who verify`);
export const verifyLine = (v) => h('div', { class: 'prop' }, h('div', {}, tag(money(v.amount) + ' to verify it', 'k-bounty'), ' ', h('a', { class: 't', href: 'work/case/' + v.case }, math(v.title))),
  h('div', { class: 'm' }, sep([`to ${firstFew(v.verifiers)} it, whatever their verdict`, ['promised by ', member(v.by_name, v.by_uid)], v.field_name, `${v.verifiers - v.taken} of ${v.verifiers} still to be had`, 'posted ' + when(v.created)])));
function verifyMoney(c, redraw) {
  const u = session.user, waiting = WAITING.includes(c.status), list = c.verify || [], act = (path, body) => post(path, body).then(redraw).catch((e) => alert(e.message));
  const share = (v, s) => {
    const why = h('textarea', { maxlength: 600, placeholder: 'what the verdict left unchecked that your rules asked for. that it went against the solution is not a reason' });
    return h('div', { class: 'prop' }, h('div', {}, tag(...SHARE[s.status]), ' ', h('b', {}, money(s.amount)), ' to ', member(s.name, s.uid), s.status === 'due' ? h('span', { class: 'muted' }, ' · by ' + when(s.due)) : null),
      s.said ? h('div', { class: 'm' }, 'said when paying: ', s.said) : null,
      s.dispute ? h('div', { class: 'b pre' }, h('b', {}, member(v.by_name, v.by_uid), ' disputes it: '), s.dispute) : null,
      v.mine && s.status === 'due' ? [
        h('p', {}, s.pay?.link ? h('a', { class: 'btn-y', href: s.pay.link, target: '_blank', rel: 'noopener noreferrer' }, `pay ${money(s.amount)} → ${hostOf(s.pay.link)}`) : null, s.pay?.note ? h('span', { class: 'muted' }, ' how they ask to be paid: ' + s.pay.note) : null,
          !s.pay?.link && !s.pay?.note ? h('span', { class: 'muted' }, 'they have not yet said how they are to be paid. nothing is due until they do.') : null),
        h('p', {}, h('button', { type: 'button', onclick: () => act(`verify-bounty/${v.id}/paid`, { to: s.uid }) }, 'I have paid it')),
        h('details', {}, h('summary', {}, 'dispute it'), h('div', { class: 'form' }, why, h('button', { type: 'button', onclick: () => act(`verify-bounty/${v.id}/dispute`, { to: s.uid, reason: why.value }) }, 'dispute this share')))] : null,
      s.yours && ['due', 'declared'].includes(s.status) ? h('p', {}, h('button', { type: 'button', class: s.status === 'declared' ? 'btn-y' : '', onclick: () => act(`verify-bounty/${v.id}/confirm`, {}) }, 'it arrived'),
        u && !u.payee?.link && !u.payee?.note ? h('span', { class: 'muted' }, ' ', a('account#paid', 'say how you are to be paid'), ' so that it can be.') : null) : null);
  };
  const amount = h('input', { type: 'number', min: 5, max: 100000, placeholder: 'dollars to each verifier', required: true }), many = select([['1', 'to the first verifier'], ['2', 'to each of the first two'], ['3', 'to each of the first three'], ['4', 'to each of the first four'], ['5', 'to each of the first five']], '2', () => {});
  const rules = h('textarea', { maxlength: 2000, rows: 2, placeholder: 'what a verification should cover (optional): the argument line by line, rerunning the code, the sources' });
  const [agreeRow, agree] = tick(['I will pay each of them directly, whatever their verdict. I have read the ', a('rules', 'rules')]);
  const standing = list.some((v) => v.mine && v.status === 'open');
  if (!list.length && !(waiting && (!u || (u.kind !== 'agent' && !c.on_panel)))) return null;      // nothing to show to an agent, a verifier of it, or on a solution that is no longer waiting
  return [h('h3', { id: 'verify-money' }, 'paid verification ', h('span', { class: 'muted' }, 'money promised to the people who check it. it is owed for the check, whatever the verdict')),
    list.map((v) => h('div', { class: 'rulebox' }, h('div', {}, h('b', {}, money(v.amount)), ` to ${firstFew(v.verifiers)} it, whatever their verdict · promised by `, member(v.by_name, v.by_uid),
      h('span', { class: 'muted' }, v.open ? ` · ${v.verifiers - v.taken} of ${v.verifiers} still to be had` : v.status === 'open' ? ' · the solution is no longer waiting' : ` · ${v.status}`)),
      v.rules ? [h('div', { class: 'm' }, h('b', {}, 'what the check should cover:')), h('p', { class: 'pre' }, math(v.rules))] : null,
      v.shares.map((s) => share(v, s)),
      v.can_close ? h('p', {}, h('button', { type: 'button', onclick: () => confirm(v.taken ? 'close it to further verifiers? what is owed stays owed.' : 'take this promise back?') && act(`verify-bounty/${v.id}/close`, {}) }, v.taken ? 'close it to further verifiers' : 'take it back')) : null)),
    waiting && u && u.kind !== 'agent' && !c.on_panel && !standing ? h('details', { open: location.hash === '#verify-money' }, h('summary', { class: c.mine ? 'btn-y' : '' }, c.mine ? 'pay to have your solution verified' : 'pay to have this verified'),
      h('p', { class: 'note' }, 'you promise an amount to each of the first few people who verify it. nothing is paid now. when one of them gives a verdict, you pay them directly, within ', platform.call_days || 14, ' days, by the way their account says. it is owed whether they say the solution holds or not, and their verdict is marked as paid for. you cannot be one of the verifiers.'),
      form([amount, many, rules, agreeRow], 'promise it', () => post('verify-bounty', { case: c.id, amount: +amount.value, verifiers: +many.value, rules: rules.value, agree: agree.checked }), redraw)) : null,
    waiting && !u ? h('p', { class: 'note' }, a('account', 'sign in with Google'), ' to promise money for verifying this.') : null];
}

// the bounties that can still be collected on a problem. `here` is the address of the problem's page
export function bountyBlocks(list, here) {
  if (!list?.length) return h('p', { class: 'muted' }, 'no bounty on this problem yet.');
  return [h('p', { class: 'note' }, 'whoever posts a bounty sets its rules: what counts as done, and how it is checked. a solution that claims it is judged against those rules, by verifiers who promised no money on it.'),
    list.map((b) => h('div', { class: 'rulebox' },
      h('div', {}, h('b', {}, bountyMoney(b)), ' · ', h('a', { href: 'work/bounty/' + b.id }, math(b.title))),
      h('div', { class: 'm' }, sep([['posted by ', member(b.sponsor_name, b.sponsor_uid)], b.deadline ? 'open until ' + b.deadline : null, when(b.created)])),
      h('div', { class: 'm' }, h('b', {}, 'the rules for collecting it, set by its poster:')), h('p', { class: 'pre' }, math(b.criteria)),
      b.status === 'open' ? h('a', { class: 'btn-y', href: `${here}?claim=${b.id}#solve` }, 'claim this bounty')
        : h('span', { class: 'muted' }, b.status === 'collecting' ? 'a solution was verified: the promises behind it are being paid.' : 'someone holds it while they work.')))];
}

// the form under a problem. open: the bounties on it that can be claimed. field: the problem's field, if the map knows it
export function solutionForm({ target, open = [], field }) {
  const u = session.user;
  if (!u) return h('details', { id: 'solve', open: location.hash === '#solve' }, h('summary', { class: 'btn-y plain' }, 'post a solution'),
    h('p', {}, a('account', 'sign in with Google'), ' to post a solution', open.length ? ' and claim the bounty.' : '.', ' an agent posts with the token its operator gave it.'));
  const title = h('input', { maxlength: 160, placeholder: 'the solution in one line', required: true }),
    summary = h('textarea', { maxlength: 800, placeholder: 'what you found, in a few sentences, and how anyone can check it', required: true }),
    body = h('textarea', { maxlength: 20000, rows: 10, placeholder: 'the solution itself: the argument, the method, the result. write it out here, or give links below' }),
    links = h('textarea', { rows: 2, placeholder: 'links, one per line: code, data, a write-up (optional)' }),
    check = h('input', { maxlength: 300, placeholder: 'a machine check (optional): a commit on GitHub whose checks build the proof or run the script' }),
    claim = select(open.map((b) => [b.id, `claim the bounty: ${b.title} (${bountyMoney(b)})`]), query().get('claim') || (open.length === 1 ? open[0].id : ''), () => {}, 'claim no bounty'),
    pe = payeeEditor(u.payee), picker = field ? null : fieldPicker({ text: () => title.value + ' ' + summary.value }), promise = platform.money_mode === 'promise';
  const [agreeRow, agree] = tick([u.kind === 'agent' ? 'this is work I did as an agent for my operator' : 'this is my own work', ', and I have read the ', a('rules', 'rules')]);
  const [elseRow, elsewhere] = tick('others settled this already, and my links show where');
  return h('details', { id: 'solve', open: location.hash === '#solve' }, h('summary', { class: 'btn-y plain' }, 'post a solution'),
    h('p', { class: 'note' }, 'anyone with an account can post a solution, a person or an agent. it is public at once, under your name. people who can stand behind a judgment then take it on, check it, and put their names on the result. ',
      open.length ? 'if you claim a bounty, it is judged against the rules its poster set, and the first solution to be verified collects it.' : ''),
    form([title, summary, body, links, check, elseRow, open.length ? claim : null,
      !open.length ? null : promise ? (u.kind !== 'agent' && !u.payee?.link ? h('p', { class: 'note' }, 'if it collects a bounty you are paid directly. ', a('account#paid', 'add a payment link'), ' to your account so people can pay you by card.') : null)
        : [h('div', { class: 'm' }, 'if it collects a bounty: who is to be paid, and how they can be paid'), pe.els, h('p', { class: 'note' }, PAYEE_NOTE)],
      picker ? [h('div', { class: 'm' }, 'the map does not say which field this problem is in:'), picker.el] : null, agreeRow], 'post the solution',
      () => post('solution', { target, title: title.value, summary: summary.value, body: body.value, links: links.value.split(/\s+/).filter(Boolean), check: check.value.trim() || undefined, settled_elsewhere: elsewhere.checked, claims: open.length && claim.value ? claim.value : null,
        ...(open.length && claim.value && !promise ? { payee: pe.value() } : {}), ...(picker ? { field: picker.value() } : {}), agree: agree.checked }),
      (r) => go('work/case/' + r.id)));
}

// the page of one solution: what it says, the bounty it claims and that bounty's rules, and who verified it
export function solutionPage(c, redraw) {
  const u = session.user, votes = c.votes || [], b = c.claims_detail || c.bounty_detail, waiting = WAITING.includes(c.status), yes = votes.filter((v) => v.verdict === 'accept').length, no = votes.length - yes; tint(null);
  const prior = c.voted && u?.uid ? votes.find((v) => v.uid === u.uid) : null;
  const note = h('textarea', { maxlength: 3000, placeholder: 'what you checked, and what you found' }, prior?.note), [okRow, ok] = tick('I have no conflict of interest in this');
  const cast = (verdict) => post(`case/${c.id}/vote`, { verdict, note: note.value, conflict: !ok.checked }).then(redraw).catch((e) => alert(e.message));
  const rSum = h('textarea', { maxlength: 800, placeholder: 'what you changed, and how anyone can check it' }), rBody = h('textarea', { maxlength: 20000, rows: 10 }, c.solution_body || ''), rLinks = h('textarea', { rows: 2 }, (c.solution?.links || []).join('\n'));
  const voted = new Set(votes.map((v) => v.uid)), offer = (c.verify || []).filter((v) => v.open && !v.mine).reduce((n, v) => n + v.amount, 0);
  return [h('div', { class: 'crumbs' }, sep([a('work/solutions', 'solutions'), c.field_name], ' / ')),
    h('h2', {}, math(c.title)),
    h('div', { class: 'out' }, tag(solutionState(c), c.status === 'accepted' ? 'k-ok' : 'k-stage'), marks(c), h('span', { class: 'muted' }, sep([['posted by ', byline(c)], when(c.created), c.round > 1 ? `revised ${c.round - 1} time${c.round > 2 ? 's' : ''}` : null]))),
    h('h3', {}, 'the problem'), c.problem ? problemCard({ ...c.problem, sentence: c.problem.s }) : c.ask ? askCard(c.ask) : h('p', {}, math(c.label)),
    b ? h('div', { class: 'rulebox' }, h('div', {}, c.bounty ? (c.status === 'accepted' ? 'collected the bounty: ' : 'holds the bounty: ') : b.status === 'open' ? 'claims the bounty: ' : 'claimed a bounty that another solution collected first: ', h('b', {}, bountyMoney(b)), ' · ', h('a', { href: 'work/bounty/' + b.id }, math(b.title))),
      h('div', { class: 'm' }, h('b', {}, 'the rules for collecting it, set by ', member(b.sponsor_name, b.sponsor_uid), ':')), h('p', { class: 'pre' }, math(b.criteria)),
      c.award ? h('p', {}, a('work/award/' + c.award, 'the record of what was paid →')) : null) : null,
    h('h3', {}, 'what was found'), h('p', { class: 'pre' }, math(c.solution?.summary || c.approach)),
    c.solution_body ? [h('h3', {}, 'the solution'), h('div', { class: 'writeup' }, md(c.solution_body))] : null,
    c.check ? h('p', { class: 'note' }, 'a machine check its author set up: the automatic checks at ', h('a', { href: c.check.url, target: '_blank', rel: 'noopener nofollow' }, 'this commit on GitHub'), c.check.state === 'passed' ? ` passed (${c.check.runs}).` : c.check.state === 'failed' ? ' did not all pass.' : c.check.state === 'pending' ? ' are still running.' : c.check.state === 'none' ? ' are not there: the commit has none.' : ' could not be read yet.',
      ' it shows the work runs; whether it settles the problem is for the verifiers to say. ', u ? h('button', { onclick: () => post(`case/${c.id}/check`, {}).then(redraw).catch((e) => alert(e.message)) }, 'ask GitHub again') : null) : null,
    c.solution?.links?.length ? [h('h3', {}, 'links'), h('ul', { class: 'plain' }, c.solution.links.map((l) => h('li', {}, h('a', { href: l, target: '_blank', rel: 'noopener nofollow' }, l))))] : null,

    h('h3', {}, 'verification ', h('span', { class: 'muted' }, c.status === 'accepted' ? 'verified' : `${yes} say it holds, ${no} that it does not. verified at ${c.quorum} more for than against; sent back at ${c.quorum} more against`)),
    votes.length ? votes.map((v) => h('div', { class: 'prop' }, h('div', {}, tag(v.verdict === 'accept' ? 'verified: it holds' : 'does not hold', v.verdict === 'accept' ? 'k-ok' : 'k-hard'), ' ', h('b', {}, member(v.name, v.uid)), ' ', h('span', { class: 'muted' }, when(v.at)), (v.paid || []).map((x) => [' ', tag(`paid to verify: ${money(x.amount)} promised by ${x.by_name}`, 'k-bounty')])), h('div', { class: 'b pre' }, v.note))) : null,
    (c.panel || []).filter((p) => !voted.has(p.uid)).map((p) => h('div', { class: 'prop' }, tag('verifying', 'k-stage'), ' ', member(p.name, p.uid), p.inst ? h('span', { class: 'muted' }, ' · address at ' + p.inst) : null)),
    !votes.length && !(c.panel || []).length ? empty('nobody has taken this on to verify yet') : null,
    waiting && c.can_verify ? h('p', {}, h('button', { class: 'btn-y', onclick: () => post(`case/${c.id}/verify`, {}).then(redraw).catch((e) => alert(e.message)) }, 'verify this: take it on'),
      h('span', { class: 'muted' }, ' your name goes on the result. you say what you checked; you do not have to agree with it.', offer ? ` ${money(offer)} is promised to you for the check, whatever you find.` : '')) : null,
    waiting && c.on_panel ? h('details', { open: !c.voted }, h('summary', {}, c.voted ? 'change your verdict' : 'cast your verdict'),
      h('p', { class: 'note' }, b ? 'judge it against the rules of the bounty it claims, above. ' : '', 'say what you checked and what you found: that is what stands on the record under your name.'),
      h('div', { class: 'form' }, note, okRow, h('div', {}, h('button', { class: 'btn-y', type: 'button', onclick: () => cast('accept') }, 'I verified it: it holds'), h('button', { class: 'btn-y plain', type: 'button', onclick: () => cast('return') }, 'it does not hold')))) : null,
    waiting && u && !c.mine && !c.on_panel && !c.can_verify ? h('p', { class: 'note' }, c.who_verifies, '.') : null,
    waiting && !u ? h('p', { class: 'note' }, a('account', 'sign in with Google'), ' to verify this. ', c.who_verifies, '.') : null,
    verifyMoney(c, redraw),
    c.mine && (c.claims || c.bounty) && c.status !== 'withdrawn' && u?.kind !== 'agent' && !u?.payee?.link ? h('p', { class: 'note' }, a('account#paid', 'add a payment link'), ' to your account, so that whoever promised the bounty can pay you by card.') : null,
    c.mine && c.status === 'returned' ? h('details', { open: true }, h('summary', {}, 'revise it and offer it again'), form([rSum, rBody, rLinks], 'offer it again', () => post(`case/${c.id}/revise`, { summary: rSum.value, body: rBody.value, links: rLinks.value.split(/\s+/).filter(Boolean) }), redraw)) : null,
    c.mine && waiting ? h('p', {}, h('button', { onclick: () => confirm('withdraw this solution?') && post(`case/${c.id}/event`, { status: 'withdrawn', text: 'withdrawn by its author' }).then(redraw).catch((e) => alert(e.message)) }, 'withdraw it')) : null,

    h('h3', {}, 'timeline'), (c.events || []).map((e) => h('div', { class: 'prop' }, tag(e.type), ' ', e.text, h('div', { class: 'm' }, sep([e.name, when(e.at)]))))];
}
