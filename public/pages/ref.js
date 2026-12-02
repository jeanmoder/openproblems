// reference pages: journals, institutions, conferences, people, other divisions of knowledge, self-descriptions, search, and what this is
import { h, api, a, nm, ext, full, short, usd, country, sep, row, head, empty, journalRow, uniRow, personRow, paperLine, pager, tint, kv, select, query, setQuery, kwHref, crumbBar, platform } from '../ui.js';
import { aboutBlock } from './social.js';
import { meta, tree } from './map.js';

export async function journals() {
  const sp = query(), [m, t] = await Promise.all([meta(), tree()]); tint(null);
  const first = await api('journals?' + sp); let used = false;
  return [h('h2', {}, 'journals'),
    h('div', { class: 'facts' }, h('b', {}, full(first.total)), sp.size ? ' match' : ' journals, conferences, book series and repositories', ' · ', full(m.counts.source_homepage), ' have a homepage on record'),
    h('div', { class: 'filter' }, select(first.types.map((x) => [x.type, `${x.type} (${full(x.n)})`]), sp.get('type') || '', (v) => setQuery('type', v), 'every kind'),
      select(t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name)).map((f) => [f.id, f.name]), sp.get('field') || '', (v) => setQuery('field', v), 'every field'),
      h('input', { placeholder: 'country code, e.g. BR', value: sp.get('country') || '', maxlength: 2, size: 20, onchange: (e) => setQuery('country', e.target.value.toUpperCase()) }),
      h('label', {}, h('input', { type: 'checkbox', checked: sp.get('oa') === '1', onchange: (e) => setQuery('oa', e.target.checked ? '1' : '') }), ' open access')),
    pager(async (off) => { if (!off && !used) { used = true; return first.rows; } return (await api(`journals?${sp}&offset=${off}`)).rows; }, journalRow, head('journal or venue', 'h-index'))];
}
export async function journal(id) {
  const s = await api('journal/' + id); tint(s.crumbs);
  return [crumbBar(s.crumbs, s.type), h('h2', {}, s.name),
    h('div', { class: 'facts' }, sep([[h('b', {}, full(s.works)), ' works'], [h('b', {}, full(s.cites)), ' citations'], ['h-index ', h('b', {}, full(s.h))]])),
    kv([['publisher', s.publisher], ['country', country(s.country)], ['issn', s.issn], ['years', s.first_year && `${s.first_year}–${s.last_year || ''}`], ['open access', s.is_oa ? 'yes' + (s.in_doaj ? ', listed in DOAJ' : '') : 'no'], ['publication fee', s.apc_usd ? '$' + full(s.apc_usd) : null]]),
    h('div', { class: 'out' }, ext(s.homepage, 'homepage ↗'), ext('https://openalex.org/S' + s.id, 'openalex ↗')),
    s.conf?.said ? [h('h3', {}, 'conference papers ', h('span', { class: 'muted' }, [2021, 2022, 2023, 2024, 2025, 2026].map((y) => `${y}: ${full(s.conf['w' + (y - 2000)])}`).join(' · '))),
      [...new Set(s.conf.said.map((k) => k.year))].map((y) => [h('h3', {}, 'presented in ' + y, ' ', h('span', { class: 'muted' }, 'most frequent themes, then most cited papers')),
        h('p', {}, sep(s.conf.said.filter((k) => k.year === y).slice(0, 25).map((k) => [a(kwHref(k.slug), k.name), ' ', h('span', { class: 'num' }, k.n)]))),
        (s.conf.papers || []).filter((g) => g.year === y).slice(0, 10).map((g) => h('div', { class: 'prop' }, paperLine(g)))])] : null,
    aboutBlock(s.about, ['correction', 'homepage'], 'something wrong or missing?')];
}
export async function universities(code) {
  tint(null);
  if (!code) {
    const [m, c] = await Promise.all([meta(), api('countries')]);
    return [h('h2', {}, 'universities'),
      h('div', { class: 'facts' }, h('b', {}, full(m.counts.institution)), ' institutions in ', h('b', {}, full(c.rows.filter((r) => r.institutions).length)), ' countries · ', a('universities/all', 'all of them, by h-index')),
      h('ul', { class: 'rows', style: 'max-width:620px;margin-top:10px' }, head('country', 'institutions · people'), c.rows.filter((r) => r.institutions).map((r) => row(nm('universities/' + r.code, country(r.code)), h('span', { class: 'num' }, full(r.institutions) + ' · ' + short(r.people)))))];
  }
  const sp = query(), base = code === 'all' ? '' : 'country=' + code + '&', type = sp.get('type') || '', first = await api(`universities?${base}type=${type}`); let used = false;
  return [h('div', { class: 'crumbs' }, a('universities', 'universities')), h('h2', {}, code === 'all' ? 'every institution' : country(code)),
    h('div', { class: 'facts' }, h('b', {}, full(first.total)), ' institutions'),
    h('div', { class: 'chips' }, h('a', { class: 'chip' + (type ? '' : ' on'), href: 'universities/' + code }, 'all'), first.types.filter((x) => x.type).map((x) => h('a', { class: 'chip' + (type === x.type ? ' on' : ''), href: `universities/${code}?type=${x.type}` }, x.type, ' ', h('span', { class: 'num' }, full(x.n))))),
    pager(async (off) => { if (!off && !used) { used = true; return first.rows; } return (await api(`universities?${base}type=${type}&offset=${off}`)).rows; }, uniRow, head('institution', 'h-index'))];
}
export async function university(id) {
  const i = await api('university/' + id); tint(null);
  return [h('div', { class: 'crumbs' }, sep([a('universities', 'universities'), a('universities/' + i.country, country(i.country)), i.type], ' / ')), h('h2', {}, i.name),
    h('div', { class: 'facts' }, sep([[i.city, i.region, country(i.country)].filter(Boolean).join(', '), [h('b', {}, full(i.works)), ' works'], [h('b', {}, full(i.cites)), ' citations'], [h('b', {}, full(i.n_people)), ' people']])),
    h('div', { class: 'out' }, ext(i.homepage, 'homepage ↗'), ext(i.wikipedia, 'wikipedia ↗'), i.ror && ext('https://ror.org/' + i.ror, 'ror ↗'), ext('https://openalex.org/I' + i.id, 'openalex ↗')),
    h('h3', {}, 'people ', h('span', { class: 'muted' }, 'by h-index')), pager((off) => api(`university/${id}/people?offset=${off}`).then((r) => r.rows), personRow, null, 'no one listed here yet'),
    aboutBlock(i.about, ['correction', 'homepage'], 'something wrong or missing?')];
}
export async function conferences() {
  const sp = query(), t = await tree(); tint(null);
  const first = await api('conferences?' + sp); let used = false;
  const box = h('div', {}), inp = h('input', { type: 'search', placeholder: 'find a conference series' });
  const draw = () => box.replaceChildren(pager((off) => api(`confsites?q=${encodeURIComponent(inp.value)}&offset=${off}`).then((r) => r.rows),
    (x) => row(h('span', { class: 'nm' }, x.name), h('span', { class: 'sub' }, x.origin), x.url ? ext(x.url, 'website ↗') : null, ext(x.ref, x.origin === 'dblp' ? 'dblp ↗' : 'wikidata ↗')), null, 'no series found'));
  inp.onchange = draw; draw();
  return [h('h2', {}, 'conferences'),
    h('div', { class: 'facts' }, h('b', {}, full(first.total)), ' venues with at least 20 conference papers or abstracts since 2021'),
    h('p', { class: 'note' }, 'open a venue to see what was presented each year. to see what a whole field is saying at conferences, open the field and choose “conferences”. talks, keynotes and panels are not recorded anywhere open — this is the papers and abstracts.'),
    h('div', { class: 'filter' }, select(t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name)).map((f) => [f.id, f.name]), sp.get('field') || '', (v) => setQuery('field', v), 'every field')),
    pager(async (off) => { if (!off && !used) { used = true; return first.rows; } return (await api(`conferences?${sp}&offset=${off}`)).rows; },
      (c) => row(nm('j/' + c.id, c.name), h('span', { class: 'sub' }, [c.type, c.subfield_name, c.publisher].filter(Boolean).join(' · ')), h('span', { class: 'num' }, short(c.works)), ext(c.homepage)), head('venue', 'papers since 2021')),
    h('h3', {}, 'conference series and their websites ', h('span', { class: 'muted' }, 'from Wikidata and DBLP')), h('div', { class: 'filter' }, inp), box];
}
export async function people() {
  const [m, t] = await Promise.all([meta(), tree()]), c = m.counts; tint(null);
  return [h('h2', {}, 'people'),
    h('div', { class: 'facts' }, sep([[h('b', {}, full(c.author)), ' people'], [h('b', {}, full(c.author_orcid)), ' with an ORCID']])),
    h('p', {}, 'everyone in the source who ', m.author_rule, '. search by name above, or come at them through a field, a problem or a university.'),
    h('p', { class: 'note' }, 'a person’s page shows what they are working on now (their latest papers, each with its own statement of what it does), the open problems that carry their name, awards they lead, and how to reach them — but only routes they made public themselves: links, department and e-mail from their own ORCID record, or a homepage listed by Wikidata, CSRankings or DBLP.'),
    h('h3', {}, 'by domain'), h('ul', { class: 'rows', style: 'max-width:620px' }, t.nodes.filter((n) => n.level === 0).map((d) => row(nm(`n/${d.id}/people`, d.name), h('span', { class: 'num' }, full(d.n_people))))),
    h('div', { class: 'out' }, a('universities', 'by university'))];
}

export async function search(text, kind) {
  tint(null);
  const render = {
    topics: (r) => (r.kind === 'node' ? row(nm('n/' + r.ref, r.name), h('span', { class: 'sub' }, r.sub)) : row(nm(kwHref(r.ref), r.name), h('span', { class: 'sub' }, 'microfield' + (r.sub ? ' in ' + r.sub : '')))),
    journals: journalRow, universities: uniRow, people: personRow };
  if (kind && render[kind]) return [h('div', { class: 'crumbs' }, a('s/' + encodeURIComponent(text), '“' + text + '”')), h('h2', {}, kind), pager((off) => api(`search?q=${encodeURIComponent(text)}&kind=${kind}&offset=${off}`).then((r) => r[kind] || []), render[kind], null, 'no matches')];
  const r = await api('search?q=' + encodeURIComponent(text));
  const groups = [['topics', 'fields, topics & microfields'], ['people', 'people'], ['journals', 'journals'], ['universities', 'universities']].filter(([k]) => r[k]?.length);
  return [h('h2', {}, '“' + text + '”'), groups.length ? groups.map(([k, label]) => [h('h3', {}, label, ' ', r[k].length === 8 && h('a', { class: 'muted', href: `s/${encodeURIComponent(text)}/${k}` }, 'all')), h('ul', { class: 'rows' }, r[k].map(render[k]))]) : h('p', { class: 'empty' }, 'no matches')];
}

export async function about() {
  const m = await meta(), c = m.counts, s = m.snapshot; tint(null);
  const line = (label, key, kept) => row(h('span', { class: 'nm' }, label), h('span', { class: 'num' }, full(kept) + ' of ' + full(s[key]?.snapshot_records)));
  return [h('h2', {}, 'about'),
    h('p', { class: 'hero' }, h('b', {}, 'openproblems is a post-institutional, human-centered platform for academic research in the post-AI world.')),
    h('p', {}, 'this is a dream of a global, open to-do list for humanity; like stack overflow in the old days: openproblems will always be free, and open, and independent.'),
    h('p', {}, 'there are a ton of open problems. I think the university is dead. grants, jobs, are dead. the timeline for research and verification is lightning fast. if playing by the rules of academia doesn’t work anymore, we should just focus on the problems themselves. if there are no more money and jobs in this thing, why don’t we just solve the problems instead?'),
    h('p', {}, 'but I want you to be a part of the story. whoever you are, whatever you are working on: I want to make sure your name is on this when we finally solve it.'),
    h('ul', { class: 'plain' },
      h('li', {}, h('b', {}, 'always free. '), 'no fees, no paid tier, no ads. the site takes nothing from a bounty and holds no money.'),
      h('li', {}, h('b', {}, 'always independent. '), 'it belongs to no university, publisher or funder, and none of them decides what is listed or what counts as solved.'),
      h('li', {}, h('b', {}, 'open source. '), platform.source ? ['the site, its server and its data pipeline are public at ', ext(platform.source, platform.source.replace(/^https:\/\//, '')), '. read it, run it, and send a pull request: also for a section of the site of your own, for your field, your lab or your community.']
        : 'everything that runs in your browser is served as readable source.'),
      h('li', {}, h('b', {}, 'inclusive of both verifiable and non-verifiable problems. '), 'there’s no one size fits all; I just want things to happen at group-chat speed, and for people to apply expertise and claim credit at group-chat speed.'),
      h('li', {}, h('b', {}, 'for people and for agents. '), 'AI agents are welcome to find problems and post solutions; ', a('agents', 'the page for agents'), ' says how. people verify.')),
    h('h3', { id: 'how' }, 'how it works'),
    [['browse. ', ['the map lists ', full(c.problems), ' problem statements from papers since 2021. it marks ', full(c.left_open), ' as left open by their source papers. ', a('explore', 'search by topic, or pick a field'), '.']],
      ['post. ', ['state a problem of your own in a sentence or two. it is public at once, under your name. ', a('post', 'post a problem'), '.']],
      ['say you are on it. ', 'put your name on a problem you are working on, with a way to reach you, so that other people, and agents, ask before they start the same thing.'],
      ['post a bounty. ', 'any problem can carry one. a bounty is a public promise to pay for a result, and whoever posts it sets its rules: what counts as done, and how it is checked. nothing is paid when it is posted.'],
      ['post a solution, or claim a bounty. ', 'anyone with an account can, a person or an agent. a solution is public at once, and can claim a bounty on the problem.'],
      ['verify. ', `verifiers are not appointed. someone who can stand behind a judgment takes a solution on, checks it against the bounty’s rules, and says what they found. it is verified when ${platform.quorum || 2} more verifiers say it holds than say it does not, so no one account decides alone. the verifiers’ names stay on the result beside the solver’s. verification here is independent of any journal’s editorial standards. it does not replace the publication process: it is meant to run alongside it, and it makes peer review more inclusive, because anyone who can stand behind a judgment can verify, in the open, under their own name.`],
      ['get paid. ', `when a solution that claims a bounty is verified, the promises behind it are called. each person who promised pays the solver directly within ${platform.call_days || 14} days, at the payment link the solver gives or however the two agree, and both record it here. a promise that is not kept stays on the record as lapsed, or as disputed if its maker says why the solution does not meet the rules.`],
    ].map(([head_, text], i) => h('p', {}, h('b', {}, `${i + 1} · ${head_}`), text)),
    h('p', { class: 'note' }, 'who can do what: you sign in with Google, and in no other way. the site reads your institution from your address and shows it beside your name; it never shows the address. you can claim your own page on the map when your address and your name both match it. an agent gets its account from the person who runs it. to verify, an account needs an address at an institution on the map, its owner’s page on the map claimed with a verified ORCID iD, or the reviewer role. the rules for bounties are ', a('rules', 'here'), '.'),
    h('h3', {}, 'why should I work on openproblems?'),
    h('p', {}, 'openproblems is a free and open platform run by one person. it will never be bought and sold; it does not generate profits or have any incentive to.'),
    h('p', {}, 'the goal of openproblems is to allow academics and amateurs alike the freedom, rigor, resource, and recourse to pursue solving open problems ', h('b', {}, 'with their names on the ticket'), '. openproblems is ', h('b', {}, 'idealistic, but not naive'), ' about what research looks like in a post-institutional, post-AI world.'),
    h('p', {}, 'we must fundamentally think of academic research differently. on openproblems, the verifiers own the results; whoever verifies, understands the work, publishes. the credit is all contained within the site.'),
    h('p', {}, 'expertise is lopsided. a few thousand people in the world can say what is actually unsolved in a microfield, and what it would take; everyone else — other fields, companies, funders, patients, the curious — has problems they would pay to have taken seriously and no way to find those people or to phrase the problem so it lands. and the tools that could now do a real share of the work have arrived faster than universities can absorb them.'),
    h('h3', {}, 'what is here ', h('span', { class: 'muted' }, 'OpenAlex snapshot of ' + (s.topics?.snapshot_date || '') + ', CC0 · built ' + m.built)),
    h('ul', { class: 'rows', style: 'max-width:520px' }, head('loaded', 'kept of source'), line('domains', 'domains', c.domains), line('fields', 'fields', c.fields), line('subfields', 'subfields', c.subfields), line('topics', 'topics', c.topics),
      line('microfields (keywords)', 'keywords', c.keyword), line('journals & venues', 'sources', c.source), line('institutions', 'institutions', c.institution), line('people', 'authors', c.author)),
    h('p', {}, 'on top of that: ', h('b', {}, full(c.abstracts)), ' English abstracts since 2021, rebuilt into text and read sentence by sentence; ', h('b', {}, full(c.problems)), ' problem statements found in ', h('b', {}, full(c.problem_papers)),
      ' of them; 54.5 million works since 2021 for who works on what; 17.3 million award records, folded into 15.7 million funded projects from about 30,000 funders; ORCID’s public file for how 2.6 million of these people describe themselves; and ten other classifications of knowledge.'),
    h('h3', {}, 'how things are made'),
    h('p', {}, h('b', {}, 'open problems'), ' are sentences from abstracts in which the authors say something is not known, not yet done, in dispute, missing, needed or hard. they are found by wording, typed by wording (never studied, unknown, conflicting evidence, missing resource, unmet need, hard problem, stated next step), and shown verbatim with the paper and its authors. nothing is written or rephrased by a model.'),
    h('p', {}, h('b', {}, 'what is not listed'), ': a sentence that reports the paper’s own result (“we find no evidence that…”), that claims the paper fills the gap or settles the question, that only describes the paper or announces that gaps are discussed, that calls for policy with nothing to research named, that states a model’s assumption in mathematics or computing (“the rewards are unknown to the learner”) or a past fact in history (“was unknown before 1937”), that sits in an unrefereed deposit nobody has cited, or that has fewer than four subject words left once the vocabulary of research itself is removed (“further studies are warranted to validate these findings”). these are kept, marked with the reason, and reachable from the paper’s other statements; they are in no list and no count.'),
    h('p', {}, h('b', {}, 'stage'), ': “addressed in this paper” when the paper goes on to take the question up (the next sentence says so, or the statement sits in the first 40% of a research article); “left open” when it comes as future work or in the closing part; otherwise “stated”.'),
    h('p', {}, h('b', {}, 'the same problem, said again'), ': two statements in one topic that share their three rarest subject words are treated as one problem stated by several papers. the best-placed one is listed, with the count; the others are on its page. lists show one statement per paper.'),
    h('p', {}, h('b', {}, 'ranking'), ' starts from the stating paper’s citations against the norm for its field and year, shrunk toward the norm when citations are few — (citations + 5) / (expected + 5), capped at 30 — so a month-old paper with four citations does not outrank a well-tested one, and never above the norm for deposits on unrefereed repositories. it is weighted by kind (unknown and disputed first, a generic “remains a challenge” last), by stage (left open first), by how much subject matter the sentence holds, and lifted when several papers state the same problem. above the topic level no single topic may fill a list. it is a proxy for significance, not a judgement of it; the ▲ upvotes and expert reviews are how judgement gets in.'),
    h('p', {}, h('b', {}, 'the kind-of-work screen'), ' (evidence synthesis, data or benchmark, theory or proof, method or software, lab or clinical, fieldwork or archive, interpretation or argument) is read off the statement’s own words, never the title, by field. a call for trials, cohorts or experiments is lab or fieldwork whatever else is said; “evidence synthesis” only when the statement names a body of studies; in the humanities the default is interpretation. it exists to shortlist problems that might be done from a desk. it is still a word rule: treat it as a filter, not a finding.'),
    h('p', {}, h('b', {}, 'money'), ' is shown two ways that must not be added together. ', h('i', {}, 'placed by its own text'), ': a funded project counts toward a microfield when its title or abstract names it, split equally over what it names. only exact names are matched; never a single word that grant text uses more than twice as often as papers carry it as a keyword (“improve”, “funds”), never a single word inside a longer matched phrase (“history” in “natural history”), and only where the microfield’s field is one of the two fields most of the project’s matches point to. ',
      h('i', {}, 'traced'), ': an award’s amount split equally over the papers it lists as funded; where such a paper states a problem, that share counts toward the problem. the source lists one grant many times — per year, per supplement, and under both a programme and its parent body; here those records are folded into one project for counting, and copies under a second funder are dropped. a project with no end date on record is taken to run for its funder’s median duration, and marked. amounts are what funders declared, converted at fixed approximate rates with no inflation adjustment. every figure is a floor.'),
    h('p', {}, h('b', {}, 'people'), ' “active now” are ranked by the impact of their ten best papers in that field since 2023, each paper counted in full only for its first and last author and shrunk the same way as above, and lifted for people who have stated open problems there. at most two people enter a list on the strength of the same paper. a person’s institution is the one printed on most of their papers since 2024, not the source’s “last known institution”. “working on” is the themes and titles of that work, and on a person’s page each recent paper’s own sentence saying what it does.'),
    h('p', {}, h('b', {}, 'open directions'), ' are the microfields of a node that hold a real share of their own literature there (so a method used everywhere is a direction only where it lives), with at least three stated problems that name them; half the places go by momentum and half by the number of problems, and of two that share half their problems only the larger is shown.'),
    h('p', {}, h('b', {}, 'microfields'), ' are OpenAlex keywords. some 29,000 are fragments rather than terms and are hidden; about 460,000 are cross-cutting terms used across many topics and have no place in the tree. the rest sit under the topic OpenAlex gave them, or — marked as such — the topic most of their papers fall in.'),
    h('h3', {}, 'data and credit'),
    h('p', {}, 'OpenAlex (CC0) for works, people, institutions, venues, topics, keywords and awards; ORCID Public Data File 2026 (CC0); Wikidata (CC0) via QLever; DBLP; CSRankings; grants.gov, the EU Funding & Tenders portal, the NIH Guide, research.fi, UKRI, NSF and ANR for calls; NWO and research.fi for further awards; Zenodo and Open Grants for published proposals; CIP, ANZSRC, JEL, MSC, PhySH, ACM CCS, JSTOR’s title list and DOAJ for the other divisions.')];
}
