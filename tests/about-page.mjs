import assert from 'node:assert/strict';
import { test } from 'node:test';

test('the browse introduction distinguishes listed statements from those marked left open', async () => {
  function element() {
    return {
      nodeType: 1, children: [], style: {},
      setAttribute() {},
      append(...children) { this.children.push(...children); },
      get textContent() { return this.children.map((child) => child.textContent ?? child).join(''); },
    };
  }

  globalThis.document = { baseURI: 'http://localhost/', createElement: element, querySelector: () => element('main') };
  globalThis.fetch = async () => Response.json({
    version: 9, counts: { problems: 1250, left_open: 240 }, snapshot: {},
  });

  const { about } = await import('../public/pages/ref.js');
  const page = await about();
  const browse = page.flat().find((el) => el.textContent.startsWith('1 · browse.'));
  assert.match(browse.textContent, /1,250 problem statements from papers since 2021/);
  assert.match(browse.textContent, /marks 240 as left open by their source papers/);
});
