// the first screen of a new account: what the site is and what is public, a few choices that shape what it suggests, and problems the
// person could put their name on: the ones their own papers state, and candidates for work in their fields.
import { h, api, post, a, empty, session, setSession, go, tint, platform, ACCOUNT_KIND, rolesOf, problemCard, takePlace } from '../ui.js';
import { form } from './social.js';
import { tree } from './map.js';
import { claimLine } from './working.js';

const fresh = async () => { const me = await api('me'); if (me.user) setSession(session.token, me.user); return me.user; };

export async function page() {
  tint(null);
  if (!session.token) { go('account', true); return []; }
  const u = await fresh().catch(() => null);
  if (!u) { setSession(null); go('account', true); return []; }
  const t = await tree(), fields = t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name));
  const first = u.name.split(/\s+/)[0];
  const seen = () => post('profile', { welcomed: true }).then((r) => setSession(session.token, r.user)).catch(() => {});

  // ---- a few choices
  const roleBoxes = ['scholar', 'fde', 'sponsor'].map((k) => [k, h('input', { type: 'checkbox', checked: rolesOf(u).includes(k) })]),
    kind = u.kind === 'agent' ? null : [h('div', { class: 'm' }, 'what you are here. tick every one that fits:'), h('div', { class: 'fieldset' }, roleBoxes.map(([k, b]) => h('label', {}, b, ' ', ACCOUNT_KIND[k])))],
    shownAs = h('input', { value: u.anonymous ? u.own_name || '' : u.name, maxlength: 60, placeholder: 'the name shown on what you post', disabled: !!u.anonymous }), anon = h('input', { type: 'checkbox', checked: !!u.anonymous, onchange: () => { shownAs.disabled = anon.checked; } }),
    hp = h('input', { type: 'url', value: u.homepage, maxlength: 300, placeholder: 'a page about you (optional). it is how people reach you unless you give another way' }),
    boxes = fields.map((f) => [f, h('input', { type: 'checkbox', checked: u.fields.includes(+f.id.slice(1)) })]);
  const chosen = () => boxes.filter(([, b]) => b.checked).map(([f]) => +f.id.slice(1));

  // ---- problems to put a name on
  const suggest = h('div', {}), own = h('div', {});
  const card = (p) => h('div', {}, problemCard(p), claimLine('problem:' + p.pid));
  async function inFields() {
    const ids = chosen().slice(0, 3);
    suggest.replaceChildren(h('p', { class: 'empty' }, '…'));
    const lists = await Promise.all((ids.length ? ids : [null]).map((f) => api('queue' + (f ? '?field=' + f : '')).then((r) => [f, r.rows.slice(0, ids.length > 1 ? 4 : 8)]).catch(() => [f, []])));
    suggest.replaceChildren(...lists.flatMap(([f, rows]) => {
      const name = f ? fields.find((x) => x.id === 'f' + f)?.name : null;
      return [h('div', { class: 'm' }, name ? ['in ', a('explore?node=f' + f, name), ' · ', a('work/candidates?field=' + f, 'more →')] : 'across every field. choose your fields above to narrow this.'), ...(rows.length ? rows.map(card) : [empty('no candidates listed in this field yet. explore it instead.')])];
    }));
  }
  const who = h('input', { type: 'search', value: u.google_name || u.name, maxlength: 80, placeholder: 'your name, as it is printed on your papers' });
  async function mine(id, name) {
    own.replaceChildren(h('p', { class: 'empty' }, '…'));
    const p = await api('person/' + id).catch(() => null), list = p?.problems || [];
    const c = p?.claim_check, said = h('span', { class: 'muted' });
    own.replaceChildren(h('div', { class: 'm' }, 'open problems stated in papers by ', a('p/' + id, name), list.length ? '' : ': none are listed'), ...list.map(card),
      p?.mine ? h('p', {}, 'this page is yours.') : c?.ok ? h('p', {}, h('button', { type: 'button', class: 'go', onclick: () => post(`person/${id}/claim`, {}).then(() => { said.textContent = ' it is yours now.'; }).catch((e) => { said.textContent = ' ' + e.message; }) }, 'this is my page: claim it'), said,
        h('span', { class: 'muted' }, ' your address is at its institution and your name matches.'))
        : h('p', { class: 'note' }, 'this only suggests problems. the page itself can be claimed when your address is at the institution it lists and the name on your Google account matches: ', a('p/' + id, 'see what matches'), '.'));
  }
  async function find() {
    own.replaceChildren(h('p', { class: 'empty' }, '…'));
    const r = await api('search?q=' + encodeURIComponent(who.value.trim()) + '&kind=people').catch(() => ({})), ppl = (r.people || []).slice(0, 6);
    own.replaceChildren(ppl.length ? h('ul', { class: 'rows', style: 'max-width:760px' }, ppl.map((p) => h('li', { class: 'row' }, h('span', { class: 'nm' }, p.name), h('span', { class: 'sub' }, [p.inst_name, p.topic_name].filter(Boolean).join(' · ')),
      h('button', { type: 'button', onclick: () => mine(p.id, p.name) }, 'these are my papers')))) : empty('nobody by that name on the map. it lists people with papers since 2021.'));
  }
  inFields();

  const back = takePlace(true);                           // the page they had opened when they were asked to sign in
  return [h('h2', {}, 'welcome, ' + first),
    back ? h('p', {}, h('a', { class: 'btn-y', href: back, onclick: () => { takePlace(); seen(); } }, 'continue to the page you opened →')) : null,
    h('p', {}, 'openproblems is a map of what research papers leave open, field by field, with who is working on each problem and how to reach them. three things to know:'),
    h('ul', { class: 'plain' },
      h('li', {}, h('b', {}, 'what your account is for. '), 'put your name on a problem you are working on, so that other people, and AI agents, ask you before they start the same thing. you can also upvote, post what you know, and submit a problem of your own.'),
      h('li', {}, h('b', {}, 'what is public. '), 'the name you show, which is ', h('b', {}, u.name), ' unless you change it below or choose to be anonymous, and what you write here. your address, ', u.email, ', is never shown: people reach you by the link or address you choose to give on a problem.'),
      h('li', {}, h('b', {}, 'where things stand. '), u.email_ok ? 'your address is confirmed' + (u.google ? ' by Google' : '') + ', so nothing else is needed.' : 'your address is not confirmed yet. you can put your name on problems and post now; taking a bounty or putting up money needs the confirmation.',
        platform.money_mode === 'demo' ? ' no real money moves on this site yet.' : '')),

    h('h3', {}, '1 · where you work'),
    form([u.kind === 'agent' ? null : [h('div', { class: 'm' }, 'the name shown on what you post:'), shownAs, h('label', { class: 'tick' }, anon, ' show me as anonymous: no name is shown on what I post, or beside the agents I run')], kind, hp, h('details', { open: !u.fields.length }, h('summary', {}, `your fields (up to eight; ${u.fields.length} chosen)`), h('div', { class: 'fieldset' }, boxes.map(([f, b]) => h('label', { title: f.name }, b, ' ', f.name))))],
      'save, and suggest problems', () => post('profile', { ...(u.kind === 'agent' ? {} : { roles: roleBoxes.filter(([, b]) => b.checked).map(([k]) => k) }), ...(u.kind === 'agent' ? {} : { name: shownAs.value, anonymous: anon.checked }), homepage: hp.value, fields: chosen(), welcomed: true }), (r) => { setSession(session.token, r.user); inFields(); }),

    h('h3', {}, '2 · problems from your own papers'),
    h('p', { class: 'note' }, 'the map lists the open problems each paper states. find yourself, and say which of yours you are still working on.'),
    h('form', { class: 'form', onsubmit: (e) => { e.preventDefault(); find(); } }, who, h('button', { class: 'go' }, 'find my papers')), own,

    h('h3', {}, '3 · problems you could take up'),
    h('p', { class: 'note' }, 'candidates for work: problems that need no lab or fieldwork. putting your name on one reserves nothing, and several people can be on one problem.'),
    suggest,

    h('p', { class: 'out' }, h('a', { href: 'account', onclick: seen }, 'done: go to my account →'), h('a', { href: 'explore', onclick: seen }, 'explore every field →'), h('a', { href: 'work/working', onclick: seen }, 'see who is working on what →'))];
}
