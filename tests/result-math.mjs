// Run with node --test tests/result-math.mjs
import assert from 'node:assert/strict';
import { test } from 'node:test';

test('the listed problem links typeset formulas without changing their targets', async () => {
  const links = [];
  const element = () => ({
    nodeType: 1,
    children: [],
    attrs: {},
    style: {},
    append(child) { this.children.push(child); },
    setAttribute(key, value) { this.attrs[key] = value; },
  });
  globalThis.document = {
    baseURI: 'http://localhost/',
    head: element(),
    querySelector: element,
    createElement(tag) {
      const el = element();
      if (tag === 'a') links.push(el);
      return el;
    },
  };
  const problem = (pid, s) => ({ pid, s, people: [] });
  globalThis.fetch = async () => Response.json({
    title: 'A result', files: [],
    problem: problem(1, 'Prove that $x^2=x$ for these values.'),
    also_problems: [problem(2, 'Is $f(n)$ bounded?'), problem(3, 'A plain statement.')],
  });

  const { resultPage } = await import('../public/pages/work.js');
  await resultPage(1);
  const listed = links.filter((link) => link.attrs.href?.startsWith('q/'));
  assert.deepEqual(listed.map((link) => link.attrs.href), ['q/1', 'q/2', 'q/3']);
  assert.deepEqual(listed[0].children.map((part) => part.attrs?.['data-tex'] ?? part),
    ['Prove that ', '$x^2=x$', ' for these values.']);
  assert.deepEqual(listed[1].children.map((part) => part.attrs?.['data-tex'] ?? part),
    ['Is ', '$f(n)$', ' bounded?']);
  assert.deepEqual(listed[2].children, ['A plain statement.']);
});
