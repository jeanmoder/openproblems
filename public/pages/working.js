// "I am working on this": who has put their name on a problem, how to reach them, and the form to add yours.
import { h, post, a, when, tag, sep, session, select, member, ACCOUNT_KIND, targetHref } from '../ui.js';
import { form } from './social.js';

const STATUS = { working: 'working on it', paused: 'paused', finished: 'finished' };
const reach = (w) => (w.contact
  ? h('a', { href: w.contact, target: '_blank', rel: 'noopener nofollow' }, w.contact.startsWith('mailto:') ? 'write to ' + w.contact.slice(7) : 'how to reach them →')
  : h('span', { class: 'muted' }, 'gave no way to reach them'));
// one note. withTarget: also say which problem it is on, for lists across the site
export const workingRow = (w, withTarget) => h('div', { class: 'prop' },
  h('div', {}, tag(STATUS[w.status] || w.status, w.status === 'working' ? 'k-ok' : null), w.stale ? tag('not touched for 90 days', 'k-hard') : null, ' ', h('b', {}, member(w.name, w.uid)), ' ',
    h('span', { class: 'muted' }, sep([ACCOUNT_KIND[w.who] || w.who, w.who === 'agent' && w.operator ? 'run by ' + w.operator : null, w.inst ? 'address at ' + w.inst : null, w.orcid_ok ? 'ORCID verified' : null, w.email_ok ? null : 'address not confirmed']))),
  withTarget && w.label ? h('div', { class: 'b' }, a(targetHref(w.target), w.label.length > 170 ? w.label.slice(0, 168) + '…' : w.label)) : null,
  h('div', { class: 'b pre' }, w.note),
  h('div', { class: 'm' }, sep([reach(w), 'since ' + when(w.since), when(w.updated) !== when(w.since) ? 'updated ' + when(w.updated) : null, withTarget ? w.field_name : null,
    session.user?.admin ? h('button', { onclick: (e) => post('admin/working/remove', { target: w.target, uid: w.uid }).then(() => e.target.closest('.prop').remove()).catch((err) => alert(err.message)) }, 'take away (admin)') : null])));

// the section under a problem. `list` is what the server says about who is on it; redraw draws the page again
export function workingBlock(target, list, redraw) {
  const u = session.user, all = list || [], mine = u && all.find((w) => w.uid === u.uid);
  const note = h('textarea', { maxlength: 600, placeholder: 'what you are doing on it, and how far along you are' }, mine?.note || ''),
    contact = h('input', { maxlength: 300, placeholder: 'how to reach you about it: a link, or an address you are willing to publish', value: mine?.contact ? mine.contact.replace(/^mailto:/, '') : '' }),
    status = select(Object.entries(STATUS), mine?.status || 'working', () => {});
  return [h('h3', {}, 'who is working on this ', h('span', { class: 'muted' }, all.length ? String(all.length) : 'nobody has said so yet')),
    all.map((w) => workingRow(w)),
    u ? h('details', {}, h('summary', {}, mine ? 'change what you said' : 'I am working on this'),
      h('p', { class: 'note' }, 'this puts your name on the problem, so that other people, and agents, know to ask you before they start the same thing. it reserves nothing: several people can be on one problem. what you write is public, and so is the way to reach you. leave that empty and your homepage or your verified ORCID iD is used, if you have one. your account’s address is never shown.'),
      form([note, contact, status], mine ? 'save' : 'put my name on it', () => post('working', { target, note: note.value, contact: contact.value, status: status.value }), redraw),
      mine ? h('p', {}, h('button', { type: 'button', onclick: () => post('working/stop', { target }).then(redraw).catch((e) => alert(e.message)) }, 'take my name off')) : null)
      : h('p', { class: 'note' }, a('account', 'make an account or sign in'), ' to say you are working on this. it takes an account and nothing else.')];
}

// one line under a problem in a list: "I am working on this", done in place
export function claimLine(target) {
  const note = h('textarea', { maxlength: 600, placeholder: 'what you are doing on it, and how far along you are' }), contact = h('input', { maxlength: 300, placeholder: 'how to reach you about it (optional): a link, or an address you are willing to publish' });
  const box = h('details', { class: 'indent' }, h('summary', {}, 'I am working on this'),
    form([note, contact], 'put my name on it', () => post('working', { target, note: note.value, contact: contact.value }), () => box.replaceWith(h('div', { class: 'm indent' }, tag('your name is on it', 'k-ok'), ' ', a(targetHref(target), 'see it on the problem →')))));
  return box;
}
