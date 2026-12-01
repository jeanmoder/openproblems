// load cases put forward by the AI triage pass (JSON files written by the reviewers) into the platform as "triaged" cases that no one holds.
//   node scripts/seed_cases.mjs <dir with out_*.json> [api base, default http://127.0.0.1:4848]      COMMUNITY_TABLE picks the table
// each case must point at a statement the map lists; a problem already carrying a triage case is skipped, so the script can be re-run.
import fs from 'node:fs';
import path from 'node:path';
import { makeCommunity, clean } from '../lib/community.mjs';

const dir = process.argv[2], api = (process.argv[3] || 'http://127.0.0.1:4848').replace(/\/$/, '');
if (!dir) { console.error('usage: node scripts/seed_cases.mjs <dir> [api]'); process.exit(1); }
const community = await makeCommunity({ region: process.env.COMMUNITY_REGION || 'us-east-2', table: process.env.COMMUNITY_TABLE || 'openproblems', admins: [] });
const have = new Set((await community.cases()).filter((c) => c.source === 'ai-triage').map((c) => c.target));
let added = 0, skipped = 0, missing = 0, unlisted = 0;
for (const f of fs.readdirSync(dir).filter((x) => /^out_.*\.json$/.test(x)).sort()) {
  const d = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8'));
  for (const c of d.cases || []) {
    const target = 'problem:' + c.pid;
    if (have.has(target)) { skipped++; continue; }
    const p = await fetch(`${api}/api/problem/${c.pid}`).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    if (!p) { missing++; console.error('not in the map any more:', c.pid, 'in', f); continue; }
    if (p.meta) { unlisted++; console.error('set aside by the map (' + p.why + '):', c.pid, 'in', f); continue; }   // a case must point at a statement the map itself lists
    await community.openCase(null, { target, label: p.sentence.slice(0, 200), title: clean(c.title, 160) || p.sentence.slice(0, 160), source: 'ai-triage', field: +c.field || null,
      plan: { approach: clean(c.approach, 3000), deliverable: clean(c.deliverable, 1000), verification: clean(c.verification, 1500), effort: clean(c.effort, 200), needs: clean(c.needs, 1000), risk: clean(c.risk, 1500),
        tractability: ['high', 'medium'].includes(c.tractability) ? c.tractability + ' tractability' : null, outreach: clean(c.outreach, 1500) } });
    have.add(target); added++;
  }
}
console.log(`added ${added}, skipped ${skipped} already present, ${missing} no longer in the map, ${unlisted} set aside by the map`);
process.exit(0);
