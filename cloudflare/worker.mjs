// openproblems at the edge, on Cloudflare.
//
// Cloudflare serves the files in public/ itself (wrangler.jsonc: assets) and never runs this for them. Everything else comes here: the API,
// the page shell with its title, the result files. This passes each of those to the origin, the machine that holds the query engine, and
// hands back what it says. The origin answers only requests that carry ORIGIN_KEY, so the one way to the site is through Cloudflare.
//   ORIGIN       the origin's https address (a var in wrangler.jsonc)
//   ORIGIN_KEY   the secret the origin asks for (deploy/launch.sh sets it on both sides)
const MAX_BODY = 100000;                      // the origin reads at most 30 kB of any request; this keeps larger ones from leaving the edge
const PAGE = (msg) => `<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>openproblems</title><p style="font:16px/1.5 Arial,Helvetica,sans-serif;margin:3em 1em;max-width:40em">${msg}</p>`;
const say = (api, status, msg) => (api
  ? Response.json({ error: msg }, { status, headers: { 'Cache-Control': 'no-store' } })
  : new Response(PAGE(msg), { status, headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'no-store' } }));

export default {
  async fetch(request, env) {
    const url = new URL(request.url), api = url.pathname.startsWith('/api/');
    // one address for the site: https, without www (a copy run on your own computer is left alone)
    const local = url.hostname === '127.0.0.1' || url.hostname === 'localhost';
    if (!local && (url.protocol === 'http:' || url.hostname.startsWith('www.'))) {
      url.protocol = 'https:'; if (url.hostname.startsWith('www.')) url.hostname = url.hostname.slice(4);
      return Response.redirect(url.toString(), 301);
    }
    if (!env.ORIGIN || !env.ORIGIN_KEY) return say(api, 503, 'the site is not set up yet.');
    const bodied = request.method !== 'GET' && request.method !== 'HEAD';
    if (bodied && +(request.headers.get('content-length') || 0) > MAX_BODY) return say(api, 413, 'that is too large.');
    const body = bodied ? await request.arrayBuffer() : undefined;
    if (body && body.byteLength > MAX_BODY) return say(api, 413, 'that is too large.');

    // what the visitor sent, plus the key and the visitor's address. set, never appended: a visitor cannot supply either
    const headers = new Headers(request.headers);
    headers.set('X-Origin-Key', env.ORIGIN_KEY);
    headers.set('X-Client-IP', request.headers.get('CF-Connecting-IP') || '');
    let res;
    // the address at the origin is the origin's own scheme and host with the path and query of the request, set field by field. it is never
    // made by resolving the path against the origin: a path such as //other.host/x, or /\other.host/x, would then name another host, which
    // would be sent the key and whose answer would be served as this site's
    const origin = new URL(env.ORIGIN), target = new URL(origin);
    target.pathname = url.pathname; target.search = url.search;
    if (target.origin !== origin.origin || target.username || target.password) return say(api, 400, 'that address cannot be asked for.');
    try { res = await fetch(target, { method: request.method, headers, body, redirect: 'manual' }); }
    catch { return say(api, 502, 'the server is not answering. try again in a minute.'); }
    // 403 from the origin's door means the key is wrong; 502 to 504 mean the engine behind it is restarting
    if (res.status === 403 && !res.headers.get('content-type')?.includes('json')) return say(api, 502, 'the site is not set up right: its two halves do not agree on their key.');
    if (res.status >= 502 && res.status <= 504) return say(api, 502, 'the server is restarting. try again in a minute.');
    const out = new Response(res.body, res);
    out.headers.delete('alt-svc'); out.headers.delete('via');     // these describe the origin's own address, not this one
    return out;
  },
};
