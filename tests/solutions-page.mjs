import assert from 'node:assert/strict';
import { test } from 'node:test';

test('the solutions tab requests newest submissions with its filters', async () => {
  const element = () => ({ nodeType: 1, setAttribute() {}, append() {}, replaceChildren() {}, addEventListener() {} });
  globalThis.document = { baseURI: 'http://localhost/', createElement: element, querySelector: element };
  globalThis.location = new URL('http://localhost/work/solutions?field=26&status=result%20submitted');
  let params;
  globalThis.fetch = async (path) => {
    const url = new URL(path, location);
    if (url.pathname === '/api/tree') return Response.json({ nodes: [] });
    assert.equal(url.pathname, '/api/solutions');
    params = url.searchParams;
    return Response.json({ total: 0, rows: [] });
  };

  const { board } = await import('../public/pages/work.js');
  await board('solutions');
  assert.equal(params.get('sort'), 'new');
  assert.equal(params.get('field'), '26');
  assert.equal(params.get('status'), 'result submitted');
  assert.equal(params.get('offset'), '0');
});
