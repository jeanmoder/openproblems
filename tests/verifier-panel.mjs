import assert from 'node:assert/strict';
import { test } from 'node:test';
import { isDeepStrictEqual } from 'node:util';
import { cases } from '../lib/cases.mjs';
import { Refused } from '../lib/store.mjs';

const ada = { email: 'ada@example.test', name: 'Ada', reviewer: true };
const bo = { email: 'bo@example.test', name: 'Bo', reviewer: true };

function setup(initial = {}, onRead = () => {}) {
  const solution = { pk: 'C#proof', id: 'proof', target: 'ask:question', source: 'solution', status: 'result submitted', ...initial };
  const events = [];
  const store = {
    get: async () => structuredClone(solution),
    under: async (_pk, prefix) => prefix === 'E#' ? events : [],
    Put: (item) => ({ item }),
    Update: (_key, _expression, values, _names, condition) => ({ values, condition }),
    tx: async ([{ values, condition }, { item }]) => {
      const previousPanel = condition?.match(/#panel = (:\w+)/)?.[1];
      const statusList = condition?.match(/#status in \(([^)]+)\)/)?.[1];
      if ((condition?.includes('attribute_not_exists(#panel)') && Object.hasOwn(solution, 'panel')) ||
          (previousPanel && !isDeepStrictEqual(solution.panel, values[previousPanel])) ||
          (statusList && !statusList.split(', ').some((key) => values[key] === solution.status))) throw new Refused(409, 'record changed');
      Object.assign(solution, { panel: values[':v0'], updated: values[':v1'] });
      events.push(item);
    },
  };
  const ctx = { cfg: {}, confirmed: () => true, needAdmin() {}, find: async () => ada };
  const bounty = { showBounty: () => null };
  const verification = { promisedBy: async () => { onRead(solution); return false; } };
  return { api: cases(store, ctx, bounty, verification), solution, events };
}

test('two verifiers joining an empty panel cannot silently lose a seat', async () => {
  const { api, solution, events } = setup();
  const attempts = await Promise.allSettled([api.claimToVerify(ada, 'proof'), api.claimToVerify(bo, 'proof')]);
  const missed = attempts.flatMap((attempt, index) => attempt.status === 'rejected' ? [index] : []);
  assert.equal(missed.length, 1, 'one stale write must be rejected');
  assert.equal(attempts[missed[0]].reason.code, 409);
  assert.equal(events.length, 1);
  await api.claimToVerify([ada, bo][missed[0]], 'proof');
  assert.deepEqual(solution.panel.map((p) => p.name).sort(), ['Ada', 'Bo']);
  assert.equal(events.length, 2);
});

test('admin removal and a verifier joining cannot silently undo one another', async () => {
  const { api, solution, events } = setup({ panel: [ada] });
  const removeAda = () => api.panel({ name: 'Admin' }, 'proof', { email: ada.email, remove: true });
  const joinBo = () => api.claimToVerify(bo, 'proof');
  const actions = [removeAda, joinBo];
  const attempts = await Promise.allSettled(actions.map((action) => action()));
  const missed = attempts.flatMap((attempt, index) => attempt.status === 'rejected' ? [index] : []);
  assert.equal(missed.length, 1, 'one stale write must be rejected');
  assert.equal(attempts[missed[0]].reason.code, 409);
  await actions[missed[0]]();
  assert.deepEqual(solution.panel.map((p) => p.name), ['Bo']);
  assert.equal(events.length, 2);
});

test('a verifier cannot join a solution that left review after it was read', async () => {
  const { api, solution, events } = setup({}, (record) => { record.status = 'withdrawn'; });
  await assert.rejects(api.claimToVerify(ada, 'proof'), { code: 409 });
  assert.equal(solution.panel, undefined);
  assert.equal(events.length, 0);
});
