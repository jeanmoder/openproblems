// the human layer on any page: pushes, posts, and expert review. sign-in is asked for only where a name must stand behind the words.
import { h, post, session, voteBtn, a, when, tag, empty, sep } from '../ui.js';

export const KIND_LABEL = { problem: 'a problem I want solved', offer: 'work I can take on, and what I need', direction: 'where this should go', correction: 'a correction', homepage: 'a homepage' };
export const signInFirst = (what) => h('p', { class: 'note' }, a('account', 'sign in'), ' to ', what, '. reading and upvoting need no account.');
export function field(label, el) { return h('label', { class: 'field' }, h('span', {}, label), el); }
// a form that posts and then calls done(result); shows the server's refusal in plain words
export function form(fields, button, submit, done) {
  const msg = h('div', { class: 'msg' }), f = h('form', { class: 'form' }, fields, h('button', { class: 'go' }, button), msg);
  let busy = false;                                     // one press at a time: a second press while the first is on its way does nothing
  f.onsubmit = async (e) => {
    e.preventDefault();
    if (busy) return;
    busy = true; const b = f.querySelector('button.go'); if (b) b.disabled = true;
    msg.className = 'msg'; msg.textContent = '…';
    try { done(await submit()); msg.textContent = ''; } catch (err) { msg.className = 'msg bad'; msg.textContent = err.message; }
    finally { busy = false; if (b) b.disabled = false; }
  };
  return f;
}
export const postCard = (p, withTarget) => h('div', { class: 'prop' },
  h('div', {}, voteBtn('post:' + p.id, p.votes), ' ', tag(KIND_LABEL[p.kind] || p.kind), h('span', { class: 't' }, p.title)),
  p.body && h('div', { class: 'b pre' }, p.body), p.url && h('div', {}, h('a', { href: p.url, target: '_blank', rel: 'noopener nofollow' }, p.url)),
  h('div', { class: 'm' }, sep([p.name, p.who, when(p.created), withTarget && p.label ? ['on ', a(withTarget(p.target), p.label.length > 80 ? p.label.slice(0, 78) + '…' : p.label)] : null,
    session.user?.admin ? h('button', { onclick: (e) => post('admin/hide', { target: p.target, id: p.id }).then(() => e.target.closest('.prop').remove()).catch((err) => alert(err.message)) }, 'hide (admin)') : null])));

// pushes and posts under a thing. `about` is what the server returned for it.
export function aboutBlock(about, kinds, blurb) {
  const box = h('section', { class: 'steer' });
  const draw = (ab) => {
    const kind = h('select', {}, kinds.map((k) => h('option', { value: k }, KIND_LABEL[k]))), title = h('input', { placeholder: 'in one line', maxlength: 160 });
    const text = h('textarea', { placeholder: 'why it matters, what is missing, what would count as progress, what you would need', maxlength: 4000 }), url = h('input', { placeholder: 'link (optional)', maxlength: 400 });
    const f = form([kind, title, text, url], 'post', () => post('post', { target: ab.target, kind: kind.value, title: title.value, body: text.value, url: url.value }), (p) => draw({ ...ab, posts: [p, ...ab.posts] }));
    f.hidden = true;
    box.replaceChildren(h('h3', {}, 'post ', h('span', { class: 'muted' }, blurb)),
      h('div', { class: 'out' }, voteBtn(ab.target, ab.votes, ab.mine), session.user ? h('button', { onclick: () => { f.hidden = !f.hidden; if (!f.hidden) title.focus(); } }, 'add ' + kinds.map((k) => KIND_LABEL[k]).join(' / ')) : null),
      session.user ? f : signInFirst('post here'), ab.posts.length ? ab.posts.map((p) => postCard(p)) : empty('nothing posted here yet'));
  };
  draw(about);
  return box;
}
// expert review of one statement: is it a real open problem, wrong, already solved, or out of date?
export function reviewBlock(about, redraw) {
  const r = about.reviews, VERDICT = { confirm: 'this is a real open problem', wrong: 'this is not a problem, or is misread', solved: 'this has been solved', stale: 'this is out of date' };
  const note = h('input', { placeholder: 'one line on why (optional; shown with your name)', maxlength: 1000 });
  const cast = async (verdict) => { await post('review', { target: about.target, verdict, note: note.value }); redraw(); };
  return h('section', {}, h('h3', {}, 'review ', h('span', { class: 'muted' }, 'for people who know this field')),
    h('div', { class: 'facts' }, sep([h('span', {}, h('b', {}, r.confirm), ' confirm'), h('span', {}, h('b', {}, r.wrong), ' say wrong'), h('span', {}, h('b', {}, r.solved), ' say solved'), h('span', {}, h('b', {}, r.stale), ' say out of date')])),
    session.user ? [h('div', { class: 'filter' }, note), h('div', { class: 'out' }, Object.entries(VERDICT).map(([k, l]) => h('button', { onclick: () => cast(k).catch((e) => alert(e.message)) }, l)))] : signInFirst('review this'),
    about.review_list.map((x) => h('div', { class: 'prop' }, h('div', {}, tag(x.verdict), x.note), h('div', { class: 'm' }, sep([x.name, x.who, x.orcid && h('a', { href: 'https://orcid.org/' + x.orcid, target: '_blank', rel: 'noopener' }, 'orcid ' + x.orcid), when(x.at)])))));
}
