import assert from 'node:assert/strict';
import test from 'node:test';
import { cases } from '../lib/cases.mjs';

const success = { status: 'completed', conclusion: 'success' };
const firstPage = Array.from({ length: 100 }, (_, id) => ({ id, ...success }));

async function submit(t, lastPage) {
  const pages = [];
  t.mock.method(globalThis, 'fetch', async (url) => {
    const page = new URL(url).searchParams.get('page') || '1';
    pages.push(page);
    return page === '1' ? Response.json({ total_count: 101, check_runs: firstPage }) : lastPage;
  });
  const store = { list: async () => [], tx: async () => {}, Put: (item) => item };
  const ctx = { cfg: { github: { api: 'https://api.github.com' }, solutionsPerDay: 1 }, needConfirmed() {}, bump() {} };
  const { check } = await cases(store, ctx, {}, {}).postSolution({ email: 'solver@example.org', name: 'Solver' }, {
    target: 'problem:1', title: 'A machine-checked result', summary: 'An exact result with a machine check at the linked commit.',
    links: ['https://example.org/proof'], check: 'https://github.com/example/proof/commit/0123abc', agree: true,
  });
  return { check, pages };
}

test('a failed check on page two prevents a passing badge', async (t) => {
  const { check, pages } = await submit(t, Response.json({ total_count: 101, check_runs: [{ id: 100, ...success, conclusion: 'failure' }] }));
  assert.equal(check.state, 'failed');
  assert.equal(check.runs, 101);
  assert.deepEqual(pages, ['1', '2']);
});

test('all 101 passing checks are counted', async (t) => {
  const { check } = await submit(t, Response.json({ total_count: 101, check_runs: [{ id: 100, ...success }] }));
  assert.equal(check.state, 'passed');
  assert.equal(check.runs, 101);
});

test('a missing GitHub page leaves the machine check unreadable', async (t) => {
  const { check } = await submit(t, new Response(null, { status: 503 }));
  assert.equal(check.state, 'unknown');
});
