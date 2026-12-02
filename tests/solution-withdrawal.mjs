import assert from 'node:assert/strict';
import { test } from 'node:test';

class Element {
  nodeType = 1;
  children = [];
  listeners = {};
  constructor(tag) { this.tag = tag; }
  append(child) { this.children.push(child); }
  setAttribute() {}
  addEventListener(name, listener) { this.listeners[name] = listener; }
}

globalThis.document = {
  baseURI: 'http://localhost/',
  createElement: (tag) => new Element(tag),
  querySelector: () => new Element('main'),
};
globalThis.location = new URL(document.baseURI);
globalThis.confirm = () => false;
const { session } = await import('../public/ui.js');
const { solutionPage } = await import('../public/pages/solutions.js');
session.user = { uid: 'author' };

const elements = (children) => children.flat(Infinity).filter((child) => child instanceof Element).flatMap((el) => [el, ...elements(el.children)]);
const solution = { id: 'fixture', title: 'A solution', label: 'A problem', created: 1, quorum: 2 };
const controls = (status, mine = true, redraw) => elements(solutionPage({ ...solution, status, mine }, redraw));
const withdraw = (nodes) => nodes.find((el) => el.tag === 'button' && el.children.join('') === 'withdraw it');

test('a returned solution can be revised or withdrawn by its author', async (t) => {
  let redraws = 0;
  t.mock.method(globalThis, 'confirm', () => true);
  const send = t.mock.method(globalThis, 'fetch', async (url, request) => {
    assert.match(url, /^\/api\/case\/fixture\/event\?/);
    assert.equal(request.method, 'POST');
    const { cid, ...event } = JSON.parse(request.body);
    assert.deepEqual(event, { status: 'withdrawn', text: 'withdrawn by its author' });
    return Response.json({});
  });

  const nodes = controls('returned', true, () => { redraws++; });
  assert.ok(nodes.some((el) => el.tag === 'summary' && el.children.join('') === 'revise it and offer it again'));
  const button = withdraw(nodes);
  assert.ok(button);
  await button.listeners.click();
  assert.equal(send.mock.callCount(), 1);
  assert.equal(redraws, 1);
});

test('withdrawal is offered to the author of waiting or returned solutions only', () => {
  for (const status of ['result submitted', 'in review', 'returned']) {
    assert.ok(withdraw(controls(status)), status);
    assert.equal(withdraw(controls(status, false)), undefined, status);
  }
  for (const status of ['accepted', 'withdrawn']) assert.equal(withdraw(controls(status)), undefined, status);
});
