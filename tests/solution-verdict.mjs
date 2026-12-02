import assert from 'node:assert/strict';
import { test } from 'node:test';

class Element {
  nodeType = 1;
  children = [];
  attributes = {};
  listeners = {};
  constructor(tag) { this.tag = tag; }
  append(child) { this.children.push(child); }
  setAttribute(name, value) { this.attributes[name] = value; }
  addEventListener(name, listener) { this.listeners[name] = listener; }
  get text() { return this.children.map((child) => child instanceof Element ? child.text : child).join(''); }
}

globalThis.document = { baseURI: 'http://localhost/', createElement: (tag) => new Element(tag), querySelector: () => new Element('main') };
globalThis.location = new URL(document.baseURI);
const { session } = await import('../public/ui.js');
const { solutionPage } = await import('../public/pages/solutions.js');
session.user = { uid: 'reviewer' };

const previous = { uid: 'reviewer', verdict: 'return', note: 'The initial arithmetic did not reproduce.', at: 1 };
const solution = { id: 'fixture', title: 'A solution', label: 'A problem', status: 'in review', created: 1, quorum: 2, on_panel: true, voted: true, votes: [previous] };
const descendants = (children) => children.flat(Infinity).filter((child) => child instanceof Element).flatMap((el) => [el, ...descendants(el.children)]);
const button = (nodes, label) => nodes.find((el) => el.tag === 'button' && el.text === label);

test('a verifier can change a verdict while the solution is still in review', async (t) => {
  let redraws = 0;
  const send = t.mock.method(globalThis, 'fetch', async (url, request) => {
    assert.match(url, /^\/api\/case\/fixture\/vote\?/);
    assert.equal(request.method, 'POST');
    const { cid, ...vote } = JSON.parse(request.body);
    assert.deepEqual(vote, { verdict: 'accept', note: 'The clarified calculation now reproduces.', conflict: false });
    return Response.json({});
  });

  const nodes = descendants(solutionPage(solution, () => { redraws++; }));
  const details = nodes.find((el) => el.tag === 'details' && el.children[0].text === 'change your verdict');
  assert.ok(details);
  assert.equal(details.attributes.open, undefined);
  const controls = descendants(details.children);
  const note = controls.find((el) => el.tag === 'textarea');
  assert.equal(note.text, previous.note);
  const consent = controls.find((el) => el.attributes.type === 'checkbox');
  assert.ok(!consent.checked);
  note.value = 'The clarified calculation now reproduces.';
  consent.checked = true;
  await button(controls, 'I verified it: it holds').listeners.click();
  assert.equal(send.mock.callCount(), 1);
  assert.equal(redraws, 1);
});

test('the first verdict form is open and unavailable after a decision or off the panel', () => {
  const first = descendants(solutionPage({ ...solution, status: 'result submitted', voted: false, votes: [] }));
  assert.equal(first.find((el) => el.tag === 'details' && el.children[0].text === 'cast your verdict')?.attributes.open, '');
  for (const changes of [{ status: 'accepted' }, { status: 'returned' }, { on_panel: false }]) {
    assert.equal(button(descendants(solutionPage({ ...solution, ...changes })), 'I verified it: it holds'), undefined);
  }
});
