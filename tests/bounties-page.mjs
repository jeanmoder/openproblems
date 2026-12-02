import assert from 'node:assert/strict';
import { test } from 'node:test';
import { setImmediate } from 'node:timers/promises';

function element() {
  return {
    nodeType: 1, children: [],
    setAttribute() {}, addEventListener() {},
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children = children; },
    get textContent() { return this.children.map((x) => x.textContent ?? x).join(''); },
  };
}

globalThis.document = { baseURI: 'http://localhost/', createElement: element, querySelector: element };
globalThis.location = new URL('http://localhost/work/bounties?kind=commission&field=26');
const { board } = await import('../public/pages/work.js');
const { platform } = await import('../public/ui.js');

async function draw(mode) {
  platform.money_mode = mode;
  let params;
  globalThis.fetch = async (path) => {
    const url = new URL(path, location);
    if (url.pathname === '/api/tree') return Response.json({ nodes: [] });
    assert.equal(url.pathname, '/api/bounties');
    params = url.searchParams;
    return Response.json({ money_mode: mode, held: 0, pledged: 40, by_status: {}, rows: [] });
  };
  const page = await board('bounties');
  await setImmediate();
  return { text: page.flat(Infinity).map((x) => x.textContent).join(' '), params };
}

test('the promise board explains direct payment and skips the obsolete kind filter', async () => {
  const { text, params } = await draw('promise');
  assert.match(text, /pay the solver directly/);
  assert.match(text, /\$40 promised/);
  assert.doesNotMatch(text, /commissioned case|held on bounties/);
  assert.equal(params.get('kind') || '', '');
  assert.equal(params.get('field'), '26');
});

test('fund modes keep the commissioned-case filter and held total', async () => {
  for (const mode of ['demo', 'manual']) {
    const { text, params } = await draw(mode);
    assert.match(text, /commissioned case/);
    assert.match(text, /held on bounties/);
    assert.equal(params.get('kind'), 'commission');
  }
});
