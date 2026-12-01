// what can be done on a problem, the same under one from a paper and one somebody posted: its bounties and their rules, the solutions
// posted to it, who is working on it, and the forms for each.
import { h, a, money, tag, sep, session, resultLine, math } from '../ui.js';
import { bountyBlocks, solutionRow, solutionForm } from './solutions.js';
import { workingBlock } from './working.js';
import { workForms } from './forms.js';

const openOn = (ab) => (ab.bounties_live || []).filter((b) => b.status === 'open');
// the two bright buttons at the top of a problem's page
export function problemButtons(here, ab) {
  const open = openOn(ab), total = open.reduce((n, b) => n + (b.pledged || 0) + (b.funded || 0), 0);
  return h('div', { class: 'out' }, h('a', { class: 'btn-y', href: session.user ? here + '#bounty' : 'account' }, 'post a bounty'),
    open.length ? h('a', { class: 'btn-y', href: here + '#solve' }, `claim the bounty · ${money(total)}`) : h('a', { class: 'btn-y plain', href: here + '#solve' }, 'post a solution'),
    h('span', { class: 'muted' }, open.length ? 'its poster set the rules for collecting it: they are below.' : 'no bounty yet. whoever posts one sets its rules.'));
}
export function problemWork({ target, here, title, ab, redraw, field, result }) {
  const live = ab.bounties_live || [], sols = (ab.cases || []).filter((c) => c.source === 'solution'), cases = (ab.cases || []).filter((c) => c.source !== 'solution');
  const past = (ab.bounties || []).filter((b) => !live.some((x) => x.id === b.id));
  return [
    h('h3', {}, 'bounties ', h('span', { class: 'muted' }, live.length ? String(live.length) : '')),
    bountyBlocks(live, here),
    past.length ? h('div', { class: 'm' }, 'earlier: ', sep(past.map((b) => [a('work/bounty/' + b.id, math(b.title)), ` (${b.status})`]))) : null,
    workForms({ target, title, ab, redraw, field }),
    h('h3', {}, 'solutions ', h('span', { class: 'muted' }, sols.length ? String(sols.length) : 'none posted yet')),
    result ? resultLine(result) : null,
    sols.map((c) => solutionRow(c)),
    cases.length ? [h('div', { class: 'm' }, 'work taken on as a case, with a plan'), cases.map((c) => h('div', { class: 'prop' }, tag('case'), a('work/case/' + c.id, math(c.title)), h('span', { class: 'num' }, ` · ${c.status}` + (c.worker_name ? ` · ${c.worker_name}` : c.source === 'ai-triage' ? ' · put forward by AI triage' : ''))))] : null,
    solutionForm({ target, open: openOn(ab), field }),
    workingBlock(target, ab.working, redraw),
  ];
}
