// the two forms under any problem, whether the map lists it or someone submitted it: put money on it, and take it on.
import { h, post, a, money, go, session, platform, BOUNTY_KIND, BOUNTY_NOTE, select, tick, payeeEditor, PAYEE_NOTE } from '../ui.js';
import { signInFirst, form } from './social.js';
import { fieldPicker } from './fields.js';

// target: 'problem:<pid>' or 'ask:<id>' · title: what a case on it is called · ab: what the server returned about the target · redraw: draw the page again
export function workForms({ target, title, ab, redraw, field }) {
  const u = session.user, promise = platform.money_mode === 'promise';
  if (!u) return [promise ? h('p', {}, h('a', { class: 'btn-y', href: 'account' }, 'post a bounty on this problem'), ' ', h('span', { class: 'muted' }, 'sign in first. a bounty is a promise to pay whoever’s result is accepted; nothing is paid now.')) : null, promise ? null : signInFirst('put money on this or take it on')];
  const picker = field ? null : fieldPicker({ text: () => title + ' ' + bTitle.value + ' ' + bCrit.value });
  const bTitle = h('input', { maxlength: 160, placeholder: 'what you want done, in one line' }), bCrit = h('textarea', { maxlength: 3000, placeholder: 'the rules for collecting it: what would count as done, and how anyone could check it' }),
    bAmt = h('input', { type: 'number', min: platform.min_bounty || 50, placeholder: 'dollars' }), bDue = h('input', { type: 'date', title: 'a date after which it may be closed (optional)' });
  const kFund = h('input', { type: 'radio', name: 'bkind', checked: true }), kPledge = h('input', { type: 'radio', name: 'bkind' }), kComm = h('input', { type: 'radio', name: 'bkind' });
  const [anonRow, anon] = tick(platform.money_mode === 'promise' ? 'do not show my name on it' : 'if it is a gift or a pledge: do not show my name'), [bAgreeRow, bAgree] = tick(platform.money_mode === 'promise' ? ['I have read the ', a('rules', 'bounty rules')] : ['I have read the ', a('rules', 'bounty rules'), ' for the way I chose']);
  const [poolRow, pool] = tick('admin: put the fund’s pool on this problem, with no payment'), openB = (ab.bounties || []).filter((b) => b.status === 'open');
  const [cAgreeRow, cAgree] = tick(['if you tie it to a bounty: I have read the ', a('rules', 'rules for people who take bounties')]), pe = payeeEditor(u.payee);
  const cHow = h('textarea', { maxlength: 3000, placeholder: 'how you would go about it' }), cOut = h('input', { maxlength: 1000, placeholder: 'what you would deliver (a dataset, a proof, a review, code…)' }), cChk = h('input', { maxlength: 1500, placeholder: 'how anyone could check it' }),
    cEff = h('input', { maxlength: 200, placeholder: 'effort (days, compute)' }), cNeed = h('input', { maxlength: 1000, placeholder: 'what you need (data, access, credits, an expert to ask)' }),
    cB = select(openB.map((b) => [b.id, `for the ${BOUNTY_KIND[b.kind] || 'bounty'} of ${money(b.amount)}: ${b.title}`]), '', () => {}, 'not tied to a bounty');
  return [
    !u.email_ok ? h('p', { class: 'note' }, a('account', 'confirm your address'), ' before you put up money or take this on: use the link that was sent to you.') : null,
    h('div', { class: 'cols' },
      promise ? h('details', { id: 'bounty', open: location.hash === '#bounty' }, h('summary', { class: 'btn-y' }, 'post a bounty on this problem'),
        h('p', {}, h('b', {}, 'you set the rules. '), 'say what counts as done and how it is checked: a solution that claims your bounty is judged against exactly that, by verifiers who promised no money on it.'),
        h('p', { class: 'note' }, 'nothing is paid now, and this site never holds money. when a solution is verified against your rules, you pay its author directly, within ', String(platform.call_days || 14), ' days. no date: it stands until it is collected or you take it back.'),
        form([bTitle, bCrit, h('div', { class: 'filter' }, bAmt), picker ? [h('div', { class: 'm' }, 'the map does not say which field this problem is in. every bounty sits in one:'), picker.el] : null, anonRow, bAgreeRow], 'post the bounty',
          () => post('bounty', { target, kind: 'fund', pledge: true, title: bTitle.value, criteria: bCrit.value, amount: +bAmt.value, anonymous: anon.checked, agree: bAgree.checked, ...(picker ? { field: picker.value() } : {}) }),
          (r) => go('work/bounty/' + r.bounty.id)),
        h('p', { class: 'note' }, `the least is ${money(platform.min_bounty || 50)}. a promise that is called and not paid is recorded as lapsed, on the bounty and on your profile; you can dispute it instead, by saying why the solution does not meet your rules.`))
      : h('details', {}, h('summary', {}, 'put money on this problem'),
        h('div', { class: 'pick' },
          h('label', {}, kFund, h('span', {}, h('b', {}, 'give it to the fund now, for this problem'), BOUNTY_NOTE.fund, '. anyone may add to it.')),
          h('label', {}, kPledge, h('span', {}, h('b', {}, 'pledge it: pay only if a result is accepted'), BOUNTY_NOTE.pledge, '.')),
          h('label', {}, kComm, h('span', {}, h('b', {}, 'commission the work'), BOUNTY_NOTE.commission, '.'))),
        form([bTitle, bCrit, h('div', { class: 'filter' }, bAmt, bDue), anonRow, bAgreeRow, u.admin ? poolRow : null], 'continue',
          () => post('bounty', { target, ...(picker ? { field: picker.value() } : {}), kind: kComm.checked ? 'commission' : 'fund', pledge: kPledge.checked, title: bTitle.value, criteria: bCrit.value, amount: +bAmt.value, deadline: bDue.value, anonymous: anon.checked, agree: bAgree.checked, from_pool: pool.checked }),
          (r) => (r.payment ? go('work/pay/' + r.payment.id) : r.bounty ? go('work/bounty/' + r.bounty.id) : redraw())),
        h('p', { class: 'note' }, `the least is ${money(platform.min_bounty || 50)}. `, platform.money_mode === 'demo' ? 'this is a prototype: a gift or a commission goes to a page where you simulate the payment, a pledge is only recorded, and no money moves.'
          : 'a gift or a commission is open to be taken once its money has arrived; a pledge is open at once.')),
      promise ? null : h('details', {}, h('summary', {}, 'take it on: open a case'), h('p', { class: 'note' }, 'a case is yours end to end: scope, the work, the check, and telling whoever stated the problem. everything you add shows on its timeline, and somebody other than you judges the result.'),
        form([cHow, cOut, cChk, cEff, cNeed, cB, openB.length ? [h('div', { class: 'm' }, 'if you tie it to a bounty: who is to be paid when the result is accepted'), pe.els, h('p', { class: 'note' }, PAYEE_NOTE), cAgreeRow] : null], 'open case',
          () => post('case', { target, title, approach: cHow.value, deliverable: cOut.value, verification: cChk.value, effort: cEff.value, needs: cNeed.value, bounty: cB.value || null, agree: cAgree.checked, ...(cB.value ? { payee: pe.value() } : {}) }),
          (r) => go('work/case/' + r.id))))];
}
