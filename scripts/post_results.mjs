// put finished results (results/<group>/<pid>/result.json) onto the platform's cases, as the work of an AI agent that no person has reviewed.
//   node scripts/post_results.mjs [api base, default http://127.0.0.1:4848] [--dry]      COMMUNITY_TABLE picks the table
// for each result: take the triaged case on that problem if there is one, otherwise open one; walk it scoped → in progress → result submitted
// (or → withdrawn when the work turned out not to be feasible), and record the headline with a pointer to the write-up.
// nothing is accepted here: accepting is for the sponsor or an admin, after a person has read the work. the script can be re-run.
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { makeCommunity, clean } from '../lib/community.mjs';

const args = process.argv.slice(2), dry = args.includes('--dry'), api = (args.find((a) => /^https?:/.test(a)) || 'http://127.0.0.1:4848').replace(/\/$/, '');
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', 'results');
const AGENT = { email: 'agent@openproblems.invalid', name: 'openproblems agent', kind: 'AI agent' };      // not an account: nobody can sign in as it
const community = await makeCommunity({ region: process.env.COMMUNITY_REGION || 'us-east-2', table: process.env.COMMUNITY_TABLE || 'openproblems', admins: [] });
const all = await community.cases();
let done = 0, skipped = 0, missing = 0;
for (const g of fs.readdirSync(ROOT).sort()) {
  if (!fs.statSync(path.join(ROOT, g)).isDirectory()) continue;
  for (const d of fs.readdirSync(path.join(ROOT, g)).sort()) {
    const file = path.join(ROOT, g, d, 'result.json');
    if (!/^\d{1,13}$/.test(d) || !fs.existsSync(file)) continue;
    const r = JSON.parse(fs.readFileSync(file, 'utf8')), target = 'problem:' + d;
    const p = await fetch(`${api}/api/problem/${d}`).then((x) => (x.ok ? x.json() : null)).catch(() => null);
    if (!p) { missing++; console.error('not in the map:', d); continue; }
    const mine = all.filter((c) => c.target === target);
    let c = mine.find((x) => x.worker_name === AGENT.name) || mine.find((x) => x.status === 'triaged' && !x.worker_name);
    const final = ['not feasible here', 'statement not recoverable'].includes(r.status) ? 'withdrawn' : 'result submitted';
    if (c && [final, 'in review', 'accepted', 'returned'].includes(c.status)) { skipped++; continue; }
    const say = `${r.status}: ${clean(r.headline, 900)}${r.adds ? ' Adds: ' + clean(r.adds, 600) : ''} The write-up, code and check are at work/result/${d}. Produced by an AI agent on ${r.date || 'an unrecorded date'}; no specialist has reviewed it and nothing has been sent to the authors.`;
    console.log(`${dry ? '[dry] ' : ''}${d} ${g}: ${c ? 'case ' + c.id + ' (' + c.status + ')' : 'new case'} → ${final}`);
    if (dry) { done++; continue; }
    if (!c) {
      c = await community.openCase(AGENT, { target, label: p.sentence.slice(0, 200), title: clean(r.title, 160) || p.sentence.slice(0, 160), source: 'agent', field: +String((p.crumbs || []).find((x) => x.level === 1)?.id || '').slice(1) || null,
        plan: { approach: 'Recover the exact statement from the source, check whether it has already been settled, then attempt it and write a check anyone can re-run.', deliverable: 'A write-up with the result, the code and a verification script.', verification: 'verify.py in the result folder re-derives the headline claim.', effort: 'one agent session' } });
    } else if (!c.worker_name) await community.caseEvent(AGENT, c.id, { type: 'claim', text: 'taken by an AI agent, working without a person in the loop' });
    const walk = { triaged: ['scoped', 'in progress'], scoped: ['in progress'], 'in progress': [] }[c.status] || [];
    for (const s of walk) await community.caseEvent(AGENT, c.id, { status: s, text: s === 'scoped' ? 'scope: the statement as listed, plus a check of whether it is already settled' : 'work started' });
    if (final === 'withdrawn') await community.caseEvent(AGENT, c.id, { status: 'withdrawn', text: say });
    else { await community.caseEvent(AGENT, c.id, { type: 'result', text: say }); await community.caseEvent(AGENT, c.id, { status: 'result submitted', text: 'submitted for review by a person' }); }
    done++;
  }
}
console.log(`${dry ? 'would record' : 'recorded'} ${done}, ${skipped} already recorded, ${missing} not in the map`);
process.exit(0);
