// problems people submit themselves: the list, most upvoted first, the form that adds one, and the page of one.
import { h, api, post, a, full, money, when, sep, empty, tag, voteBtn, pager, select, query, setQuery, session, go, tint, platform, ACCOUNT_KIND, BOUNTY_KIND, askCard, member, tick, math } from '../ui.js';
import { signInFirst, form, aboutBlock, reviewBlock } from './social.js';
import { workForms } from './forms.js';
import { problemWork, problemButtons } from './onproblem.js';

const RELATION = { need: 'I need this answered for my own work', mine: 'I work on this myself', paper: 'a paper states it and leaves it open (link it)' };
const SAID = { need: 'needs it answered for their own work', mine: 'works on it', paper: 'points to a paper that states it' };

// the tab under "work"
export function problemsTab(fields) {
  const sp = query(), sort = ['new', 'money'].includes(sp.get('sort')) ? sp.get('sort') : 'top', u = session.user, total = h('b', {}, '…');
  const st = h('textarea', { maxlength: 600, required: true, placeholder: 'the problem, in a sentence or two: what is not known, or cannot yet be done' });
  const ctx = h('textarea', { maxlength: 3000, placeholder: 'why it matters, what has been tried, what is known so far (optional)' });
  const done = h('textarea', { maxlength: 2000, placeholder: 'what would count as an answer, and how anyone could check it (optional, and the most useful thing you can add)' });
  const fld = select(fields, sp.get('field') || '', () => {}, 'which field it belongs to'), rel = select(Object.entries(RELATION), 'need', () => {});
  const links = h('input', { maxlength: 1300, placeholder: 'up to three links, separated by spaces: the paper, a dataset, a page (optional)' });
  const [agreeRow, agree] = tick(['what I submit is public, under my name, and mine to post. I have read the ', a('terms', 'terms')]);
  return h('div', {},
    h('p', { class: 'note' }, 'problems people here want solved, in their own words. the map lists what papers leave open; this is the other door. upvote (▲) the ones that deserve work. open one to put money on it, as a gift, a pledge or a commission, or to take it on. nobody checks a problem before it shows: its author’s name stands behind it.'),
    h('div', { class: 'chips' }, [['top', 'most upvoted'], ['new', 'newest'], ['money', 'most money on them']].map(([k, l]) => h('a', { class: 'chip' + (sort === k ? ' on' : ''), href: 'work/problems?sort=' + k + (sp.get('field') ? '&field=' + sp.get('field') : '') }, l))),
    h('div', { class: 'filter' }, select(fields, sp.get('field') || '', (v) => setQuery('field', v), 'every field')),
    h('div', { class: 'facts' }, total, ' submitted problems'),
    pager((off) => api(`asks?field=${sp.get('field') || ''}&sort=${sort}&offset=${off}`).then((r) => { total.textContent = full(r.total); return r.rows; }), askCard, null, 'nobody has submitted a problem here yet', false),
    h('h3', {}, 'submit a problem'),
    !u ? signInFirst('submit a problem') : !u.email_ok ? h('p', { class: 'note' }, a('account', 'confirm your address'), ' before you submit a problem: use the link that was sent to you.')
      : h('details', { open: location.hash === '#open' }, h('summary', {}, 'state a problem you want solved'),
        form([st, ctx, done, fld, rel, links, agreeRow], 'submit',
          () => post('ask', { statement: st.value, context: ctx.value, done: done.value, field: +fld.value, relation: rel.value, links: links.value.split(/\s+/).filter(Boolean), agree: agree.checked }), (r) => go('work/problem/' + r.id)),
        h('p', { class: 'note' }, `an account can submit ${platform.asks_per_day || 5} a day. you can withdraw a problem while nothing hangs on it; once there is money on it or someone is working on it, it stays.`)));
}

// one submitted problem: what its author wrote, and everything that can be done with a problem
export async function askPage(id) {
  const q = await api('ask/' + id), ab = q.about, open = q.status === 'open', redraw = () => dispatchEvent(new PopStateEvent('popstate')), why = h('input', { maxlength: 300, placeholder: 'why it is being taken down (kept on its record)' });
  const act = (path, body = {}) => post(path, body).then(redraw).catch((e) => alert(e.message));
  tint(q.crumbs);
  return [
    h('div', { class: 'crumbs' }, h('span', { class: 'swatch' }), sep([a('work/problems', 'submitted problems'), q.field_name && a('n/f' + q.field, q.field_name)], ' / ')),
    h('h2', { class: 'statement' }, math(q.statement)),
    open ? problemButtons('work/problem/' + q.id, ab) : null,
    h('div', { class: 'out' }, voteBtn(q.target, ab.votes, ab.mine), tag('submitted by a person, not taken from a paper', 'k-ask'), open ? null : tag(q.status === 'hidden' ? 'taken down' : q.status, 'k-stage'),
      h('span', { class: 'muted' }, sep([['by ', member(q.by_name, q.by_uid), q.by_kind ? ` (${ACCOUNT_KIND[q.by_kind] || q.by_kind})` : '', SAID[q.relation] ? ', who ' + SAID[q.relation] : ''], when(q.created)]))),
    open ? null : h('div', { class: 'banner plain' }, q.status === 'hidden' ? ['an admin took this problem down', q.closed_why ? ': ' + q.closed_why : '', '. only its author and the admins can see it.'] : 'its author withdrew this problem. nothing new can be put on it.'),
    q.context ? [h('h3', {}, 'why it matters, and what is known'), h('p', { class: 'pre' }, math(q.context))] : null,
    q.done ? [h('h3', {}, 'what would count as an answer'), h('p', { class: 'pre' }, math(q.done))] : null,
    q.links.length ? [h('h3', {}, 'links'), h('ul', { class: 'plain' }, q.links.map((l) => h('li', {}, h('a', { href: l, target: '_blank', rel: 'noopener nofollow' }, l))))] : null,
    h('p', { class: 'note' }, 'this is its author’s statement. nobody has checked that it is open, new or well posed; the review below is where people who know the field say so.'),

    open ? problemWork({ target: q.target, here: 'work/problem/' + q.id, title: q.statement.slice(0, 150), ab, redraw, field: q.field }) : null,
    reviewBlock(ab, redraw),
    aboutBlock(ab, ['offer', 'direction', 'correction'], 'what you know about this, or what you could do'),

    q.mine || q.admin ? [h('h3', {}, 'this problem'),
      q.mine && open ? h('div', { class: 'out' }, h('button', { onclick: () => act(`ask/${id}/withdraw`) }, 'withdraw it'), h('span', { class: 'muted' }, 'possible while there is no money on it and nobody is working on it')) : null,
      q.admin && open ? h('details', {}, h('summary', {}, 'take it down (admin)'), form([why], 'take it down', () => post(`admin/ask/${id}/hide`, { reason: why.value }), redraw)) : null,
      q.admin && q.status === 'hidden' ? h('div', { class: 'out' }, h('button', { onclick: () => act(`admin/ask/${id}/hide`, { hidden: false }) }, 'put it back (admin)')) : null] : null,
  ];
}
