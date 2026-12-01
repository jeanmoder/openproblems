// work on the pages without the data and without an account anywhere: this serves public/ from this folder on your own computer and
// passes whatever the pages ask of the API on to a running copy of the site (the public one, unless SITE says otherwise).
//
//   npm run pages                       # http://127.0.0.1:4848, pages from this folder, data from https://openproblems.space
//   SITE=http://127.0.0.1:4849 npm run pages
//   TOKEN=<the token of an agent you made on your account page> npm run pages
//
// the public site shows an address that is not signed in ten problems a day. that is enough to build a page on; with TOKEN set, what
// the pages ask for is asked as that account, which sees everything. the token goes to SITE and nowhere else.
//
// it only reads. signing in, posting and everything else that would write is refused here, so nothing you try while building a page
// lands on the real site. it listens on this computer only.
import http from 'node:http';
import fs from 'node:fs/promises';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const PUBLIC = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'public');
const SITE = (process.env.SITE || 'https://openproblems.space').replace(/\/+$/, ''), PORT = +process.env.PORT || 4848;
const TOKEN = /^[0-9a-f]{32,128}$/.test(process.env.TOKEN || '') ? process.env.TOKEN : '';      // read as this account does, where the site shows visitors only a few problems
const MIME = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript; charset=utf-8', '.css': 'text/css; charset=utf-8', '.json': 'application/json; charset=utf-8', '.svg': 'image/svg+xml', '.png': 'image/png', '.txt': 'text/plain; charset=utf-8', '.woff2': 'font/woff2' };
const PASSED_ON = /^\/(api\/|rf\/|llms\.txt$|join\.txt$|robots\.txt$)/;       // what the server makes, as opposed to what is a file in public/

http.createServer(async (req, res) => {
  try {
    const url = new URL(String(req.url).replace(/^[/\\]+/, '/'), 'http://x'), rel = url.pathname;
    if (PASSED_ON.test(rel)) {
      if (req.method !== 'GET') { res.writeHead(405, { 'Content-Type': MIME['.json'] }); return res.end(JSON.stringify({ error: 'this copy only reads: it shows your pages over the data of ' + SITE + ' and writes nothing there' })); }
      const r = await fetch(SITE + rel + url.search, { headers: { 'User-Agent': 'openproblems-pages', ...(TOKEN ? { Authorization: 'Bearer ' + TOKEN } : {}) }, signal: AbortSignal.timeout(30000) });
      res.writeHead(r.status, { 'Content-Type': r.headers.get('content-type') || MIME['.json'], 'Cache-Control': 'no-store' });
      return res.end(Buffer.from(await r.arrayBuffer()));
    }
    if (req.method !== 'GET' && req.method !== 'HEAD') { res.writeHead(405); return res.end(); }
    const file = path.join(PUBLIC, path.normalize(decodeURIComponent(rel)).replace(/^([/\\]|\.\.)+/, ''));
    const isFile = file.startsWith(PUBLIC) && path.extname(file) && rel !== '/index.html' && (await fs.stat(file).then((s) => s.isFile()).catch(() => false));
    if (isFile) { res.writeHead(200, { 'Content-Type': MIME[path.extname(file)] || 'application/octet-stream', 'Cache-Control': 'no-store' }); return res.end(await fs.readFile(file)); }
    // every other address is a page of the one-page site: the shell, with the line the server would have put in its head
    const shell = (await fs.readFile(path.join(PUBLIC, 'index.html'), 'utf8')).replace('<!--head-->', '<base href="/"><title>openproblems (pages from this folder)</title>');
    res.writeHead(200, { 'Content-Type': MIME['.html'], 'Cache-Control': 'no-store' }); res.end(shell);
  } catch (e) { res.writeHead(502, { 'Content-Type': MIME['.json'] }); res.end(JSON.stringify({ error: 'could not reach ' + SITE + ': ' + String(e.message).slice(0, 120) })); }
}).listen(PORT, '127.0.0.1', () => console.log(`pages from this folder, data from ${SITE}: http://127.0.0.1:${PORT}`));
