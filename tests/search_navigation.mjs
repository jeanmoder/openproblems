import assert from 'node:assert/strict';
import { test } from 'node:test';

test('only the pending search on the current page can change the address', async (t) => {
  t.mock.timers.enable({ apis: ['setTimeout'] });
  const location = new URL('http://localhost/start');
  const window = new EventTarget();
  const input = new EventTarget();
  const form = new EventTarget();
  const page = { append() {}, replaceChildren() {}, querySelector() { return null; } };
  const elements = { '#q': input, '#find': form, '#page': page, '#notice': {}, '#acct': {} };
  const searches = [];
  Object.assign(globalThis, {
    location,
    history: {
      pushState: (_, __, path) => { location.href = new URL(path, location); },
      replaceState: (_, __, path) => { location.href = new URL(path, location); },
    },
    document: {
      baseURI: 'http://localhost/',
      querySelector: (name) => elements[name] ?? null,
      querySelectorAll: () => [],
      addEventListener() {},
      createElement: () => ({ append() {}, setAttribute() {} }),
    },
    addEventListener: window.addEventListener.bind(window),
    dispatchEvent: window.dispatchEvent.bind(window),
    PopStateEvent: Event,
    scrollTo() {},
    fetch: async (path) => {
      if (path.startsWith('/api/search')) searches.push(path);
      return Response.json({ version: 9 });
    },
  });
  await import('../public/app.js');
  await new Promise(setImmediate);

  const type = (text) => {
    input.value = text;
    input.dispatchEvent(new Event('input'));
  };

  await t.test('the search still opens after typing stops', () => {
    type('topology');
    t.mock.timers.tick(280);
    assert.equal(location.pathname, '/s/topology');
  });
  await t.test('submitting immediately starts one search', () => {
    searches.length = 0;
    type('geometry');
    form.dispatchEvent(new Event('submit', { cancelable: true }));
    assert.equal(location.pathname, '/s/geometry');
    t.mock.timers.tick(280);
    assert.equal(searches.length, 1);
  });
  await t.test('going back cancels typing from the page being left', () => {
    type('analysis');
    location.pathname = '/start';
    window.dispatchEvent(new Event('popstate'));
    t.mock.timers.tick(280);
    assert.equal(location.pathname, '/start');
  });
});
