// summarise a spot test (reviews/<date>/out_*.json, written by reviewers) into docs/audit.json (it was shown on the About page until 2026-11-30, and is no longer served),
// and check against the running server what became of the statements the reviewers singled out as worst and of the cases they put forward.
//   node scripts/audit.mjs reviews/2026-11-27 [api base, default http://127.0.0.1:4848]
import fs from 'node:fs';
import path from 'node:path';

const dir = process.argv[2], api = (process.argv[3] || 'http://127.0.0.1:4848').replace(/\/$/, '');
if (!dir) { console.error('usage: node scripts/audit.mjs <dir> [api]'); process.exit(1); }
const get = (p) => fetch(api + '/api/' + p).then((r) => (r.ok ? r.json() : null)).catch(() => null);
const LABEL = { formal: 'computer science, mathematics, decision sciences', physical: 'physics, chemistry, materials, chemical engineering', engineering_earth: 'engineering, energy, earth, environment',
  life: 'life sciences', health: 'health sciences', social: 'social sciences', humanities: 'arts and humanities' };
const groups = [], after = { worst: 0, gone: 0, set_aside: 0, still: 0, by_why: {} }, cases = { n: 0, listed: 0, set_aside: 0, missing: 0 }, fields = new Set();
if (!(await get('meta'))) { console.error('no server at ' + api); process.exit(1); }
for (const f of fs.readdirSync(dir).filter((x) => /^out_.*\.json$/.test(x)).sort()) {
  const d = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')), a = d.audit || [], sum = (k) => a.reduce((s, x) => s + (+x[k] || 0), 0);
  for (const x of a) for (const w of x.worst_examples || []) {
    if (!+w.pid) continue;
    after.worst++; const p = await get('problem/' + w.pid);
    if (!p) after.gone++; else if (p.meta) { after.set_aside++; after.by_why[p.why] = (after.by_why[p.why] || 0) + 1; } else after.still++;
  }
  for (const c of d.cases || []) { cases.n++; fields.add(+c.field); const p = await get('problem/' + c.pid); if (!p) cases.missing++; else if (p.meta) cases.set_aside++; else cases.listed++; }
  groups.push({ group: d.group, fields: LABEL[d.group] || d.group, checked: sum('problems_checked'), genuine: sum('genuine'), boilerplate: sum('boilerplate'), mis: sum('misextracted_or_mistyped'),
    themes_checked: sum('themes_checked'), themes_real: sum('themes_real'), funding_ok: a.filter((x) => x.funding_plausible === true).length, nodes: a.length, read: d.triage?.read || 0, selected: (d.cases || []).length,
    defects: (d.fixes || []).slice(0, 3).map((x) => String(x.defect).slice(0, 260)), fit: d.fit || null });
}
const tot = (k) => groups.reduce((s, g) => s + g[k], 0);
// a second reading of the same places after the rules changed (re_*.json), if there is one
const re = { checked: 0, genuine: 0, boilerplate: 0, mis: 0, nodes: 0, notes: [] };
for (const f of fs.readdirSync(dir).filter((x) => /^re_.*\.json$/.test(x)).sort()) {
  const d = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  for (const x of d.nodes || []) { re.nodes++; re.checked += +x.checked || 0; re.genuine += +x.genuine || 0; re.boilerplate += +x.boilerplate || 0; re.mis += +x.mis || 0; }
  re.notes.push(...(d.notes || []).slice(0, 4).map((x) => String(x).slice(0, 260)));
}
const out = { date: path.basename(dir), totals: Object.fromEntries(['checked', 'genuine', 'boilerplate', 'mis', 'themes_checked', 'themes_real', 'funding_ok', 'nodes', 'read', 'selected'].map((k) => [k, tot(k)])), case_fields: fields.size, groups, after, cases, reread: re.nodes ? re : null };
fs.writeFileSync('docs/audit.json', JSON.stringify(out));
console.log(JSON.stringify({ totals: out.totals, case_fields: out.case_fields, after, cases, reread: re.nodes ? { ...re, notes: re.notes.length } : null }));
