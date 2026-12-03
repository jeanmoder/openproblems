import assert from 'node:assert/strict';
import { test } from 'node:test';

function element(tag) {
  return Object.assign(new EventTarget(), {
    tag,
    nodeType: 1,
    children: [],
    attrs: {},
    append(child) { this.children.push(child); },
    setAttribute(name, value) { this.attrs[name] = value; },
  });
}

function signInLinks(nodes) {
  return nodes.flat(Infinity).flatMap((node) => {
    if (node?.tag === 'a' && node.attrs.href === 'account') return [node];
    return node?.children ? signInLinks(node.children) : [];
  });
}

test('solution actions keep the page to return to after Google sign-in', async (t) => {
  const base = 'http://localhost/preview/';
  const storage = new Map();
  Object.assign(globalThis, {
    document: { baseURI: base, createElement: element, querySelector: () => ({}) },
    sessionStorage: {
      setItem: (key, value) => storage.set(key, value),
      getItem: (key) => storage.get(key) ?? null,
      removeItem: (key) => storage.delete(key),
    },
  });
  const { solutionForm, solutionPage } = await import('../public/pages/solutions.js');
  const { takePlace } = await import('../public/ui.js');

  await t.test('keeps the bounty selection and opens the solution form on return', () => {
    const path = 'q/123?claim=b1#solve';
    globalThis.location = new URL(path, base);
    const links = signInLinks([solutionForm({ target: 'problem:123', open: [{ id: 'b1' }] })]);
    assert.equal(links.length, 1);
    links[0].dispatchEvent(new Event('click'));
    assert.equal(takePlace(), path);
  });

  await t.test('both case links replace a previously saved destination', () => {
    const path = 'work/case/s1#verify-money';
    globalThis.location = new URL(path, base);
    const links = signInLinks(solutionPage({ id: 's1', status: 'result submitted', created: 0, quorum: 2 }));
    assert.equal(links.length, 2);
    for (const link of links) {
      storage.set('op.after', 'q/456');
      link.dispatchEvent(new Event('click'));
      assert.equal(takePlace(), path);
    }
  });
});
