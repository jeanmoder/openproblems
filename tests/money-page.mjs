import assert from 'node:assert/strict';
import { test } from 'node:test';
import { setImmediate } from 'node:timers/promises';

function element() {
  return {
    nodeType: 1, children: [], style: {},
    setAttribute() {}, addEventListener() {},
    append(...children) { this.children.push(...children); },
    replaceChildren(...children) { this.children = children; },
    get textContent() { return this.children.map((x) => x.textContent ?? x).join(''); },
  };
}

globalThis.document = { baseURI: 'http://localhost/', createElement: element };
const { moneyTab } = await import('../public/pages/money.js');
const { platform, session } = await import('../public/ui.js');

async function draw(mode, user) {
  platform.money_mode = mode;
  session.user = user;
  globalThis.fetch = async () => Response.json({
    mode, pledged: 40, returned: 0, returning: 0, lines: [], n_lines: 0,
    awards: [{ id: 'test', number: 1, title: 'Example award', status: 'paid', created: 1 }],
  });
  const page = moneyTab();
  await setImmediate();
  return page.textContent;
}

test('promise mode explains direct payment and keeps awards visible', async () => {
  for (const user of [null, { name: 'Sponsor' }]) {
    const text = await draw('promise', user);
    assert.match(text, /pay the solver directly/);
    assert.match(text, /\$40 promised on bounties/);
    assert.match(text, /Example award/);
    assert.doesNotMatch(text, /give to the fund|continue to payment|held by/);
  }
});

test('fund modes still offer the ledger and donation form', async () => {
  for (const mode of ['demo', 'manual']) {
    const text = await draw(mode, { name: 'Sponsor' });
    assert.match(text, /the ledger/);
    assert.match(text, /continue to payment/);
    assert.match(text, /Example award/);
  }
});
