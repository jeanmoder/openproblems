import assert from 'node:assert/strict';
import { setImmediate } from 'node:timers/promises';
import { test } from 'node:test';

// The page uses these parts of the DOM to build its lists and controls.
class Element {
  nodeType = 1;
  children = [];
  style = {};
  attributes = {};
  setAttribute(name, value) {
    this.attributes[name] = String(value);
    if (name === 'hidden') this.hidden = true;
  }
  append(...children) { this.children.push(...children); }
  replaceChildren(...children) { this.children = children; }
  addEventListener() {}
  querySelector() { return null; }
  querySelectorAll() { return []; }
}

globalThis.document = { baseURI: 'http://localhost/', createElement: () => new Element(), querySelector: () => new Element() };
globalThis.location = new URL('http://localhost/work/cases?status=result%20submitted&field=26');
const { board } = await import('../public/pages/work.js');

function find(node, matches) {
  if (!(node instanceof Element)) return [];
  return [...(matches(node) ? [node] : []), ...node.children.flatMap((child) => find(child, matches))];
}

async function drawCases(rows, wall = null) {
  const requests = [];
  globalThis.fetch = async (path) => {
    const url = new URL(path, location);
    if (url.pathname === '/api/tree') return Response.json({ nodes: [] });
    assert.equal(url.pathname, '/api/cases');
    const offset = Number(url.searchParams.get('offset'));
    requests.push([offset, url.searchParams.get('status'), url.searchParams.get('field')]);
    return Response.json({ total: rows.length, by_status: {}, rows: rows.slice(offset, offset + 50), wall });
  };
  const page = new Element();
  page.append(...await board('cases'));
  await setImmediate();
  return { page, requests };
}

test('the cases page loads later pages with the same status and field', async () => {
  const rows = Array.from({ length: 52 }, (_, i) => ({ id: String(i), title: `Case ${i}`, status: 'result submitted', updated: 0 }));
  const { page, requests } = await drawCases(rows);
  const [more] = find(page, (el) => el.className === 'more');
  const links = () => find(page, (el) => el.attributes.href?.startsWith('work/case/')).map((el) => el.attributes.href);
  assert.equal(links().length, 50);
  assert.equal(more?.hidden, false);
  await more.onclick();
  assert.deepEqual(links(), rows.map(({ id }) => `work/case/${id}`));
  assert.deepEqual(requests, [[0, 'result submitted', '26'], [50, 'result submitted', '26']]);
  assert.equal(more.hidden, true);
});

test('cases withheld from a visitor show one sign-in prompt', async () => {
  const { page } = await drawCases([], { free: 10, left: 0, hidden: 50, cut: { rows: 50 } });
  assert.equal(find(page, (el) => el.className === 'walled').length, 1);
  assert.equal(find(page, (el) => el.className === 'empty').length, 0);
});
