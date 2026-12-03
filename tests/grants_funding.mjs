import assert from 'node:assert/strict';
import { test } from 'node:test';
import { setImmediate } from 'node:timers/promises';

class Element extends EventTarget {
  nodeType = 1;
  children = [];
  style = {};
  constructor(tag) { super(); this.tag = tag; }
  append(...kids) { this.children.push(...kids); }
  replaceChildren(...kids) { this.children = kids; }
  setAttribute() {}
  get textContent() { return this.children.map((kid) => kid.textContent ?? kid).join(''); }
  set textContent(value) { this.replaceChildren(value); }
}

test('grants ranks funding by paper and shows both statement stages', async () => {
  globalThis.location = new URL('http://localhost/grants');
  globalThis.document = { baseURI: 'http://localhost/', createElement: (tag) => new Element(tag), querySelector: () => ({}) };
  const responses = {
    '/api/grants': { calls: [], countries: [], extra: [], money: { usd_traced_p: 3000 }, sources: [], totals: {} },
    '/api/funded': { rows: [
      { pid: 1, s: 'A question the authors answer', stage: 'addressed in this paper', usd: 2000 },
      { pid: 2, s: 'A question the authors leave open', stage: 'left open', usd: 1000 },
    ] },
  };
  globalThis.fetch = async (url) => Response.json(responses[new URL(url, location).pathname] || { rows: [] });
  const { grants } = await import('../public/pages/fund.js');
  const page = await grants();
  await setImmediate();

  assert.ok(page.some((node) => node.textContent.includes('$3k to papers with problem statements')));
  const list = page.find((node) => node.tag === 'details');
  assert.equal(list.children[0].textContent, 'up to 150 papers ranked by traced funding');
  assert.match(list.textContent, /addressed in this paper.*left open/);
});
