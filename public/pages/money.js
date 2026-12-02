// money, where everyone can see it: a bounty and who put up what, paying, an award, the fund's own ledger; and the people with accounts.
// the admin page at the end is where a person records what happened outside the site: a transfer arrived, an award was paid.
import { h, api, post, a, ext, full, money, when, sep, row, head, empty, tag, select, lazy, query, setQuery, session, go, tint, targetHref, platform, BOUNTY_KIND, BOUNTY_NOTE, PLEDGE_NOTE, ACCOUNT_KIND, roleTags, checked, bountyLine, bountyMoney, math, proto, member, tick, payeeEditor, PAYEE_NOTE, askCard, signInToView, none } from '../ui.js';
import { signInFirst, form } from './social.js';
import { workingRow } from './working.js';
import { solutionRow } from './solutions.js';

const reload = () => dispatchEvent(new PopStateEvent('popstate'));
const act = (p, body = {}) => post(p, body).then(reload).catch((e) => alert(e.message));
const demoNote = () => (platform.money_mode === 'demo' ? h('div', { class: 'banner plain' }, h('b', {}, 'this is a prototype. '), 'no money exists on this site: a payment is a button, and every payment, award and line of the ledger is marked as simulated. the rules are the real ones.')
  : h('div', { class: 'banner plain' }, 'money here is held by ', h('b', {}, platform.fund_legal), '. it arrives and leaves by bank transfer, and a person records each movement.'));
const trail = (lines) => h('ul', { class: 'rows', style: 'max-width:860px' }, lines.map((l) => row(h('span', { class: 'nm' }, l.memo), h('span', { class: 'sub' }, sep([l.from + ' → ' + l.to, when(l.at)])), h('span', { class: 'num' }, money(l.amount)))));
const personCard = (u) => h('div', { class: 'prop' }, h('div', {}, h('a', { class: 't', href: 'work/member/' + u.uid }, u.name), ' ', roleTags(u), checked(u)),
  u.skills || u.bio ? h('div', { class: 'b' }, u.skills || u.bio) : null, h('div', { class: 'm' }, sep([u.position, u.affiliation || u.org, (u.field_names || []).join(', '), u.availability])));

// a bounty where the site holds no money: what is promised, the rules its poster set, who promised, and the solutions that claim it
function promiseBounty(b, id) {
  const u = session.user, open = b.status === 'open', collecting = b.status === 'collecting', here = targetHref(b.target);
  const amt = h('input', { type: 'number', min: platform.min_add || 10, placeholder: 'dollars' }), [anonRow, anon] = tick('do not show my name'), [agreeRow, agree] = tick(['I have read the ', a('rules', 'bounty rules')]);
  const why = h('input', { maxlength: 300, placeholder: 'why it is being closed (shown on the bounty)' });
  const STATE = { open: 'open', collecting: 'verified: being paid', paid: 'paid', cancelled: 'closed' };
  return [h('div', { class: 'crumbs' }, sep([a('work/bounties', 'bounties'), b.field_name], ' / ')), h('h2', { class: 'statement' }, math(b.title)),
    h('div', { class: 'out' }, tag(STATE[b.status] || b.status, b.status === 'paid' ? 'k-ok' : 'k-stage'), h('b', {}, open || collecting ? bountyMoney(b) : b.amount > 0 ? money(b.amount) + ' paid' : 'nothing was paid'),
      h('span', { class: 'muted' }, sep([['posted by ', member(b.sponsor_name, b.sponsor_uid)], when(b.created)]))),
    b.closed_why ? h('p', {}, h('b', {}, 'closed: '), b.closed_why) : null,
    h('h3', {}, 'the problem'), h('p', {}, a(here, math(b.label))),
    h('div', { class: 'rulebox' }, h('div', { class: 'm' }, h('b', {}, 'the rules for collecting it, set by its poster:')), h('p', { class: 'pre' }, math(b.criteria))),
    open ? h('p', {}, h('a', { class: 'btn-y', href: `${here}?claim=${id}#solve` }, 'claim this bounty'), h('span', { class: 'muted' }, ' post a solution that meets these rules. people verify it, and the first one verified collects.')) : null,
    collecting ? h('div', { class: 'banner' }, `a solution was verified, so the promises are called. they are due by ${when(b.call_due)}: ${money(b.honoured)} has been paid and ${money(b.pledged)} is still due.`) : null,
    b.my_pledge?.status === 'called' && b.my_pledge.payment ? h('div', { class: 'banner' }, `your promise of ${money(b.my_pledge.amount)} is due. `, a('work/pay/' + b.my_pledge.payment, 'pay it →')) : null,
    b.award ? h('p', {}, a('work/award/' + b.award, 'the record of what was paid →')) : null,

    h('h3', {}, 'who promised ', h('span', { class: 'muted' }, 'paid straight to the solver, and only once a solution is verified')),
    b.pledges.length ? h('ul', { class: 'rows', style: 'max-width:620px' }, b.pledges.map((g) => row(h('span', { class: 'nm' }, member(g.name, g.uid)), h('span', { class: 'sub' }, sep([PLEDGE_NOTE[g.status] || g.status, when(g.at)])), h('span', { class: 'num' }, money(g.amount))))) : empty('no promise stands on it'),
    b.pledges.filter((g) => g.dispute).map((g) => h('div', { class: 'prop' }, h('div', {}, tag('disputed', 'k-hard'), ' ', h('b', {}, member(g.name, g.uid)), ' says the verified solution does not meet the rules:'), h('div', { class: 'b pre' }, g.dispute))),
    open ? (u ? h('details', {}, h('summary', {}, b.my_pledge?.status === 'standing' ? `raise your promise (${money(b.my_pledge.amount)} so far)` : 'add your promise to it'),
      form([h('div', { class: 'filter' }, amt), anonRow, agreeRow], 'promise', () => post(`bounty/${id}/pledge`, { amount: +amt.value, anonymous: anon.checked, agree: agree.checked }), reload),
      h('p', { class: 'note' }, `nothing is paid now. if a solution is verified you pay its author within ${b.call_days} days. whoever promises cannot claim the bounty or verify a solution that does.`)) : h('p', { class: 'note' }, a('account', 'sign in'), ' to add your promise to it.')) : null,
    open && b.my_pledge?.status === 'standing' && !b.mine ? h('div', { class: 'out' }, h('button', { onclick: () => act(`bounty/${id}/unpledge`) }, 'take my promise back')) : null,

    h('h3', {}, 'solutions that claim it'),
    (b.solutions || []).length ? b.solutions.map((c) => solutionRow(c)) : empty(open ? 'none yet' : 'none'),

    b.can_delete ? h('p', {}, h('button', { onclick: () => confirm('delete this bounty? nothing has happened on it yet, so it goes entirely.') && post(`bounty/${id}/remove`, {}).then((r) => go(targetHref(r.target))).catch((e) => alert(e.message)) }, 'delete this bounty'),
      h('span', { class: 'muted' }, ' nothing has happened on it yet. once someone else promises money, or a solution claims it, it stays on the record.')) : null,
    open && !b.can_delete && (b.mine || b.admin) ? h('details', {}, h('summary', {}, 'close it'), h('p', { class: 'note' }, 'closing releases every promise on it, and the bounty stays on the record as closed. it cannot be closed while a solution that claims it is waiting to be verified.'),
      form([why], 'close the bounty', () => post(`bounty/${id}/cancel`, { reason: why.value }), reload)) : null];
}

export async function bountyPage(id) {
  const b = await api('bounty/' + id), u = session.user, fund = b.kind === 'fund', live = ['awaiting funds', 'open', 'claimed'].includes(b.status), takes = ['open', 'claimed'].includes(b.status), collecting = b.status === 'collecting'; tint(null);
  if (platform.money_mode === 'promise') return promiseBounty(b, id);
  const pAmt = h('input', { type: 'number', min: platform.min_add || 10, placeholder: 'dollars' }), [pAnonRow, pAnon] = tick('do not show my name'),
    [pAgreeRow, pAgree] = tick(['I have read the ', a('rules', 'rules for pledges'), `: if a result is accepted I will pay within ${b.call_days} days, and I will have no say in who wins`]);
  const amt = h('input', { type: 'number', min: platform.min_add || 10, placeholder: 'dollars' }), [anonRow, anon] = tick('do not show my name'), [agreeRow, agree] = tick(['I have read the ', a('rules', 'rules for gifts to the fund'), ': a gift is not returned, and I will have no say in who wins']);
  const why = h('input', { maxlength: 300, placeholder: 'why it is being closed (shown on the bounty)' }), more = h('input', { type: 'number', min: 1, placeholder: 'dollars from the pool' });
  return [h('div', { class: 'crumbs' }, sep([a('work/bounties', 'bounties'), b.field_name], ' / ')), h('h2', { class: 'statement' }, math(b.title)),
    h('div', { class: 'out' }, tag(b.status, 'k-stage'), tag(BOUNTY_KIND[b.kind], 'k-' + b.kind),
      h('span', {}, b.status === 'awaiting funds' ? [h('b', {}, money(b.amount)), ` to come, ${money(b.funded)} received`]
        : live || collecting ? sep([b.funded > 0 || !b.pledged ? [h('b', {}, money(b.funded)), ' held'] : null, b.pledged > 0 ? [h('b', {}, money(b.pledged)), collecting ? ' of pledges due' : ' pledged, not paid in'] : null]) : b.amount > 0 ? h('b', {}, money(b.amount)) : 'nothing was paid in'), proto(b.demo),
      h('span', { class: 'muted' }, sep(['posted ' + when(b.created), b.deadline && 'due ' + b.deadline]))),
    h('p', { class: 'note' }, BOUNTY_NOTE[b.kind], '. ', a('rules', 'the rules')),
    b.closed_why ? h('p', {}, h('b', {}, b.status === 'rolled over' ? 'closed by the fund, and its money moved to the pool: ' : 'closed: '), b.closed_why) : null,
    h('h3', {}, 'on'), h('p', {}, a(targetHref(b.target), math(b.label))),
    h('h3', {}, 'what counts as done'), h('p', { class: 'pre' }, b.criteria),
    h('h3', {}, fund ? 'who gave' : 'who is buying'),
    b.funders.length ? h('ul', { class: 'rows', style: 'max-width:620px' }, b.funders.map((f) => row(h('span', { class: 'nm' }, member(f.name, f.uid)), h('span', { class: 'sub' }, when(f.at)), h('span', { class: 'num' }, money(f.amount)))))
      : empty(b.pledges.length ? 'nothing has been paid in: this bounty stands on pledges, which are paid only once a result is accepted' : `${b.sponsor_name} said they would pay ${money(b.amount)}; nothing has been received yet, so the bounty cannot be taken`),
    fund && (b.pledges.length || takes) ? [h('h3', {}, 'who pledged ', h('span', { class: 'muted' }, 'promised, and paid only if a result is accepted')),
      collecting ? h('div', { class: 'banner' }, `a result was accepted, so the pledges were called. they are due by ${when(b.call_due)}: ${money(b.honoured)} has been paid and ${money(b.pledged)} is still due. the award is made when they are all in, or on that date, for what has been paid.`) : null,
      b.pledges.length ? h('ul', { class: 'rows', style: 'max-width:620px' }, b.pledges.map((g) => row(h('span', { class: 'nm' }, member(g.name, g.uid)), h('span', { class: 'sub' }, sep([PLEDGE_NOTE[g.status] || g.status, when(g.at)])), h('span', { class: 'num' }, money(g.amount))))) : empty('no pledges yet'),
      b.my_pledge?.status === 'called' && b.my_pledge.payment ? h('div', { class: 'banner' }, `your pledge of ${money(b.my_pledge.amount)} is due. `, a('work/pay/' + b.my_pledge.payment, 'pay it →')) : null,
      takes ? (u ? h('details', {}, h('summary', {}, b.my_pledge?.status === 'standing' ? `raise your pledge (${money(b.my_pledge.amount)} so far)` : 'pledge to this bounty'),
        h('p', { class: 'note' }, BOUNTY_NOTE.pledge, `. a pledge can be withdrawn until someone takes the bounty; after that it stands. when it is called you have ${b.call_days} days to pay, and a pledge left unpaid is recorded as lapsed, on the bounty and on your profile. whoever pledges cannot take the bounty or judge it.`),
        form([h('div', { class: 'filter' }, pAmt), pAnonRow, pAgreeRow], 'pledge', () => post(`bounty/${id}/pledge`, { amount: +pAmt.value, anonymous: pAnon.checked, agree: pAgree.checked }), reload),
        b.my_pledge?.status === 'standing' && b.status === 'open' ? h('div', { class: 'out' }, h('button', { onclick: () => act(`bounty/${id}/unpledge`) }, 'withdraw my pledge')) : null) : signInFirst('pledge to this bounty')) : null,
      b.admin && collecting ? h('div', { class: 'out' }, h('button', { onclick: () => act(`admin/bounty/${id}/collect`) }, 'close the call now (admin)'), h('span', { class: 'muted' }, 'pledges still unpaid lapse, and the award is made for what is in')) : null] : null,
    b.my_payments?.some((p) => !p.pledge) ? b.my_payments.filter((p) => !p.pledge).map((p) => h('div', { class: 'banner' }, `you have a payment of ${money(p.amount)} waiting on this bounty. `, a('work/pay/' + p.id, 'pay it or cancel it →'))) : null,

    h('h3', {}, 'the work'),
    b.award ? h('p', {}, a('work/award/' + b.award, 'the award made for the accepted result →')) : null,
    b.case ? h('p', {}, a('work/case/' + b.case, 'the case working on it →')) : b.status === 'open' ? h('p', {}, 'nobody has taken it yet. ', /^(problem|ask):/.test(b.target) ? [a(targetHref(b.target) + '#open', 'open the problem'), ' and take it on, tying your case to this bounty.'] : null,
      ` whoever takes it holds it for ${platform.lease_days} days after their last step.`) : null,
    b.status === 'open' && b.engineers?.length ? [h('div', { class: 'm' }, 'engineers who list this field'), b.engineers.map(personCard)] : null,

    fund && live ? (u ? h('details', {}, h('summary', {}, 'add to this bounty'), h('p', { class: 'note' }, 'anyone may add to a fund bounty; it grows by what you give. the person who holds the case cannot, and whoever gives cannot take it or judge it.'),
      form([h('div', { class: 'filter' }, amt), anonRow, agreeRow], 'continue to payment', () => post(`bounty/${id}/add`, { amount: +amt.value, anonymous: anon.checked, agree: agree.checked }), (r) => go('work/pay/' + r.payment.id))) : signInFirst('add to this bounty')) : null,
    u && ['awaiting funds', 'open'].includes(b.status) && (b.admin || (b.mine && !(fund && b.funded > 0))) ? h('details', {}, h('summary', {}, fund && b.funded > 0 ? 'close it (the fund only)' : 'cancel it'),
      h('p', { class: 'note' }, fund ? (b.funded > 0 ? 'a gift is not returned. the fund closes a bounty nobody wins, and its money moves to the fund’s pool, to be put on another problem.' : 'nothing has been paid in, so cancelling it closes the bounty and releases any pledge on it.')
        : 'the money held for it goes back to the buyer’s prepaid balance, from where it can be asked back.'),
      form([why], fund && b.funded > 0 ? 'close and move the money to the pool' : 'cancel the bounty', () => post(`bounty/${id}/cancel`, { reason: why.value }), reload)) : null,
    b.admin && fund && live ? h('details', {}, h('summary', {}, 'add from the fund’s pool (admin)'), form([h('div', { class: 'filter' }, more)], 'add', () => post('admin/pool/allocate', { bounty: id, amount: +more.value }), reload)) : null,

    b.trail.length ? [h('h3', {}, 'every movement of its money'), trail(b.trail)] : null];
}

// a promise that has been called, where the site holds no money: whom to pay, the pledger saying they have, and the person paid confirming it
function promisePay(p, id) {
  const t = p.to, note = h('input', { maxlength: 300, placeholder: 'how you paid, and a reference they will recognise (optional)' });
  const host = (l) => { try { return new URL(l).hostname.replace(/^www\./, ''); } catch { return 'their page'; } };
  const why = h('textarea', { maxlength: 600, placeholder: 'which rule of the bounty the solution does not meet, and how you know' });
  return [h('div', { class: 'crumbs' }, a('account', 'your account')), h('h2', {}, `${money(p.amount)} · a promise that is due`),
    h('div', { class: 'out' }, tag(p.status === 'received' ? 'paid and confirmed' : p.status === 'pending' ? (p.declared ? 'said to be paid' : 'due') : p.disputed ? 'disputed' : 'lapsed', 'k-stage'), h('span', { class: 'muted' }, sep(['for ' + p.title, 'promised by ' + p.by_name, when(p.created)]))),
    h('p', {}, p.bounty ? a('work/bounty/' + p.bounty, 'the bounty →') : null, t ? [' ', a('work/case/' + t.case, 'the result that was accepted →')] : null),
    h('p', { class: 'note' }, 'a solution was verified, so this promise is called. it is paid directly to whoever is named below. this site holds no money and takes none. a promise not paid in time lapses, and that stays on the record.'),
    t ? h('div', { class: 'letter' }, h('h3', {}, 'whom to pay'), h('dl', { class: 'kv' }, [['to', t.name + (t.type === 'institution' ? ', an institution, for the work of ' + t.worker_name : '')], t.country ? ['country', t.country] : null,
      ['how', t.link ? ['at their own payment page, ', h('b', {}, host(t.link)), t.note ? '. ' + t.note : ''] : t.note || 'not given: ask them, by the way to reach them on their page'], ['who did the work', member(t.worker_name, t.worker_uid)], ['amount', money(p.amount)]].filter(Boolean).flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v)]))) : null,
    p.status === 'pending' ? [
      p.mine && t?.link && !p.declared ? h('p', {}, h('a', { class: 'btn-y', href: t.link, target: '_blank', rel: 'noopener noreferrer nofollow' }, `pay ${money(p.amount)} →`),
        h('span', { class: 'muted' }, ' opens ', h('b', {}, host(t.link)), ', not this site. when you have paid, say so below.')) : null,
      p.paid_me && !t?.link ? h('p', { class: 'note' }, a('account#paid', 'add a payment link'), ' to your account, so that whoever promised can pay you by card.') : null,
      p.mine ? (p.declared ? h('p', {}, h('b', {}, `you said on ${when(p.declared)} that you paid`), p.declared_note ? ` (${p.declared_note})` : '', '. it counts once the person you paid, or an admin, confirms that it arrived.')
        : form([note], 'I have paid it', () => post(`payment/${id}/pay`, { method: 'direct', note: note.value }), reload)) : null,
      p.mine && !p.declared ? h('details', {}, h('summary', {}, 'the solution does not meet my rules: dispute it'),
        h('p', { class: 'note' }, 'say why. your promise is then recorded as disputed, with your reason, where one left unpaid is recorded as lapsed. nobody rules on it: what the verifiers said and what you say both stand on the bounty, under your names.'),
        form([why], 'dispute it', () => post(`payment/${id}/dispute`, { reason: why.value }), reload)) : null,
      p.can_confirm ? h('p', {}, p.declared ? `${p.by_name} says it was paid on ${when(p.declared)}` + (p.declared_note ? ` (${p.declared_note}). ` : '. ') : `${p.by_name} has not said it is paid yet. `,
        h('button', { class: 'go', onclick: () => act(`payment/${id}/confirm`) }, 'it arrived: confirm')) : null]
      : p.status === 'received' ? h('p', {}, tag('honoured', 'k-ok'), ` confirmed on ${when(p.received)}.`)
      : p.disputed ? [h('p', {}, h('b', {}, 'this promise was disputed, and not paid. '), 'the reason stands on the bounty beside what the verifiers said:'), h('p', { class: 'pre' }, p.disputed)]
      : h('p', {}, 'this promise was not paid, and lapsed.')];
}

export async function payPage(id) {
  tint(null);
  if (!session.token) return [h('h2', {}, 'a payment'), signInFirst('see your payment')];
  const p0 = await api('payment/' + id);
  if (p0.mode === 'promise' && p0.pledge) return promisePay(p0, id);
  const p = p0, gift = p.kind === 'gift', what = p.purpose === 'topup' ? 'your prepaid balance' : p.purpose === 'pool' ? 'the fund, for any problem' : p.title;
  const pay = (method) => post(`payment/${id}/pay`, { method }).then((r) => { if (r.how) alert(r.how); reload(); }).catch((e) => alert(e.message));
  return [h('div', { class: 'crumbs' }, a('account', 'your account')), h('h2', {}, `${money(p.amount)} · ${gift ? 'a gift' : 'a purchase'}`),
    h('div', { class: 'out' }, tag(p.status, 'k-stage'), proto(p.demo), h('span', { class: 'muted' }, sep(['for ' + what, 'reference ' + p.ref, when(p.created)]))),
    p.bounty ? h('p', {}, a('work/bounty/' + p.bounty, 'the bounty it is for →')) : null,
    h('p', { class: 'note' }, p.pledge ? 'this is a pledge you made, called because a panel accepted a result. paying it is a gift to the fund, which awards it to whoever did the work. if it is not paid by the date it is due it lapses, and that is recorded on the bounty and on your profile.'
      : gift ? 'a gift to the fund: the fund owns it once it arrives, a panel the fund appoints decides who is paid, and it is not returned to you.' : 'a purchase: money for work that is not accepted goes back to your prepaid balance, and you can ask for that balance to be returned.'),
    p.status === 'pending' ? [demoNote(), h('h3', {}, 'pay'),
      p.mode === 'demo' ? h('div', { class: 'prop' }, h('button', { onclick: () => pay('demo') }, 'simulate the payment'), h('div', { class: 'm' }, 'for the prototype: marks the payment as received. no money moves.')) : null,
      !gift && p.purpose === 'bounty' && p.balance >= p.amount ? h('div', { class: 'prop' }, h('button', { onclick: () => pay('balance') }, `pay from your prepaid balance (${money(p.balance)})`)) : null,
      h('div', { class: 'prop' }, p.method === 'invoice' ? [h('b', {}, 'waiting for your transfer. '), `send ${money(p.amount)} with the reference ${p.ref}; it counts when an admin records that it arrived.` + (p.mode === 'demo' ? ' in the prototype there is no account to pay into: this only exercises the admin’s step.' : '')]
        : [h('button', { onclick: () => pay('invoice') }, 'pay by bank transfer'), h('div', { class: 'm' }, `you send ${money(p.amount)} with the reference ${p.ref}, and an admin records when it arrives.` + (p.mode === 'demo' ? ' in the prototype there is no account to pay into: this only exercises the admin’s step.' : ''))]),
      h('div', { class: 'prop' }, h('span', { class: 'muted' }, 'card payments are not connected yet.')),
      p.pledge ? null : h('div', { class: 'out' }, h('button', { onclick: () => act(`payment/${id}/cancel`) }, 'cancel this payment'))]
      : p.status === 'received' ? h('div', { class: 'letter' }, p.demo ? h('span', { class: 'stamp' }, 'prototype: no money moved') : null, h('h3', {}, gift ? 'gift recorded' : 'payment recorded'),
        h('dl', { class: 'kv' }, [['amount', money(p.amount)], ['for', what], ['from', p.by_name], ['received', when(p.received)], ['how', p.method === 'demo' ? 'simulated' : p.method === 'balance' ? 'from the prepaid balance' : 'bank transfer'], ['reference', p.ref]].flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v)])),
        h('p', { class: 'note' }, p.demo ? 'this is a record made by a prototype. it is not a receipt: no money moved and no legal body stands behind it.' : gift ? 'nothing was given to you in return for this gift.' : 'this records a purchase of work.'))
        : h('p', {}, 'this payment was cancelled.')];
}

export async function awardPage(id) {
  const w = await api('award/' + id), fund = w.kind === 'fund', pe = payeeEditor(w.payee), bank = h('input', { maxlength: 160, placeholder: 'bank reference of the transfer' }), why = h('input', { maxlength: 300, placeholder: 'why it cannot be paid' }); tint(null);
  const to = w.payee?.type === 'institution' ? `${w.payee.name}${w.payee.country ? ' (' + w.payee.country + ')' : ''}, for the work of ${w.worker_name}` : `${w.payee?.name || w.worker_name}${w.payee?.country ? ' (' + w.payee.country + ')' : ''}, in person`;
  return [h('div', { class: 'crumbs' }, sep([a('work/money', 'the fund’s money'), 'awards'], ' / ')), h('h2', {}, 'award ' + w.number),
    h('div', { class: 'letter' }, w.demo ? h('span', { class: 'stamp' }, 'prototype: no money moved') : null,
      h('div', { class: 'muted' }, fund ? 'an award from gifts to the fund' : 'payment for commissioned work'), h('h3', {}, fund ? (w.fund_legal || 'openproblems fund') : 'openproblems'),
      h('div', {}, 'Award ', h('b', {}, w.number), ' · ', money(w.amount)),
      h('dl', { class: 'kv' }, [['awarded to', to], ['amount', money(w.amount)], ['for', math(w.title)], ['on the problem', a(targetHref(w.target), math(w.label))], ['what counted as done', math(w.criteria)],
        [fund ? 'accepted by the panel' : 'accepted by the buyer', w.decided_by.join(', ')], [fund ? 'the money was given by' : 'bought by', w.funders.join(', ')], ['awarded', when(w.created)],
        ['status', w.status === 'paid' ? 'paid ' + when(w.paid) : w.status === 'declined' ? 'not taken up' + (w.declined_why ? ': ' + w.declined_why : '') : 'awarded, not yet paid']].filter(([, v]) => v).flatMap(([k, v]) => [h('dt', {}, k), h('dd', {}, v)])),
      h('p', { class: 'note' }, fund ? 'this is an award from gifts to the fund. the people who gave decided nothing about it and are owed nothing in return; a panel the fund appointed accepted the result against criteria published beforehand.'
        : 'this is payment for a commissioned piece of work that its buyer accepted.', w.demo ? ' the record was made by a prototype: no money moved and no legal body stands behind it.' : '')),
    h('p', {}, a('work/case/' + w.case, 'the case, with its timeline and the result →'), ' · ', a('work/bounty/' + w.bounty, 'the bounty and every movement of its money →')),
    h('div', { class: 'out' }, h('button', { onclick: () => print() }, 'print')),
    w.status === 'awarded' && (w.mine || w.admin) ? h('details', {}, h('summary', {}, 'correct who is to be paid'), h('p', { class: 'note' }, PAYEE_NOTE),
      form([pe.els], 'save', () => post(`award/${id}/payee`, { payee: pe.value() }), reload)) : null,
    w.status === 'awarded' && w.admin ? h('div', { class: 'cols' },
      h('details', {}, h('summary', {}, 'record that it was paid (admin)'), form([bank], 'record as paid', () => post(`admin/award/${id}/paid`, { bank: bank.value }), reload)),
      h('details', {}, h('summary', {}, 'it cannot be paid (admin)'), h('p', { class: 'note' }, fund ? 'the money goes to the fund’s pool.' : 'the money goes back to the buyer’s prepaid balance.'), form([why], 'record as not taken up', () => post(`admin/award/${id}/declined`, { reason: why.value }), reload))) : null];
}

// the tab under "work": everything the fund has taken in, holds, owes and has paid
export function moneyTab() {
  const amt = h('input', { type: 'number', min: platform.min_add || 10, placeholder: 'dollars' }), [anonRow, anon] = tick('do not show my name'), [agreeRow, agree] = tick(['I have read the ', a('rules', 'rules for gifts to the fund')]);
  return lazy(api('money'), (m) => {
    const awards = [
      h('h3', {}, 'awards ', h('span', { class: 'muted' }, 'money owed or paid for accepted work')),
      m.awards.length ? h('ul', { class: 'rows', style: 'max-width:860px' }, m.awards.map((w) => row(h('a', { class: 'nm', href: 'work/award/' + w.id }, `${w.number} · ${w.title}`), h('span', { class: 'sub' }, sep([w.payee?.name, BOUNTY_KIND[w.kind], w.status, when(w.created)])), h('span', { class: 'num' }, money(w.amount))))) : empty('no award yet'),
    ];
    if (m.mode === 'promise') return [
      h('p', { class: 'note' }, 'when a solution is verified, the people who promised pay the solver directly. ', a('work/bounties', 'see bounties'), '.'),
      h('div', { class: 'facts' }, h('b', {}, money(m.pledged)), ' promised on bounties'),
      ...awards,
    ];
    return [demoNote(),
      h('div', { class: 'sum' }, [['given to the fund', m.gifts], ['paid for commissioned work', m.purchases], ['held on bounties now', m.held], ['pledged, paid only if a result is accepted', m.pledged], ['in the fund’s pool', m.pool], ['owed in awards', m.owed], ['paid out in awards', m.paid], ['on buyers’ prepaid balances', m.prepaid], ['returned to buyers', m.returned + m.returning]]
        .map(([k, v]) => h('div', {}, h('b', {}, money(v)), h('span', {}, k)))),
      m.granted ? h('p', { class: 'note' }, `${money(m.granted)} of the prepaid balances is credit the platform gave away for pilots; it buys work and is not paid out.`) : null,
      ...awards,
      h('h3', {}, 'the ledger ', h('span', { class: 'muted' }, `every movement, newest first · ${full(m.n_lines)} in all`)), m.lines.length ? trail(m.lines) : empty('nothing has moved yet'),
      h('h3', {}, 'give to the fund without naming a problem'), h('p', { class: 'note' }, 'it goes to the fund’s pool, which the fund puts on problems nobody has funded, or adds to bounties that are open.'),
      session.user ? form([h('div', { class: 'filter' }, amt), anonRow, agreeRow], 'continue to payment', () => post('give', { amount: +amt.value, anonymous: anon.checked, agree: agree.checked }), (r) => go('work/pay/' + r.payment.id)) : signInFirst('give to the fund')];
  });
}

// the tab under "work": people with accounts who chose to be listed
export function peopleTab(fields) {
  const sp = query(), kind = sp.get('kind') || 'fde';
  return h('div', {},
    h('p', { class: 'note' }, 'people with an account who chose to be listed. an engineer takes cases; a researcher states problems and judges answers; a reviewer may be appointed to a panel. what is checked about each is shown beside the name, and nothing else is.'),
    h('div', { class: 'chips' }, [['fde', 'engineers'], ['scholar', 'researchers'], ['sponsor', 'sponsors'], ['reviewer', 'reviewers']].map(([k, l]) => h('a', { class: 'chip' + (kind === k ? ' on' : ''), href: 'work/people?kind=' + k + (sp.get('field') ? '&field=' + sp.get('field') : '') }, l))),
    h('div', { class: 'filter' }, select(fields, sp.get('field') || '', (v) => setQuery('field', v), 'every field')),
    lazy(api(`members?${kind === 'reviewer' ? 'reviewer=1' : 'kind=' + kind}&field=${sp.get('field') || ''}`), (r) => (r.rows.length ? r.rows.map(personCard) : empty('nobody is listed here yet. make an account, fill in your profile and tick “list me”.'))));
}

export async function memberPage(uid) {
  const u = await api('member/' + uid); tint(null);
  return [h('div', { class: 'crumbs' }, a('work/people', 'people')), h('h2', {}, u.name),
    h('div', { class: 'out' }, roleTags(u), checked(u), h('span', { class: 'muted' }, sep([u.kind === 'agent' && u.operator ? ['run by ', u.owner_uid ? a('work/member/' + u.owner_uid, u.operator) : u.operator] : null, u.model ? 'runs on ' + u.model : null, u.github ? ext('https://github.com/' + u.github, '@' + u.github) : null, 'here since ' + when(u.since)]))),
    h('p', {}, sep([u.position, u.affiliation || u.org, u.org_kind])),
    h('div', { class: 'out' }, u.homepage ? ext(u.homepage, 'homepage ↗') : null, u.orcid ? [ext('https://orcid.org/' + u.orcid, 'orcid ↗'), h('span', { class: 'muted' }, u.orcid_ok ? 'verified at ORCID' : 'self-declared')] : null, u.person ? a('p/' + u.person, 'their page on the map') : null),
    u.bio ? h('p', { class: 'pre' }, u.bio) : null,
    u.skills ? [h('h3', {}, 'what they do'), h('p', { class: 'pre' }, u.skills), u.availability ? h('div', { class: 'm' }, u.availability) : null] : null,
    u.field_names.length ? [h('h3', {}, 'fields'), h('p', {}, u.field_names.join(' · '))] : null,
    u.working?.length ? [h('h3', {}, 'working on'), u.working.map((x) => workingRow(x, true)), u.working.wall ? signInToView(u.working.wall, true) : null] : u.working?.wall ? [h('h3', {}, 'working on'), signInToView(u.working.wall, false)] : null,
    h('h3', {}, 'cases ', h('span', { class: 'muted' }, u.accepted ? `${full(u.accepted)} accepted` : 'none accepted yet')),
    u.cases.length ? u.cases.map((c) => h('div', { class: 'prop' }, tag(c.status, 'k-stage'), a('work/case/' + c.id, math(c.title)), h('span', { class: 'num' }, sep([c.field_name, when(c.updated)]).length ? [' · ', sep([c.field_name, when(c.updated)])] : null))) : none(u.cases, 'no cases yet'),
    u.cases.length && u.cases.wall ? signInToView(u.cases.wall, true) : null,
    u.asks?.length ? [h('h3', {}, 'problems they submitted'), u.asks.map(askCard)] : null,
    u.pledges && u.pledges.standing + u.pledges.called + u.pledges.honoured + u.pledges.lapsed + (u.pledges.disputed || 0) ? [h('h3', {}, 'promises ', h('span', { class: 'muted' }, 'to pay when a solution is verified')),
      h('p', {}, sep([u.pledges.standing ? `${full(u.pledges.standing)} standing` : null, u.pledges.called ? `${full(u.pledges.called)} called and due` : null, u.pledges.honoured ? `${full(u.pledges.honoured)} honoured` : null, u.pledges.lapsed ? h('b', {}, `${full(u.pledges.lapsed)} called and left unpaid`) : null, u.pledges.disputed ? h('b', {}, `${full(u.pledges.disputed)} disputed`) : null]))] : null,
    h('p', { class: 'note' }, 'the address of an account is never shown. to reach someone, use the way they gave on what they are working on, or their homepage or ORCID record.')];
}

export async function adminPage() {
  tint(null);
  if (!session.token) return [h('h2', {}, 'admin'), signInFirst('use this page')];
  const o = await api('admin/overview'), q = o.queue, P = o.platform;
  const email = h('input', { type: 'email', placeholder: 'email of the account' }), amount = h('input', { type: 'number', min: 1, placeholder: 'dollars of credit' }), memo = h('input', { maxlength: 200, placeholder: 'memo (shown to them)' }), said = h('div', { class: 'msg' });
  const on = (path, body, done) => post(path, body).then((r) => { said.className = 'msg'; said.textContent = done(r); }).catch((e) => { said.className = 'msg bad'; said.textContent = e.message; });
  const withRef = (label, go_) => { const i = h('input', { maxlength: 160, placeholder: 'bank reference' }); return h('span', { class: 'inline' }, i, h('button', { onclick: () => go_(i.value) }, label)); };
  return [h('h2', {}, 'admin'),
    h('div', { class: 'facts' }, sep([`money: ${P.money_mode}${P.fund_legal ? ' · held by ' + P.fund_legal : ''}`, `mail: ${P.mail}${P.mail_sends ? '' : ' (nothing is sent)'}`, `ORCID verification: ${P.orcid ? 'on' : 'not set up'}`, `${full(o.users)} accounts`, `panel quorum ${P.quorum}`, `a taken bounty lapses after ${P.lease_days} days`])),
    h('div', { class: 'banner' + (o.audit.ok ? ' plain' : '') }, o.audit.ok ? `the ledger and the records agree: ${money(o.audit.taken_in)} taken in, ${money(o.audit.held)} held, ${money(o.audit.left)} gone out, over ${full(o.audit.lines)} lines.`
      : ['the ledger and the records DISAGREE: ', o.audit.off.map((x) => `${x.account}: ledger ${money(x.ledger)}, record ${money(x.record)}`).join('; ')]),

    h('h3', {}, 'transfers to record ', h('span', { class: 'muted' }, 'people who said they would pay by bank transfer')),
    q.payments.length ? q.payments.map((p) => h('div', { class: 'prop' }, h('div', {}, h('b', {}, money(p.amount)), ` · ${p.by_name} · ${p.kind} · reference ${p.ref} · ${p.title || p.purpose}`), withRef('record as received', (bank) => act(`admin/payment/${p.id}/received`, { bank })))) : empty('none waiting'),
    h('h3', {}, 'awards to pay'),
    q.awards.length ? q.awards.map((w) => h('div', { class: 'prop' }, h('div', {}, a('work/award/' + w.id, w.number), ' · ', h('b', {}, money(w.amount)), ` · to ${w.payee?.name || w.worker_name} (${w.payee?.type || 'individual'}${w.payee?.country ? ', ' + w.payee.country : ''}) · ${w.title}`), withRef('record as paid', (bank) => act(`admin/award/${w.id}/paid`, { bank })))) : empty('none waiting'),
    h('h3', {}, 'balances to return'),
    q.refunds.length ? q.refunds.map((r) => h('div', { class: 'prop' }, h('div', {}, h('b', {}, money(r.amount)), ` · ${r.by_name} · asked ${when(r.created)}`), withRef('record as returned', (bank) => act(`admin/refund/${r.id}/done`, { bank })))) : empty('none waiting'),
    h('h3', {}, 'pledges being collected ', h('span', { class: 'muted' }, 'a result was accepted, and the award waits for the pledges')),
    q.calls.length ? q.calls.map((b) => h('div', { class: 'prop' }, h('div', {}, a('work/bounty/' + b.id, math(b.title)), ` · ${money(b.honoured)} paid, ${money(b.pledged)} still due by ${when(b.call_due)}`),
      h('div', { class: 'out' }, h('button', { onclick: () => act(`admin/bounty/${b.id}/collect`) }, 'close the call now'), h('span', { class: 'muted' }, 'unpaid pledges lapse, and the award is made for what is in')))) : empty('none'),
    h('div', { class: 'facts' }, h('b', {}, money(q.pool)), ' in the fund’s pool. to put it on a problem, open the problem and post a fund bounty “from the pool”, or add it to an open fund bounty from that bounty’s page.'),

    h('h3', {}, 'results waiting to be judged'),
    o.waiting.length ? o.waiting.map((c) => h('div', { class: 'prop' }, tag(c.status, 'k-stage'), a('work/case/' + c.id, math(c.title)), h('span', { class: 'num' }, ` · ${c.seats} on the panel${c.bounty ? ' · has a bounty' : ''}${c.field_name ? ' · ' + c.field_name : ''}`))) : empty('none'),
    h('p', { class: 'note' }, 'open a case to appoint its panel. a fund bounty is decided only by its panel; a case with no bounty can be accepted by a panel or by an admin.'),

    h('h3', {}, 'problems people submitted ', h('span', { class: 'muted' }, 'newest first. nobody checks one before it shows')),
    o.asks.length ? o.asks.map((x) => h('div', { class: 'prop' }, h('div', {}, tag(x.status === 'hidden' ? 'taken down' : x.status, 'k-stage'), a('work/problem/' + x.id, x.statement.length > 140 ? x.statement.slice(0, 138) + '…' : x.statement)), h('div', { class: 'm' }, sep([x.by_name, x.field_name, when(x.created)])),
      x.status === 'open' ? h('div', { class: 'out' }, h('button', { onclick: () => act(`admin/ask/${x.id}/hide`, { reason: 'taken down by an admin' }) }, 'take it down')) : x.status === 'hidden' ? h('div', { class: 'out' }, h('button', { onclick: () => act(`admin/ask/${x.id}/hide`, { hidden: false }) }, 'put it back')) : null)) : empty('none yet'),
    h('h3', {}, 'requests about people’s pages'),
    o.requests.length ? o.requests.map((r) => h('div', { class: 'prop' }, h('div', {}, tag(r.kind), a('p/' + r.person, r.name || 'person ' + r.person), ' · ', h('span', { class: 'muted' }, sep([r.contact, when(r.created)]))), h('div', { class: 'b pre' }, r.text),
      h('div', { class: 'out' }, h('button', { onclick: () => act(`admin/request/${r.id}/done`, { hide: true, note: 'page taken down' }) }, 'take the page down'), h('button', { onclick: () => act(`admin/request/${r.id}/done`, { note: 'dealt with' }) }, 'mark as dealt with')))) : empty('none open'),
    o.hidden ? h('div', { class: 'm' }, `${full(o.hidden)} page${o.hidden === 1 ? '' : 's'} taken down so far`) : null,

    h('h3', {}, 'an account'), h('div', { class: 'form' }, email, h('div', { class: 'out' },
      h('button', { onclick: () => on('admin/role', { email: email.value, reviewer: true }, (r) => `${r.user.name} is now a reviewer`) }, 'make a reviewer'),
      h('button', { onclick: () => on('admin/role', { email: email.value, reviewer: false }, (r) => `${r.user.name} is no longer a reviewer`) }, 'remove the reviewer role'),
      h('button', { onclick: () => on('admin/confirm', { email: email.value }, (r) => `the address of ${r.user.name} is confirmed`) }, 'confirm the address by hand')),
      h('div', { class: 'filter' }, amount, memo, h('button', { onclick: () => on('admin/credit', { email: email.value, amount: +amount.value, memo: memo.value }, () => 'credit given') }, 'give prepaid credit')), said),
    h('p', { class: 'note' }, 'a reviewer can be appointed to a panel. credit given here buys commissioned work and is never paid out.'),

    o.outbox ? [h('h3', {}, 'mail kept in memory ', h('span', { class: 'muted' }, 'test mode: nothing is sent')), o.outbox.slice().reverse().map((m) => h('div', { class: 'prop' }, h('div', {}, h('b', {}, m.subject), ' → ', m.to), h('div', { class: 'm pre' }, m.text)))] : null];
}
