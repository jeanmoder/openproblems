// post a problem: one page, one box. everything else is optional. what is typed is kept in this browser while its author signs in.
import { h, post, a, go, session, tint, platform, tick, math, keepPlace } from '../ui.js';
import { form } from './social.js';
import { fieldPicker } from './fields.js';

const KEEP = 'op.draft';
const kept = () => { try { return JSON.parse(sessionStorage.getItem(KEEP) || '{}'); } catch { return {}; } };
const keep = (d) => { try { sessionStorage.setItem(KEEP, JSON.stringify(d)); } catch { /* private window */ } };

export async function page() {
  tint(null);
  const d = kept(), u = session.user;
  const st = h('textarea', { maxlength: 600, rows: 4, placeholder: 'the problem, in a sentence or two. what is not known, not built, or not settled?', required: true, autofocus: true }, d.statement || ''),
    ctx = h('textarea', { maxlength: 3000, rows: 3, placeholder: 'background: why it matters, what has been tried (optional)' }, d.context || ''),
    done = h('textarea', { maxlength: 2000, rows: 2, placeholder: 'what would count as an answer (optional)' }, d.done || ''),
    links = h('textarea', { rows: 2, placeholder: 'links, one per line (optional)' }, d.links || '');
  const picker = fieldPicker({ value: d.field || '', text: () => st.value + ' ' + ctx.value });
  const [agreeRow, agree] = tick(['I have read the ', a('terms', 'terms'), '. it is posted under my name, at once']);
  const save = () => keep({ statement: st.value, context: ctx.value, done: done.value, links: links.value, field: picker.value() });
  [st, ctx, done, links].forEach((el) => el.addEventListener('input', save));
  // TeX typed between dollar signs is typeset wherever the problem is shown; while it is typed, it is shown here as it will look
  const seen = h('p', { class: 'note', hidden: true }), look = () => { const m = math(st.value); seen.hidden = !Array.isArray(m); if (!seen.hidden) seen.replaceChildren('as it will be shown: ', ...m); };
  let drawn; st.addEventListener('input', () => { clearTimeout(drawn); drawn = setTimeout(look, 250); }); look();
  let idle; st.addEventListener('input', () => { clearTimeout(idle); idle = setTimeout(() => picker.suggest(), 900); });
  if ((d.statement || '').length >= 30 && !d.field) picker.suggest();
  return [h('h2', {}, 'post a problem'),
    h('p', {}, 'state a problem you want solved. it goes on the site at once, under your name, where anyone can upvote it, put a bounty on it, say they are working on it, or post a solution.'),
    u ? form([st, seen, h('div', { class: 'm' }, 'which field is it in? the map suggests one from your words when you stop typing:'), picker.el,
        h('details', {}, h('summary', {}, 'add background, what would count as an answer, links'), ctx, done, links), agreeRow], 'post the problem',
        () => post('ask', { statement: st.value, context: ctx.value, done: done.value, field: picker.value(), relation: 'need', links: links.value.split(/\s+/).filter(Boolean), agree: agree.checked }),
        (r) => { keep({}); go('work/problem/' + r.id); })
      : [h('div', { class: 'form' }, st, seen), h('p', {}, h('a', { class: 'btn-y', href: 'account', onclick: () => { save(); keepPlace(); } }, 'sign in with Google to post it'), h('span', { class: 'muted' }, ' what you typed is kept in this browser until you are back.'))],
    h('p', { class: 'note' }, `between 30 and 600 characters. up to ${platform.asks_per_day || 5} a day. nobody checks a problem before it shows: your name stands behind it, and you can withdraw it.`)];
}
