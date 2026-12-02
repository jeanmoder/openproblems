import assert from 'node:assert/strict';
import { test } from 'node:test';

test('problem kind links preserve the other selected filters', async () => {
  const links = [];
  function element() {
    return {
      nodeType: 1, children: [], attrs: {}, style: {},
      setAttribute(key, value) { this.attrs[key] = value; },
      append(...children) { this.children.push(...children); },
      replaceChildren(...children) { this.children = children; },
      addEventListener() {},
      get textContent() { return this.children.map((child) => child.textContent ?? child).join(''); },
      set textContent(value) { this.children = [value]; },
    };
  }
  globalThis.document = {
    baseURI: 'http://localhost/', querySelector: element,
    createElement(tag) {
      const el = element();
      if (tag === 'a') links.push(el);
      return el;
    },
  };
  globalThis.location = new URL('http://localhost/n/t11564/problems?kind=hard+problem&stage=left+open&wt=theory+or+proof&desk=1&funded=1');
  globalThis.fetch = async (url) => Response.json(url.startsWith('/api/node/t11564/s/') ? { rows: [] } : {
    id: 't11564', name: 'Mathematical Inequalities and Applications', level: 3,
    children: [], crumbs: [], about: { target: 'node:t11564', posts: [] },
  });

  const { node } = await import('../public/pages/map.js');
  await node('t11564', 'problems');
  const load = (prefix) => new URL(links.find((el) => el.className?.startsWith('chip') && el.textContent.startsWith(prefix)).attrs.href, document.baseURI);
  const current = Object.fromEntries(location.searchParams);
  assert.deepEqual(Object.fromEntries(load('unknown').searchParams), { ...current, kind: 'unknown' });
  const { kind, ...otherFilters } = current;
  assert.deepEqual(Object.fromEntries(load(kind).searchParams), otherFilters);
});
