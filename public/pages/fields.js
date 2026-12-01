// choosing the field a problem belongs to. every problem sits in one of the map's fields; where the map cannot tell which, the person says,
// and the map can suggest one from the words: it looks for the microfields the text names and the fields those sit in.
import { h, api, select } from '../ui.js';

let all = null;
export const fieldList = () => (all ||= api('tree').then((t) => t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name)).map((f) => ({ id: +f.id.slice(1), name: f.name }))));

// a select of the fields with a "suggest" button beside it. text() gives the words to judge by. returns { el, value() }
export function fieldPicker({ value = '', text }) {
  const box = h('span', {}), said = h('span', { class: 'muted' }), state = { v: String(value || '') };
  const draw = (fields) => box.replaceChildren(select(fields.map((f) => [f.id, f.name]), state.v, (v) => { state.v = v; }, 'which field is it in?'));
  fieldList().then(draw).catch(() => {});
  const suggest = async (quiet) => {
    const words = (text?.() || '').trim();
    if (words.length < 20) { if (!quiet) said.textContent = ' write the problem first: the suggestion is made from its words.'; return; }
    try {
      const fields = await fieldList(), top = (await api('suggest/field?q=' + encodeURIComponent(words.slice(0, 1400)))).fields || [];
      if (!top.length) { if (!quiet) said.textContent = ' the map does not recognise enough of the words to suggest one. choose it yourself.'; return; }
      if (!state.v || !quiet) { state.v = String(top[0].id); draw(fields); }
      said.replaceChildren(' suggested from your words: ', ...top.flatMap((f, i) => [i ? ' · ' : '', h('a', { href: '#', onclick: (e) => { e.preventDefault(); state.v = String(f.id); draw(fields); } }, f.name)]), '. change it if it is wrong.');
    } catch (e) { if (!quiet) said.textContent = ' no suggestion could be made (' + (e.message || e) + '). choose the field yourself.'; }
  };
  return { el: h('div', { class: 'filter' }, box, h('button', { type: 'button', onclick: () => suggest(false) }, 'suggest a field'), said), value: () => (state.v ? +state.v : null), suggest: () => suggest(true) };
}
