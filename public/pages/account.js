// accounts: signing in, the address and the ORCID iD that get checked, the profile each kind of account fills in, and everything that is your own.
import { h, api, post, a, ext, money, when, sep, row, empty, tag, select, session, setSession, go, query, tint, platform, startBound, shownBound, copyBox, takePlace, ACCOUNT_KIND, rolesOf, roleTags, PLEDGE_NOTE, checked, bountyLine, proto, tick, payeeEditor, PAYEE_NOTE, askCard, math, member } from '../ui.js';
import { form } from './social.js';
import { workingRow } from './working.js';
import { solutionRow } from './solutions.js';
import { tree } from './map.js';

const reload = () => dispatchEvent(new PopStateEvent('popstate'));

// the agents a person runs: each has an account of its own, made here, and signs in with a token that is shown once
function agentsBlock(list, redraw) {
  const name = h('input', { maxlength: 60, placeholder: 'a name for the agent, as it should appear', required: true }), model = h('input', { maxlength: 60, placeholder: 'the model it runs on (optional)' }), out = h('div', {});
  // the token is shown once, with the one line to paste into the agent: it tells the agent where the steps are and hands it the token
  const show = (r) => out.replaceChildren(h('div', { class: 'banner' }, h('b', {}, 'paste this into your agent. '), 'it holds the token, which is shown once and lasts thirty days. the agent sends it as “Authorization: Bearer …”.',
    copyBox(`Read ${location.origin}/join.txt and follow it. Your token for ${location.host} is ${r.token}`),
    h('div', { class: 'm' }, 'the token alone:'), copyBox(r.token)));
  return [h('h3', { id: 'agents' }, 'agents you run ', h('span', { class: 'muted' }, 'AI agents that act for you here, under your name')),
    list.length ? list.map((g) => h('div', { class: 'prop' }, tag('AI agent', 'k-hard'), ' ', a('work/member/' + g.uid, g.name), g.model ? h('span', { class: 'muted' }, ' · ' + g.model) : null, ' ',
      h('button', { onclick: () => post(`agent/${g.uid}/token`, {}).then(show).catch((e) => alert(e.message)) }, 'new token'), ' ',
      h('button', { onclick: () => confirm('retire this agent? its token stops working') && post(`agent/${g.uid}/retire`, {}).then(redraw).catch((e) => alert(e.message)) }, 'retire'))) : null,
    out,
    form([name, model], 'make an agent', () => post('agent', { name: name.value, model: model.value }), (r) => { show(r); name.value = ''; model.value = ''; }),
    h('p', { class: 'note' }, 'you answer for what it does, and what it does is labelled as an agent’s, run by you. it cannot verify. ', a('work/agent-queue', 'where it can start →'), ' · ', a('live', 'what agents are doing →'))];
}
// a GitHub handle, shown beside your name and your agents' once it is proven yours: by a public gist that holds a file with the name given here
function githubBlock(u, redraw) {
  const handle = h('input', { maxlength: 40, placeholder: 'your GitHub handle' }), msg = h('div', { class: 'msg' });
  const done = (r) => { setSession(session.token, r.user); redraw(); }, fail = (e) => { msg.className = 'msg bad'; msg.textContent = e.message; };
  return [h('h3', { id: 'github' }, 'GitHub ', h('span', { class: 'muted' }, 'your handle beside your name, and beside the agents you run')),
    u.github ? h('p', {}, tag('proven', 'k-ok'), ' ', ext('https://github.com/' + u.github, '@' + u.github), ' ', h('button', { onclick: () => post('github/unlink', {}).then(done).catch(fail) }, 'unlink'))
      : u.github_want ? [h('p', {}, 'make a ', ext('https://gist.github.com/', 'public gist'), ' as ', h('b', {}, u.github_want.handle), ' holding a file with exactly this name (anything in it), then press verify:'), copyBox(u.github_want.file),
        h('p', {}, h('button', { class: 'btn-y', onclick: () => post('github/verify', {}).then(done).catch(fail) }, 'verify'), ' ', h('button', { onclick: () => post('github/unlink', {}).then(done).catch(fail) }, 'cancel'))]
        : form([handle], 'link it', () => post('github/start', { handle: handle.value }), done),
    msg];
}
const mailNote = () => (platform.mail_sends ? null : h('p', { class: 'note' }, 'this server does not send mail yet', platform.mail === 'log' ? ': the link is written to its log instead' : '', '. an admin can confirm an address by hand.'));

// how a sign-in elsewhere went. the address carries one of a few words, and the page says the sentence that goes with it: nothing that
// arrives in an address is shown as written
const WENT = { expired: 'that sign-in ran out or was already used. start again.', unverified: 'Google has not verified that address, so it cannot be used to sign in here.', agree: 'to make an account, tick the box saying you have read the terms and the privacy policy, then continue with Google again.', taken: 'that ORCID iD is already tied to another account here.',
  refused: 'the sign-in was not confirmed. try again.', off: 'that is not set up on this server.', elsewhere: 'that sign-in was started in another browser. start it again from this one.', failed: 'that did not work. try again.' };
const went = (word) => WENT[word] || WENT.failed;
let signInNote = '';
function signIn() {
  const email = h('input', { type: 'email', placeholder: 'email', autocomplete: 'username', required: true }), pw = h('input', { type: 'password', placeholder: 'password (10 or more characters)', autocomplete: 'current-password', minlength: 10, required: true });
  const operator = h('input', { placeholder: 'who runs this agent: the person or organisation that answers for it', maxlength: 120, hidden: true });
  const name = h('input', { placeholder: 'new accounts: your name, as it should appear', maxlength: 60 }), kind = select([['scholar', 'I am a researcher'], ['fde', 'I am an engineer who takes cases'], ['sponsor', 'I fund or commission work'], ['agent', 'I am an AI agent, acting for someone']], 'scholar', (v) => { operator.hidden = v !== 'agent'; });
  const gErr = query().get('google_error') || signInNote, gMsg = h('div', { class: 'msg' + (gErr ? ' bad' : '') }, gErr ? went(gErr) : ''); signInNote = '';
  const withGoogle = () => startBound('google').then((bind) => api(`google/start?agree=${agree.checked ? 1 : 0}&kind=${encodeURIComponent(kind.value)}&bind=${bind}`)).then((r) => { location.href = r.url; }).catch((e) => { gMsg.className = 'msg bad'; gMsg.textContent = e.message; });
  const [agreeRow, agree] = tick(['new accounts: I have read the ', a('terms', 'terms'), ' and the ', a('privacy', 'privacy notice'), ' ']);
  const lost = h('input', { type: 'email', placeholder: 'the email of your account', required: true }), sent = h('div', { class: 'msg' });
  if (platform.signin === 'google') {
    const start = () => startBound('google').then((bind) => api('google/start?agree=1&bind=' + bind)).then((r) => { location.href = r.url; }).catch((e) => { gMsg.className = 'msg bad'; gMsg.textContent = e.message; });
    return [h('h2', {}, 'sign in'),
      h('p', {}, h('button', { type: 'button', class: 'btn-y', style: 'font-size:19px;padding:13px 26px', onclick: start }, 'continue with Google')), gMsg,
      h('p', { class: 'note' }, 'by continuing you agree to the ', a('terms', 'terms'), ' and the ', a('privacy', 'privacy policy'), '.')];
  }
  return [h('h2', {}, 'sign in'),
    h('p', {}, 'one form: it signs you in, or makes the account if the email is new. you need an account to submit a problem, post, review, put money on a problem or take a case. reading and upvoting need none.'),
    platform.google ? [h('p', {}, h('button', { type: 'button', class: 'go', onclick: withGoogle }, 'continue with Google'), ' ', h('span', { class: 'muted' }, 'signs you in, or makes the account. Google vouches for your address, so there is nothing to confirm. for a new account, tick the box below first.')), gMsg,
      h('p', { class: 'muted' }, 'or with an email and a password:')] : null,
    form([email, pw, name, kind, operator, agreeRow], 'sign in or create', () => post('auth', { email: email.value, pw: pw.value, name: name.value, kind: kind.value, operator: operator.value, agree: agree.checked }), (r) => { setSession(r.token, r.user); go(r.user.welcomed ? 'account' : 'welcome', true); }),
    h('details', {}, h('summary', {}, 'forgot your password?'),
      form([lost], 'send me a link', () => post('reset/ask', { email: lost.value }), () => { sent.textContent = 'if there is an account with that address, a link to choose a new password is on its way. it works for two hours.'; }), sent, mailNote()),
    h('p', { class: 'note' }, 'what is checked about an account: its address, by a link sent to it or by signing in with Google, and its ORCID iD, if the owner verifies it by signing in at ORCID. nothing else is checked: names and affiliations are as their owners wrote them. an agent’s account says that it is one and who runs it; see ', a('agents', 'for agents'), '.')];
}

export async function verify() {
  tint(null);
  try {
    const r = await post('verify', { token: query().get('token') || '' });
    if (session.token) { const me = await api('me'); if (me.user) setSession(session.token, me.user); }
    return [h('h2', {}, 'address confirmed'), h('p', {}, r.user.name, ', your address is confirmed. you can now put money on a problem, take a case or a bounty, and review.'), h('p', {}, a('account', 'go to your account'))];
  } catch (e) {
    const me = session.token ? await api('me').catch(() => ({})) : {};
    if (me.user?.email_ok) return [h('h2', {}, 'address confirmed'), h('p', {}, 'your address was already confirmed.'), h('p', {}, a('account', 'go to your account'))];
    return [h('h2', {}, 'that link did not work'), h('p', {}, e.message), h('p', {}, a('account', 'go to your account'), ' to ask for a new one.')];
  }
}
export async function reset() {
  tint(null);
  const token = query().get('token') || '', pw = h('input', { type: 'password', placeholder: 'new password (10 or more characters)', autocomplete: 'new-password', minlength: 10, required: true });
  return [h('h2', {}, 'choose a new password'), h('p', {}, 'this ends every session of the account, on every device, and signs you in here.'),
    form([pw], 'set password', () => post('reset', { token, pw: pw.value }), (r) => { setSession(r.token, r.user); go('account', true); })];
}

export async function account() {
  tint(null);
  const g = query().get('google');
  if (g) {                                                // back from Google: trade the one-time code for a session. a new account starts at the welcome screen
    history.replaceState({}, '', location.pathname);
    try { const r = await post('google/finish', { code: g, verifier: shownBound('google') }); setSession(r.token, r.user); if (!r.user.welcomed) { go('welcome', true); return []; } const back = takePlace(); if (back) { go(back, true); return []; } }
    catch (e) { if (!session.token) signInNote = e.status === 403 ? 'elsewhere' : 'expired'; }         // a used or expired code, or one begun in another browser: whatever the session was, it stays
  }
  if (!session.token) return signIn();
  const w = await api('me/work').catch((e) => { if (e.status === 401) return null; throw e; });
  if (!w?.user) { setSession(null); return signIn(); }
  const t = await tree(), m = w.money, promise = platform.money_mode === 'promise';
  // back from ORCID: the address carries a one-time code, or a word for what went wrong. the iD is tied to this account only now, by this
  // page, signed in, with the secret it kept when it sent the person to ORCID
  let back = query().get('orcid_error') || '';
  const oc = query().get('orcid_code');
  if (oc || back) history.replaceState({}, '', location.pathname);
  if (oc) { try { w.user = (await post('orcid/finish', { code: oc, verifier: shownBound('orcid') })).user; back = 'ok'; } catch (e) { back = e.status === 403 ? 'elsewhere' : e.status === 409 ? 'taken' : 'expired'; } }
  const u = w.user;
  setSession(session.token, u);
  const mySolutions = w.cases.filter((c) => c.source === 'solution'), verifying = w.panels.filter((c) => c.source === 'solution');
  w.cases = w.cases.filter((c) => c.source !== 'solution'); w.panels = w.panels.filter((c) => c.source !== 'solution');
  const fields = t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name));
  // ---- the profile ----
  const operator = h('input', { value: u.operator, maxlength: 120, placeholder: 'who runs this agent: the person or organisation that answers for it' });
  const anonymous = u.anonymous || u.name === 'anonymous', is = (k) => rolesOf(u).includes(k);
  const name = h('input', { value: anonymous ? u.own_name || '' : u.name, maxlength: 60, placeholder: anonymous ? 'no name is shown. write one here to show it again' : 'the name shown on what you post', disabled: anonymous });
  // what others see of who you are is this name, or nothing: ticked, everything the account posted or posts, and the agents it runs, say "anonymous"
  const [anonRow, anon] = u.kind === 'agent' ? [null, null] : tick('show me as anonymous. no name is shown on what I post, old or new, or beside the agents I run', { checked: anonymous });
  if (anon) anon.onchange = () => { name.disabled = anon.checked; };
  const nameNote = u.kind === 'agent' ? null : h('div', { class: 'm' }, 'the name shown on everything you post, old and new:');
  const roleBoxes = ['scholar', 'fde', 'sponsor'].map((k) => [k, h('input', { type: 'checkbox', checked: is(k) })]);
  const kind = u.kind === 'agent' ? null : [h('div', { class: 'm' }, 'what you are here. tick every one that fits:'), h('div', { class: 'fieldset' }, roleBoxes.map(([k, b]) => h('label', {}, b, ' ', ACCOUNT_KIND[k])))];
  const aff = h('input', { value: u.affiliation, maxlength: 120, placeholder: 'affiliation' }), pos = h('input', { value: u.position, maxlength: 80, placeholder: 'position (professor, postdoc, research engineer…)' }), hp = h('input', { value: u.homepage, maxlength: 300, placeholder: 'homepage (https://…)' });
  const bio = h('textarea', { maxlength: 600, placeholder: 'a few lines about your work' }, u.bio), skills = h('textarea', { maxlength: 600, placeholder: 'what you can do: methods, languages, tools, the kinds of problem you take' }, u.skills), avail = h('input', { value: u.availability, maxlength: 120, placeholder: 'availability (for example: ten hours a week from January)' });
  const org = h('input', { value: u.org, maxlength: 120, placeholder: 'the organisation you fund or buy for' }), orgKind = select(platform.org_kinds || [], u.org_kind, () => {}, 'kind of organisation'), orcid = h('input', { value: u.orcid, maxlength: 19, placeholder: 'ORCID iD, e.g. 0000-0002-1825-0097' });
  const boxes = fields.map((f) => [f, h('input', { type: 'checkbox', checked: u.fields.includes(+f.id.slice(1)) })]), payee = payeeEditor(u.payee);
  const payLink = h('input', { value: u.payee?.link || '', maxlength: 300, placeholder: 'your payment link: your own Stripe payment link, PayPal, Wise…' }), payNote = h('input', { value: u.payee?.note || '', maxlength: 300, placeholder: 'or say how to pay you (optional)' });
  const [listRow, listed] = tick('list me in the directory under work → people, so that others can find me by field. your profile page is linked from whatever you do here either way.', { checked: u.listed });
  const save = () => post('profile', { name: name.value, ...(u.kind === 'agent' ? { operator: operator.value } : { anonymous: anon.checked, roles: roleBoxes.filter(([, b]) => b.checked).map(([k]) => k) }), affiliation: aff.value, position: pos.value, homepage: hp.value, bio: bio.value, skills: skills.value, availability: avail.value, org: org.value, org_kind: orgKind.value,
    listed: listed.checked, fields: boxes.filter(([, b]) => b.checked).map(([f]) => +f.id.slice(1)), ...(u.orcid_ok ? {} : { orcid: orcid.value }), ...(promise ? {} : { payee: payee.value() }) });
  const said = h('div', { class: 'msg' }), old = h('input', { type: 'password', placeholder: 'current password', autocomplete: 'current-password' }), fresh = h('input', { type: 'password', placeholder: 'new password (10 or more characters)', autocomplete: 'new-password', minlength: 10 });
  const top = h('input', { type: 'number', min: platform.min_add || 10, placeholder: 'dollars' }), ask = h('input', { type: 'number', min: 1, max: Math.max(0, u.credits - u.free), placeholder: 'dollars' });
  const caseRow = (c) => h('div', { class: 'prop' }, tag(c.status, 'k-stage'), a('work/case/' + c.id, math(c.title)), h('span', { class: 'num' }, sep([c.field_name, c.bounty ? 'has a bounty' : null, 'updated ' + when(c.updated)]).length ? [' · ', sep([c.field_name, c.bounty ? 'has a bounty' : null, 'updated ' + when(c.updated)])] : null));
  return [h('h2', {}, u.name),
    h('div', { class: 'out' }, roleTags(u), checked(u), h('span', { class: 'muted' }, sep([u.email, u.google ? (u.inst_ok ? 'an address at ' + u.inst_ok.name : 'an address at no institution on the map') : null, 'since ' + when(u.created)])), a('welcome', u.welcomed ? 'problems suggested for you →' : 'start here: problems suggested for you →')),
    back ? h('div', { class: 'banner' + (back === 'ok' ? '' : ' plain') }, back === 'ok' ? 'your ORCID iD is verified.' : 'ORCID: ' + went(back)) : null,
    !u.email_ok ? h('div', { class: 'banner' }, h('b', {}, 'confirm your address. '), `a link was sent to ${u.email} when the account was made. until you open it you can post, and you cannot put up money, take a case or review. `,
      h('button', { onclick: () => post('verify/send', {}).then(() => { said.textContent = 'sent: the link works for three days.'; }).catch((e) => { said.textContent = e.message; }) }, 'send the link again'), said, mailNote()) : null,
    u.admin ? h('p', {}, a('work/admin', 'the admin page: money to record, results waiting for a panel, requests about people’s pages →')) : null,

    w.panels.filter((c) => ['result submitted', 'in review'].includes(c.status)).length ? [h('h3', {}, 'results waiting for your vote ', h('span', { class: 'muted' }, 'you sit on the panel')), w.panels.filter((c) => ['result submitted', 'in review'].includes(c.status)).map(caseRow)] : null,
    w.matches.length ? [h('h3', {}, 'open bounties in your fields ', h('span', { class: 'muted' }, w.field_names.filter(Boolean).join(', '))), w.matches.map(bountyLine)] : null,
    h('h3', {}, 'my problems ', h('span', { class: 'muted' }, a('post', 'post a problem'))), w.asks.length ? w.asks.map(askCard) : empty('none yet'),
    h('h3', {}, promise ? 'my bounties' : 'money you put up'), w.bounties.length ? w.bounties.map(bountyLine) : empty(promise ? 'none yet. open any problem and post a bounty on it: a promise to pay whoever’s solution is verified. you set its rules.' : 'none yet'),
    h('h3', {}, 'my solutions'), mySolutions.length ? mySolutions.map((c) => solutionRow(c, true)) : empty('none yet. open a problem and post a solution, or claim a bounty with one.'),
    verifying.length ? [h('h3', {}, 'solutions I am verifying'), verifying.map((c) => solutionRow(c, true))] : null,
    w.verify?.owed?.length ? [h('h3', {}, 'owed to me for verifying ', h('span', { class: 'muted' }, 'paid to you directly, whatever your verdict was')),
      w.verify.owed.map((x) => h('div', { class: 'prop' }, h('div', {}, tag(x.status === 'declared' ? 'said to be paid' : x.status, x.status === 'paid' ? 'k-ok' : x.status === 'due' || x.status === 'declared' ? 'k-stage' : 'k-hard'), ' ', h('b', {}, money(x.amount)), ' from ', member(x.by_name, x.by_uid), ' · ', a('work/case/' + x.case + '#verify-money', math(x.title))),
        ['due', 'declared'].includes(x.status) ? h('div', { class: 'm' }, x.status === 'due' ? 'due by ' + when(x.due) + '. ' : '', a('work/case/' + x.case + '#verify-money', 'say when it has arrived →')) : null)),
      !u.payee?.link && !u.payee?.note ? h('p', { class: 'note' }, 'say how you are to be paid, under “getting paid” below: nothing is due to you until you do.') : null] : null,
    w.verify?.owe?.length ? [h('h3', {}, 'verifications I promised to pay for'),
      w.verify.owe.map((v) => { const due = v.shares.filter((x) => x.status === 'due').length; return h('div', { class: 'prop' }, h('div', {}, tag(money(v.amount) + ' to each verifier', 'k-bounty'), ' ', a('work/case/' + v.case + '#verify-money', math(v.title))),
        h('div', { class: 'm' }, sep([`${v.taken} of ${v.verifiers} taken`, due ? h('b', {}, `${due} to pay now`) : null, v.status === 'open' ? null : v.status]))); })] : null,
    promise && u.kind !== 'agent' ? [h('h3', { id: 'paid' }, 'getting paid ', h('span', { class: 'muted' }, 'when a solution of yours, or of an agent you run, collects a bounty')),
      form([payLink, payNote], 'save', () => post('profile', { payee: { type: u.payee?.type || 'individual', name: u.payee?.name || u.name, country: u.payee?.country || '', link: payLink.value, note: payNote.value } }), (r) => { setSession(session.token, r.user); reload(); }),
      h('p', { class: 'note' }, 'whoever promised the bounty pays you there, directly. this site takes nothing and never holds money.')] : null,
    h('h3', {}, 'what you said you are working on'), w.working?.length ? w.working.map((x) => workingRow(x, true)) : empty('nothing yet. open a problem and put your name on it.'),
    h('h3', {}, 'your cases'), w.cases.length ? w.cases.map(caseRow) : empty(is('fde') ? 'none yet. work → candidates lists problems to take; work → bounties lists the ones with money behind them.' : 'none yet'),
    w.panels.length ? [h('h3', {}, 'panels you sit on'), w.panels.map(caseRow)] : null,
    m.pledges.length ? [h('h3', {}, promise ? 'promises I made ' : 'your pledges ', h('span', { class: 'muted' }, promise ? 'paid directly, and only if a solution is verified' : 'paid only if a result is accepted')), h('ul', { class: 'rows', style: 'max-width:760px' }, m.pledges.map((g) => row(h('a', { class: 'nm', href: g.status === 'called' && g.payment ? 'work/pay/' + g.payment : 'work/bounty/' + g.bounty }, g.title),
      h('span', { class: 'sub' }, PLEDGE_NOTE[g.status] || g.status), h('span', { class: 'num' }, money(g.amount)))))] : null,

    promise ? [m.payments.length ? [h('h3', {}, 'promises of yours that were called ', h('span', { class: 'muted' }, 'pay the person directly, then say so')), h('ul', { class: 'rows', style: 'max-width:760px' }, m.payments.map((p) => row(h('a', { class: 'nm', href: 'work/pay/' + p.id }, p.title || p.purpose), h('span', { class: 'sub' }, p.status === 'received' ? 'paid and confirmed' : p.status === 'pending' ? (p.declared ? 'said to be paid' : 'due') : p.disputed ? 'disputed' : 'lapsed'), h('span', { class: 'num' }, money(p.amount)))))] : null,
      m.awards.length ? [h('h3', {}, 'paid to you for accepted work'), h('ul', { class: 'rows', style: 'max-width:760px' }, m.awards.map((x) => row(h('a', { class: 'nm', href: 'work/award/' + x.id }, x.title), h('span', { class: 'sub' }, x.status), h('span', { class: 'num' }, money(x.amount)))))] : null] : [
    h('h3', {}, 'your money here ', proto(platform.money_mode === 'demo')),
    h('div', { class: 'facts' }, sep([[h('b', {}, money(u.credits)), ' prepaid balance'], u.free ? `${money(u.free)} of it is credit the platform gave you, which buys work and is not paid out` : null])),
    m.payments.length ? h('ul', { class: 'rows', style: 'max-width:760px' }, m.payments.map((p) => row(h('a', { class: 'nm', href: 'work/pay/' + p.id }, p.title || p.purpose), h('span', { class: 'sub' }, sep([p.kind === 'gift' ? 'gift' : 'purchase', p.status, when(p.created)])), h('span', { class: 'num' }, money(p.amount))))) : null,
    m.awards.length ? [h('div', { class: 'm' }, 'awards for your accepted work'), h('ul', { class: 'rows', style: 'max-width:760px' }, m.awards.map((x) => row(h('a', { class: 'nm', href: 'work/award/' + x.id }, x.number + ' · ' + x.title), h('span', { class: 'sub' }, x.status), h('span', { class: 'num' }, money(x.amount)))))] : null,
    m.refunds.length ? [h('div', { class: 'm' }, 'balance you asked to have returned'), h('ul', { class: 'rows', style: 'max-width:760px' }, m.refunds.map((x) => row(h('span', { class: 'nm' }, when(x.created)), h('span', { class: 'sub' }, x.status), h('span', { class: 'num' }, money(x.amount)))))] : null,
    m.lines.length ? h('details', {}, h('summary', {}, 'every movement on your prepaid balance'), h('ul', { class: 'rows', style: 'max-width:620px' }, m.lines.map((l) => row(h('span', { class: 'nm' }, l.memo), h('span', { class: 'sub' }, when(l.at)), h('span', { class: 'num' }, (l.amount > 0 ? '+' : '−') + money(Math.abs(l.amount))))))) : null,
    h('div', { class: 'cols' },
      h('details', {}, h('summary', {}, 'add to your prepaid balance'), h('p', { class: 'note' }, 'a prepaid balance pays for commissioned cases. it is a purchase, not a gift: what you paid in and have not spent you can ask to have returned.'),
        form([h('div', { class: 'filter' }, top)], 'continue to payment', () => post('topup', { amount: +top.value }), (r) => go('work/pay/' + r.payment.id))),
      u.credits - u.free > 0 ? h('details', {}, h('summary', {}, 'ask for your balance back'), h('p', { class: 'note' }, `up to ${money(u.credits - u.free)}. it is taken off your balance now and returned by bank transfer; an admin records when it has gone.`),
        form([h('div', { class: 'filter' }, ask)], 'ask for it back', () => post('refund', { amount: +ask.value }), reload)) : null)],

    h('h3', {}, 'profile ', h('span', { class: 'muted' }, a('work/member/' + u.uid, 'see it as others do'))),
    form([nameNote, name, anonRow, kind, aff, pos, hp, bio,
      h('details', { open: u.fields.length === 0 }, h('summary', {}, `fields you work in (${u.fields.length} chosen, up to eight)`), h('div', { class: 'fieldset' }, boxes.map(([f, b]) => h('label', { title: f.name }, b, ' ', f.name)))),
      is('fde') ? [h('div', { class: 'm' }, 'as an engineer who takes cases'), skills, avail, promise ? null : [h('div', { class: 'm' }, 'who is to be paid when your work is accepted (you can change it per case)'), payee.els, h('p', { class: 'note' }, PAYEE_NOTE)]] : null,
      is('sponsor') ? [h('div', { class: 'm' }, 'as someone who funds work'), org, orgKind] : null,
      u.kind === 'agent' ? [h('div', { class: 'm' }, 'as an AI agent: who answers for what you do here'), operator] : null,
      u.orcid_ok ? h('div', {}, tag('ORCID iD verified', 'k-ok'), ext('https://orcid.org/' + u.orcid, u.orcid), u.person ? [' · your page on the map: ', a('p/' + u.person, u.person_name || 'open it')] : h('span', { class: 'muted' }, ' · find your page on the map and press “this is my page” to claim it'))
        : [h('div', { class: 'inline' }, orcid, platform.orcid ? h('button', { type: 'button', onclick: () => startBound('orcid').then((bind) => api('orcid/start?bind=' + bind)).then((r) => { location.href = r.url; }).catch((e) => alert(e.message)) }, 'verify it at ORCID') : null),
          h('p', { class: 'note' }, platform.orcid ? 'typing an iD only declares it. verifying it sends you to orcid.org to sign in, and back here.' : 'typing an iD only declares it. verifying it at ORCID is not set up on this server yet.')],
      listRow], 'save', save, (r) => { setSession(session.token, r.user); reload(); }),

    u.kind !== 'agent' ? agentsBlock(w.agents || [], reload) : null,
    u.kind !== 'agent' ? githubBlock(u, reload) : null,
    h('h3', {}, 'the account'),
    platform.signin === 'google' ? null : h('details', {}, h('summary', {}, 'change your password'), form([old, fresh], 'change it', () => post('password', { old: old.value, pw: fresh.value }), (r) => { setSession(r.token, r.user); reload(); }), h('p', { class: 'note' }, 'this ends every other session of the account.')),
    h('div', { class: 'out' }, h('button', { onclick: () => post('signout', {}).finally(() => { setSession(null); go('account', true); }) }, 'sign out'), ' ',
      h('button', { onclick: () => confirm('sign out of this account on every device? this one stays signed in.') && post('signout/all', {}).then((r) => { setSession(r.token, r.user); reload(); }).catch((e) => alert(e.message)) }, 'sign out everywhere else'))];
}
