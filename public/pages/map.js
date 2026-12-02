// the map: home, a node of the tree with its sections, a microfield, a single open problem, a person, and the explorer
import { h, api, post, a, nm, ext, full, short, usd, times, country, when, LEVEL, CHILD, growth, sep, row, head, empty, tag, voteBtn, problemCard, askCard, copyBox, math, paperLine, journalRow, uniRow, activeRow, awardRow, callRow,
  yearBars, pager, lazy, tabs, crumbBar, tint, kv, select, query, setQuery, kwHref, peopleLine, session, resultLine, money, go, platform, BOUNTY_KIND, BOUNTY_NOTE, tick, payeeEditor, PAYEE_NOTE, signInToView, none } from '../ui.js';
import { aboutBlock, reviewBlock, signInFirst, form, field } from './social.js';
import { workForms } from './forms.js';
import { problemWork, problemButtons } from './onproblem.js';

let META, TREE;
const fieldOf = (crumbs) => (crumbs || []).find((c) => c.level === 1)?.id.slice(1) || '';      // the field a page sits in, for the form that submits a problem
export const meta = async () => (META ||= await api('meta'));
export const tree = async () => (TREE ||= await api('tree'));
const KINDS = ['never studied', 'unknown', 'conflicting evidence', 'missing resource', 'unmet need', 'hard problem', 'next step'];
const WTS = ['evidence synthesis', 'data or benchmark', 'theory or proof', 'method or software', 'lab or clinical', 'fieldwork or archive', 'interpretation or argument'];
const WHY = { finding: 'not listed: it reports the paper’s own result', 'own claim': 'not listed: the paper says it fills this itself', announces: 'not listed: it describes the paper, not a problem', policy: 'not listed: a call for policy or practice, with nothing to research named', generic: 'not listed: too general to act on', assumption: 'not listed: a modelling assumption, not an open question', unrefereed: 'not listed: an unrefereed deposit with no citations' };
const STAGES = ['left open', 'addressed in this paper', 'stated'];
const nodeRow = (n, max) => row(h('span', { class: 'bar', style: `width:${Math.max(0.5, (100 * n.n_prob) / (max || 1)).toFixed(1)}%` }), nm('n/' + n.id, n.name),
  h('span', { class: 'sub' }, n.level < 3 ? `${full(n.children)} ${CHILD[n.level]}` : `${full(n.n_keywords)} microfields`),
  h('span', { class: 'num', title: 'open problems stated in papers since 2021' }, short(n.n_prob)), h('span', { class: 'num w', title: 'declared amount of awards running now whose text places them here' }, usd(n.usd_active)));

export async function home() {
  const t = await tree(), domains = t.nodes.filter((n) => n.level === 0).sort((x, y) => x.id.localeCompare(y.id)), u = session.user;
  tint(null);
  return [
    h('p', { class: 'hero' }, h('b', {}, 'openproblems is a post-institutional, human-centered platform for academic research in the post-AI world.')),
    h('p', { class: 'hero' }, 'this is a global, open to-do list for humanity. openproblems will always be free, and open, and independent.'),
    h('p', { class: 'hero' }, 'come explore open problems in every field of research. find one, post one, put a bounty on one, solve one.'),
    h('div', { class: 'out' }, h('a', { class: 'btn-y', href: 'explore' }, 'browse open problems →'), h('a', { class: 'btn-y plain', href: 'about' }, 'how it works →'), h('a', { class: 'btn-y plain', href: 'post' }, 'post a problem')),
    u ? h('p', {}, a('account', 'my problems'), ' · ', a('account', 'my bounties'), ' · ', a('account', 'my solutions'), h('span', { class: 'muted' }, ' · signed in as ' + u.name))
      : h('p', { class: 'signup' }, h('a', { class: 'btn-y big', href: 'account' }, 'sign up')),
    h('div', { class: 'm' }, 'running an AI agent? paste this into it. ', a('work/agent-queue', 'where it can start →'), ' · ', a('live', 'what agents are doing →')),
    copyBox(`Read ${location.origin}/join.txt and follow it.`),
    // the fields of each domain as rows, each with a bar in its domain's colour as long as its share of the open problems
    h('div', { class: 'domains' }, domains.map((d) => {
      const fields = t.nodes.filter((n) => n.parent === d.id).sort((x, y) => y.n_prob - x.n_prob), max = fields[0]?.n_prob;
      return h('section', { class: 'domain ' + d.id }, h('h3', {}, h('span', { class: 'swatch' }), a('n/' + d.id, d.name), ' ', h('span', { class: 'muted' }, `${short(d.n_prob)} problems · ${usd(d.usd_active)} running`)),
        h('ul', { class: 'rows' }, head('field', 'problems · running awards'), fields.map((f) => nodeRow(f, max))));
    })),
  ];
}

// ---- sections of a node ----
const themeBlock = (d) => {
  const people = []; for (const p of d.problems || []) for (const x of p.people || []) if (!people.some((y) => y.id === x.id)) people.push(x);
  return h('section', { class: 'odir' },
    h('h3', {}, a(kwHref(d.slug), d.name), ' ', voteBtn('keyword:' + d.slug, d.v)),
    d.description && h('p', {}, d.description),
    h('div', { class: 'facts' }, sep([`${full((d.w21 || 0) + (d.w22 || 0))} papers in 2021–22 → ${full((d.w24 || 0) + (d.w25 || 0))} in 2024–25`, d.fwci ? `cited ${times(d.fwci)} the norm` : null,
      [h('b', {}, full(d.n_prob)), ' open problems here'], d.usd_active > 0 ? [h('b', {}, usd(d.usd_active)), ` in ${full(d.awards_active)} running awards`] : d.usd_desc > 0 ? [h('b', {}, usd(d.usd_desc)), ' declared, none running'] : 'no award names it',
      d.median_award ? `typical award ${usd(d.median_award)}` + (d.median_months ? ` over ${Math.round(d.median_months)} months` : '') : null])),
    peopleLine(people, people.length + 1, 'on these problems: '),
    (d.problems || []).map((p) => problemCard({ ...p, people: null })), d.n_prob > (d.problems || []).length ? h('div', { class: 'm' }, a(kwHref(d.slug), `all ${full(d.n_prob_all || d.n_prob)} problems in ${d.name} →`)) : null);
};
const dirRow = (d) => row(nm(kwHref(d.slug), d.name), h('span', { class: 'sub' }, sep([`${full(d.w21)} papers in 2021 → ${full(d.w25)} in 2025`, d.fwci ? `cited ${times(d.fwci)} the norm` : null, d.n_prob ? `${full(d.n_prob)} problems` : null]).join('')),
  h('span', { class: 'num w', title: d.specific === false ? 'a term too general to match in grant text: no money figure' : 'running awards that name it' }, d.specific === false ? '—' : usd(d.usd_active)), h('span', { class: 'num', title: 'papers in 2024–25 against 2021–22' }, growth(d)), voteBtn('keyword:' + d.slug, d.v));

function problemsTab(n) {
  const sp = query(), s = n.stat || {}, topic = n.level === 3, f = { kind: sp.get('kind') || '', stage: sp.get('stage') || '', wt: sp.get('wt') || '', desk: sp.get('desk') === '1', funded: sp.get('funded') === '1' };
  const filtered = Object.values(f).some(Boolean), qs = ['kind', 'stage', 'wt'].filter((k) => f[k]).map((k) => `${k}=${encodeURIComponent(f[k])}`).concat(f.desk ? ['desk=1'] : [], f.funded ? ['funded=1'] : []).join('&');
  const pass = (p) => (!f.kind || p.kind === f.kind) && (!f.stage || p.stage === f.stage) && (!f.wt || p.wt === f.wt) && (!f.desk || p.desk) && (!f.funded || p.usd > 0);
  const card = (p, o) => (p.ask ? askCard(p) : problemCard(p, o)); let seen = 0;        // seen: how many of the map's own rows have come so far
  const chip = (k, label, count) => {
    const active = f.kind === k, next = new URLSearchParams(sp);
    if (active) next.delete('kind'); else next.set('kind', k);
    const search = next.toString();
    return h('a', { class: 'chip' + (active ? ' on' : ''), href: `n/${n.id}/problems` + (search ? '?' + search : '') }, label, ' ', h('span', { class: 'num' }, short(count)));
  };
  return h('div', {},
    h('p', { class: 'note' }, full(s.n_prob), ' statements in ', full(s.papers), ' papers since 2021 saying something is not known, not done, in dispute, missing, needed or hard — in the authors’ words', s.reps ? [', ', h('b', {}, full(s.reps)), ' distinct problems once repeats are folded'] : null, '. ',
      h('b', {}, full(s.left_open)), ' are left open by the paper; ', h('b', {}, full(s.desk)), ' pass the screen for work that needs no lab, clinic, archive or fieldwork; ', h('b', {}, full(s.funded)), ' are on papers with traced funding.'),
    h('div', { class: 'chips' }, chip('never studied', 'never studied', s.k_never), chip('unknown', 'unknown', s.k_unknown), chip('conflicting evidence', 'conflicting evidence', s.k_conflict), chip('missing resource', 'missing resource', s.k_resource),
      chip('unmet need', 'unmet need', s.k_need), chip('hard problem', 'hard problem', s.k_hard), chip('next step', 'stated next step', s.k_next)),
    h('div', { class: 'filter' }, select(STAGES, f.stage, (v) => setQuery('stage', v), 'any stage'), select(WTS, f.wt, (v) => setQuery('wt', v), 'any kind of work'),
      h('label', {}, h('input', { type: 'checkbox', checked: f.desk, onchange: (e) => setQuery('desk', e.target.checked ? '1' : '') }), ' no lab or fieldwork'),
      h('label', {}, h('input', { type: 'checkbox', checked: f.funded, onchange: (e) => setQuery('funded', e.target.checked ? '1' : '') }), ' with traced funding'),
      filtered ? a(`n/${n.id}/problems`, 'clear') : null),
    // one list: the problems with an open bounty come first, then the ones people posted themselves, then the map's own
    topic ? pager((off) => api(`node/${n.id}/s/problems?${qs}&offset=${seen}`).then((r) => { seen += r.rows.length; const all = [...(off ? [] : r.lead || []), ...r.rows]; all.wall = (r.lead?.wall || 0) + (r.rows.wall || 0); return all; }), card, null, 'no problem matches', false)
      : lazy(api(`node/${n.id}/s/problems`), (r) => { const lead = (r.lead || []).filter((p) => (p.ask ? !filtered : pass(p))), rows = (r.rows || []).filter(pass);
        return [filtered ? h('p', { class: 'note' }, `${rows.length} of the leading ${r.rows.length} match. open a topic for its full list.`) : null, lead.length + rows.length ? [...lead, ...rows].map((p) => card(p, { topic: true })) : empty('none of the leading problems match')]; }));
}
function fundingTab(n) {
  const s = n.stat || {};
  return lazy(api(`node/${n.id}/s/funding`), (r) => [
    h('p', { class: 'note' }, 'awards are placed here by their own words: the title and abstract name a microfield of this ', LEVEL[n.level], ', or the registry filed it here. an award naming several places is split between them. amounts are what funders declared, in US dollars at fixed rates.'),
    h('div', { class: 'facts' }, sep([[h('b', {}, usd(s.usd_desc)), ` declared across ${full(s.awards_desc)} awards`], [h('b', {}, usd(s.usd_active)), ` in ${full(s.awards_active)} running now`],
      s.median_award ? ['typical award ', h('b', {}, usd(s.median_award)), s.median_months ? ` over ${Math.round(s.median_months)} months` : '', s.p90_award ? `, one in ten above ${usd(s.p90_award)}` : ''] : null,
      [h('b', {}, usd(s.usd_traced)), ' traced to its papers since 2021, ', h('b', {}, usd(s.usd_traced_p)), ' of it to papers stating an open problem']])),
    yearBars(r.by_year, r.n_by_year) ? [h('h3', {}, 'declared by start year'), yearBars(r.by_year, r.n_by_year)] : null,
    r.funders?.length ? [h('h3', {}, 'who funds it'), h('ul', { class: 'rows' }, head('funder', 'declared · awards · running'), r.funders.map((f) => row(nm('funder/' + f.id, f.name), h('span', { class: 'num' }, `${usd(f.usd)} · ${full(f.awards)} · ${full(f.active)}`))))] : null,
    Object.keys(r.types || {}).length ? h('p', { class: 'note' }, 'by kind of award: ', Object.entries(r.types).sort((x, y) => y[1] - x[1]).map(([k, v]) => `${k.replaceAll('_', ' ')} ${full(v)}`).join(' · ')) : null,
    h('h3', {}, 'open calls ', h('span', { class: 'muted' }, 'whose titles name a microfield here')), r.calls?.length ? h('ul', { class: 'rows' }, r.calls.map(callRow)) : empty('no open call names anything here; see grants for all calls'),
    h('h3', {}, 'awards ', h('span', { class: 'muted' }, 'running first, then the largest share')), r.awards?.length ? r.awards.map((w) => awardRow(w)) : empty('no award on record here'),
  ]);
}
const confTab = (n) => lazy(api(`node/${n.id}/s/conferences`), (r) => [
  h('h3', {}, 'what is being presented ', h('span', { class: 'muted' }, 'themes of conference papers')), r.said?.length ? h('ul', { class: 'rows' }, head('theme', '2025–26 papers · 2023–24'), r.said.map((k) => row(nm(kwHref(k.slug), k.name), h('span', { class: 'num' }, `${full(k.n)} · ${full(k.prev)}`)))) : empty('no conference papers on record here'),
  r.papers?.length ? [h('h3', {}, 'papers that landed ', h('span', { class: 'muted' }, 'since 2024, by citations against the norm')), r.papers.map((g) => h('div', { class: 'prop' }, paperLine(g)))] : null,
  r.venues?.length ? [h('h3', {}, 'where'), h('ul', { class: 'rows' }, r.venues.map((c) => row(nm('j/' + c.id, c.name), h('span', { class: 'sub' }, c.type), h('span', { class: 'num' }, short(c.n)), ext(c.homepage))))] : null]);

export async function node(id, tab) {
  const n = await api('node/' + id), s = n.stat || {}, topic = n.level === 3;
  tint(n.crumbs);
  const max = Math.max(1, ...n.children.map((c) => c.n_prob));
  const defs = [
    topic ? null : { id: 'in', label: CHILD[n.level], count: n.children.length, draw: () => h('ul', { class: 'rows' }, head(CHILD[n.level].slice(0, -1), 'problems · running awards'), [...n.children].sort((x, y) => y.n_prob - x.n_prob).map((c) => nodeRow(c, max))) },
    { id: 'open', label: 'open directions', draw: () => lazy(api(`node/${id}/s/open`), (r) => [
      h('p', { class: 'note' }, 'the larger directions of this ', LEVEL[n.level], ': its fastest-moving themes, each with the open problems stated on its papers, the people on those papers, and the awards that name it. taken from papers and award records; nothing here is written by a model.'),
      r.themes?.length ? r.themes.map(themeBlock) : empty('not enough stated problems here to group')]) },
    { id: 'problems', label: 'problems', count: s.n_prob, draw: () => problemsTab(n) },
    { id: 'funding', label: 'funding', draw: () => fundingTab(n) },
    { id: 'people', label: 'people', count: n.n_people, draw: () => lazy(api(`node/${id}/s/people`), (r) => [
      h('p', { class: 'note' }, 'active now: ranked by the field-normalised impact of their ten best papers here since 2023, so volume alone does not win. with what they work on, how many open problems here carry their name, and whether they list a way to be reached.'),
      r.rows?.length ? r.rows.map(activeRow) : empty('no one ranked here yet')]) },
    { id: 'conferences', label: 'conferences', draw: () => confTab(n) },
    { id: 'journals', label: 'journals', draw: () => lazy(api(`node/${id}/s/journals`), (r) => (r.rows?.length ? h('ul', { class: 'rows' }, head('journal or venue', topic ? 'works on this topic' : 'h-index'), r.rows.map(journalRow)) : empty('none'))) },
    { id: 'universities', label: 'universities', draw: () => lazy(api(`node/${id}/s/universities`), (r) => (r.rows?.length ? h('ul', { class: 'rows' }, head('institution', 'works here'), r.rows.map(uniRow)) : empty('none'))) },
    { id: 'momentum', label: 'momentum', draw: () => lazy(api(`node/${id}/s/momentum`), (r) => [
      h('p', { class: 'note' }, 'every theme on this ', LEVEL[n.level], '’s papers since 2021, ranked by volume in 2024–25 × growth over 2021–22 × citations against the norm. it measures where attention is going, not what ought to matter; push ▲ what does.'),
      r.rows?.length ? h('ul', { class: 'rows' }, head('theme', 'running awards · growth'), r.rows.map(dirRow)) : empty('not enough recent work to rank')]) },
  ].filter(Boolean);
  return [
    crumbBar(n.crumbs.slice(0, -1), LEVEL[n.level]),
    h('h2', {}, n.name),
    n.description && h('p', {}, n.description),
    h('div', { class: 'facts' }, sep([[h('b', {}, full(s.n_prob)), ' open problems stated'], [h('b', {}, full(s.left_open)), ' left open'], [h('b', {}, full(s.desk)), ' need no lab or fieldwork'],
      [h('b', {}, usd(s.usd_active)), ` in ${full(s.awards_active)} running awards`], [h('b', {}, full(n.n_people)), ' people'], [h('b', {}, full(n.n_keywords)), ' microfields'], [h('b', {}, full(n.works)), ' works']])),
    h('div', { class: 'out' }, a('explore?node=' + id, 'explore its microfields →'), ext(n.wikipedia, 'wikipedia ↗'), topic && ext('https://openalex.org/' + id.toUpperCase(), 'openalex ↗')),
    ...tabs(defs, tab || (topic ? 'open' : 'in'), (t) => `n/${id}/${t}`),
    h('p', {}, a('work/problems' + (fieldOf(n.crumbs) ? '?field=' + fieldOf(n.crumbs) : '') + '#open', 'submit a problem you want solved here →'), h('span', { class: 'muted' }, ' in your own words, under your name: others can upvote it, put money on it, or take it on')),
    aboutBlock(n.about, ['offer', 'direction', 'correction'], 'work you can take on in this ' + LEVEL[n.level] + ', or where it should go'),
  ];
}

export async function keyword(slug) {
  const k = await api('kw/' + encodeURIComponent(slug));
  tint(k.crumbs);
  const sp = query(), fk = sp.get('kind') || '', probs = Object.assign((k.problems || []).filter((p) => !fk || p.kind === fk), { wall: k.problems?.wall || 0 }), kinds = [...new Set((k.problems || []).map((p) => p.kind))];
  return [
    k.crumbs.length ? crumbBar(k.crumbs, 'microfield') : h('div', { class: 'crumbs' }, 'cross-cutting term · used across many topics, so it has no one place in the tree'),
    h('h2', {}, k.name),
    k.description && h('p', {}, k.description),
    h('div', { class: 'facts' }, sep([[h('b', {}, full(k.n_prob || 0)), ' open problems stated'], k.n_open ? [h('b', {}, full(k.n_open)), ' left open'] : null, k.n_desk ? [h('b', {}, full(k.n_desk)), ' need no lab or fieldwork'] : null,
      k.w25 != null ? `${full(k.w21)} papers in 2021 → ${full(k.w25)} in 2025` : null, k.fwci ? `cited ${times(k.fwci)} the norm` : null, k.placed ? 'placed in the tree by where its papers fall' : null])),
    h('div', { class: 'out' }, voteBtn('keyword:' + k.slug, k.about.votes, k.about.mine), ext('https://openalex.org/works?filter=keywords.id:' + encodeURIComponent(k.slug), 'works on openalex ↗'),
      ext('https://scholar.google.com/scholar?q=' + encodeURIComponent('"' + k.name + '"'), 'google scholar ↗'), ext('https://arxiv.org/search/?searchtype=all&query=' + encodeURIComponent('"' + k.name + '"'), 'arxiv ↗')),
    h('h3', {}, 'what it takes ', h('span', { class: 'muted' }, 'from the awards that name it')),
    k.usd_desc > 0 || k.awards_desc ? [
      h('div', { class: 'facts' }, sep([[h('b', {}, usd(k.usd_desc)), ` declared across ${full(k.awards_desc)} awards`], [h('b', {}, usd(k.usd_active)), ` in ${full(k.awards_active)} running now`],
        k.median_award ? ['typical award ', h('b', {}, usd(k.median_award)), k.median_months ? ` over ${Math.round(k.median_months)} months` : ''] : null,
        k.usd_traced > 0 ? [h('b', {}, usd(k.usd_traced)), ' traced to its papers, ', h('b', {}, usd(k.usd_traced_p)), ' to papers stating a problem'] : null])),
      yearBars(k.by_year), k.funders?.length ? h('p', { class: 'note' }, 'mostly from: ', sep(k.funders.map((f) => [a('funder/' + f.id, f.name), ' ', usd(f.usd)]))) : null]
      : empty('no award on record names this microfield in its title or abstract'),
    k.calls?.length ? [h('h3', {}, 'open calls that name it'), h('ul', { class: 'rows' }, k.calls.map(callRow))] : null,
    h('h3', {}, 'open problems ', h('span', { class: 'muted' }, 'stated on papers here, most significant first')),
    kinds.length > 1 ? h('div', { class: 'chips' }, kinds.map((x) => h('a', { class: 'chip' + (fk === x ? ' on' : ''), href: kwHref(k.slug) + (fk === x ? '' : '?kind=' + encodeURIComponent(x)) }, x))) : null,
    probs.length ? [probs.map((p) => problemCard(p)), probs.wall ? signInToView(probs.wall, true) : null] : none(probs, 'no paper here states one in its abstract yet — post the first below'),
    k.questions?.length ? [h('h3', {}, 'research questions ', h('span', { class: 'muted' }, 'as the authors posed them in titles, since 2022')), k.questions.map((g) => h('div', { class: 'prop' }, h('div', { class: 'b' }, math(g.title)), paperLine({ ...g, title: 'paper' })))] : null,
    k.dirs?.length ? [h('h3', {}, 'directions ', h('span', { class: 'muted' }, 'what it is being combined with, by momentum')), h('ul', { class: 'rows' }, head('theme', 'growth'), k.dirs.map((d) => row(nm(kwHref(d.slug), d.name),
      h('span', { class: 'sub' }, `${full(d.w21 + d.w22)} joint papers in 2021–22 → ${full(d.w24 + d.w25)} in 2024–25`), h('span', { class: 'num' }, growth(d)))))] : null,
    k.papers?.length ? [h('h3', {}, 'being worked on now ', h('span', { class: 'muted' }, 'papers and preprints since 2024, with what each says it does')), k.papers.map((g) => h('div', { class: 'prop' }, paperLine(g), g.aim && h('div', { class: 'b' }, math(g.aim))))] : null,
    k.people?.length ? [h('h3', {}, 'who ', h('span', { class: 'muted' }, 'most active here since 2023')), k.people.map(activeRow)] : null,
    k.awards?.length ? [h('h3', {}, 'the awards behind it ', h('span', { class: 'muted' }, 'running first')), k.awards.map((w) => awardRow(w))] : null,
    h('p', {}, a('work/problems' + (fieldOf(k.crumbs) ? '?field=' + fieldOf(k.crumbs) : '') + '#open', 'submit a problem you want solved here →'), h('span', { class: 'muted' }, ' in your own words, under your name: others can upvote it, put money on it, or take it on')),
    aboutBlock(k.about, ['offer', 'direction', 'correction'], 'work you can take on here, or where this should go'),
    k.siblings?.length ? [h('h3', {}, 'neighbouring microfields'), h('p', {}, sep(k.siblings.map((x) => a(kwHref(x.slug), x.name))))] : null,
  ];
}

export async function problem(pid) {
  const p = await api('problem/' + pid), ab = p.about, redraw = () => dispatchEvent(new PopStateEvent('popstate'));
  tint(p.crumbs);
  return [
    crumbBar(p.crumbs, 'open problem'),
    h('h2', { class: 'statement' }, math(p.sentence)),
    problemButtons('q/' + p.pid, ab),
    p.prev && h('p', { class: 'note' }, 'the sentence before: ', math(p.prev), p.prev.length >= 318 ? '…' : ''),
    p.ctx && h('p', { class: 'note' }, 'the abstract goes on: ', math(p.ctx), p.ctx.length >= 318 ? '…' : ''),
    h('div', { class: 'out' }, voteBtn('problem:' + p.pid, ab.votes, ab.mine), tag(p.kind), tag(p.stage, 'k-stage'), p.wt !== 'unspecified' && tag(p.wt), p.desk && tag('needs no lab or fieldwork (screened)'), p.meta && tag(WHY[p.why] || 'not listed'), p.n_same > 1 && tag(`stated in ${full(p.n_same)} papers`)),
    h('h3', {}, 'the paper'),
    h('p', {}, h('a', { href: 'https://openalex.org/W' + p.wid, target: '_blank', rel: 'noopener' }, p.title), ' ', ext('https://scholar.google.com/scholar?q=' + encodeURIComponent(p.title || ''), 'scholar ↗')),
    h('div', { class: 'facts' }, sep([p.source_name, p.year, p.type, [h('b', {}, full(p.cites)), ' citations'], p.fwci && p.cites >= 10 ? `cited ${times(p.fwci)} the norm for its field and year` : null])),
    p.aim && h('p', {}, h('b', {}, 'what it says it does. '), math(p.aim)),
    h('h3', {}, 'who is on it ', h('span', { class: 'muted' }, p.stage === 'addressed in this paper' ? 'the authors go on to address this in the paper' : p.stage === 'left open' ? 'the authors state it and leave it open' : 'the authors of the paper that states it')),
    p.people?.length ? [h('ul', { class: 'rows', style: 'max-width:520px' }, p.people.map((x) => row(x.id ? nm('p/' + x.id, x.name) : h('span', { class: 'nm' }, x.name)))), p.n_authors > p.people.length ? h('div', { class: 'm' }, `and ${p.n_authors - p.people.length} more authors`) : null,
      h('p', { class: 'note' }, 'each person’s page shows how they can be reached, where they have said so publicly.')] : empty('its authors are not among the people on this map'),
    h('h3', {}, 'money'), p.usd > 0 ? h('div', { class: 'facts' }, h('b', {}, usd(p.usd)), ` of declared funding traced to this paper, from ${full(p.awards)} award${p.awards === 1 ? '' : 's'}`, p.funders?.length ? ' · ' + p.funders.join(', ') : '')
      : h('div', { class: 'facts' }, 'no award lists this paper as funded. its themes below show what is being funded around it.'),
    p.kws?.length ? [h('h3', {}, 'themes'), h('p', {}, sep(p.kws.filter((x) => x.specific).map((x) => a(kwHref(x.slug), x.name))))] : null,
    p.same_problem?.length ? [h('h3', {}, 'the same problem, stated by other papers ', h('span', { class: 'muted' }, 'same topic, same three rarest subject words')), p.same_problem.map((x) => h('div', { class: 'prop' }, h('div', { class: 'b' }, a('q/' + x.pid, x.s)), h('div', { class: 'm' }, x.year)))] : null,
    p.same_paper?.length ? [h('h3', {}, 'also stated in this paper'), p.same_paper.map((x) => h('div', { class: 'prop' }, h('div', { class: 'b' }, tag(x.kind), a('q/' + x.pid, x.s))))] : null,

    problemWork({ target: 'problem:' + p.pid, here: 'q/' + p.pid, title: p.sentence.slice(0, 150), ab, redraw, field: fieldOf(p.crumbs), result: p.result }),
    reviewBlock(ab, redraw),
    aboutBlock(ab, ['offer', 'direction', 'correction'], 'what you know about this, or what you could do'),
  ];
}

// "this is my page": allowed only when everything matches, so the page says what was checked and how it came out
function claimBox(p, id, redraw) {
  const c = p.claim_check, mark = (ok, yes, no) => h('li', {}, tag(ok ? 'matches' : 'does not match', ok ? 'k-ok' : 'k-hard'), ' ', ok ? yes : no);
  if (!c) return h('p', { class: 'note' }, a('account', 'sign in with Google'), ' to claim this page if it is yours. it works when your address is at the institution listed here and the name on your Google account is the name on this page.');
  return h('div', {}, h('ul', { class: 'plain' },
      mark(c.address, 'your address is at ' + (c.at || 'this institution'), c.at ? `your address is at ${c.at}; this page is at ${p.inst?.name || 'no institution'}` : 'your address is not at an institution on the map'),
      mark(c.name, 'the name on your Google account', `the name on your Google account${c.as ? ' (' + c.as + ')' : ''} is not “${p.name}”`)),
    c.ok ? h('button', { class: 'go', onclick: () => post(`person/${id}/claim`, {}).then(redraw).catch((e) => alert(e.message)) }, 'this is my page: claim it')
      : h('p', { class: 'note' }, 'a page can be claimed only when both match. if it is yours all the same, ask with the form at the foot of this page.'));
}

export async function person(id) {
  const p = await api('person/' + id), redraw = () => dispatchEvent(new PopStateEvent('popstate'));
  tint(p.crumbs);
  const rKind = select([['correct', 'something on this page is wrong'], ['remove', 'take this page down']], 'correct', () => {}), rText = h('textarea', { maxlength: 2000, placeholder: 'what is wrong, or why the page should come down' }), rContact = h('input', { type: 'email', placeholder: 'an address we can answer at' }), rSaid = h('div', { class: 'msg' });
  const find = 'https://duckduckgo.com/?q=' + encodeURIComponent(`${p.name} ${p.inst ? p.inst.name : ''} homepage`);
  return [
    crumbBar(p.crumbs, 'person'),
    h('h2', {}, p.name),
    h('p', {}, sep([p.role, p.dept, p.inst ? [a('u/' + p.inst.id, p.inst.name), p.inst.country ? ', ' + country(p.inst.country) : '', p.inst_recent ? h('span', { class: 'muted' }, ' (as printed on their papers since 2024)') : null] : p.org])),
    h('div', { class: 'facts' }, sep([p.works != null && [h('b', {}, full(p.works)), ' works'], p.cites != null && [h('b', {}, full(p.cites)), ' citations'], p.h != null && ['h-index ', h('b', {}, full(p.h))], p.last_year ? 'last published ' + p.last_year : null, p.stage,
      p.n_prob ? [h('b', {}, full(p.n_prob)), ' open problems carry their name'] : null, p.n_awards ? [h('b', {}, full(p.n_awards)), ` awards as lead (${full(p.n_active)} running)`] : null])),
    h('h3', {}, 'reach them ', h('span', { class: 'muted' }, 'only what they have made public themselves')),
    h('div', { class: 'out' }, p.homepage ? [ext(p.homepage, 'homepage ↗'), h('span', { class: 'muted' }, 'via ' + p.homepage_src)] : ext(find, 'look for a homepage ↗'),
      p.has_email && h('span', { class: 'muted' }, 'they have made an address public on ' + p.email_src + '; this site does not repeat it'),
      p.orcid && ext('https://orcid.org/' + p.orcid, 'orcid ↗'), p.scholar && ext('https://scholar.google.com/citations?user=' + encodeURIComponent(p.scholar), 'scholar profile ↗'), ext('https://openalex.org/A' + p.id, 'openalex ↗')),
    p.urls?.length ? h('div', { class: 'out' }, p.urls.filter((u) => u[1] !== p.homepage).map((u) => ext(u[1], (u[0] || (() => { try { return new URL(u[1]).hostname; } catch { return 'link'; } })()) + ' ↗'))) : null,
    p.bio || p.self_kws?.length ? [h('h3', {}, 'in their own words ', h('span', { class: 'muted' }, 'from their ORCID record')), p.bio && h('p', { class: 'pre' }, p.bio), p.self_kws?.length ? h('p', {}, p.self_kws.join(' · ')) : null] : null,
    p.recent ? [h('h3', {}, 'working on now ', h('span', { class: 'muted' }, `${full(p.recent.n)} works since 2023, ${full(p.recent.preprints)} of them preprints`)),
      p.recent.kws?.length ? h('p', {}, p.recent.kws.join(' · ')) : null,
      p.recent.latest.map((w) => h('div', { class: 'prop' }, h('div', { class: 'm' }, h('a', { href: 'https://openalex.org/W' + w.wid, target: '_blank', rel: 'noopener' }, math(w.title)), ' · ', sep([w.type, w.year])), w.aim && h('div', { class: 'b' }, math(w.aim))))] : null,
    p.problems?.length ? [h('h3', {}, 'open problems on their papers ', h('span', { class: 'muted' }, `${full(p.n_prob)} in all; the most significant`)), p.problems.map((x) => h('div', { class: 'prop' }, h('div', { class: 'b' }, tag(x.kind), x.stage !== 'stated' && tag(x.stage, 'k-stage'), a('q/' + x.pid, x.s)), h('div', { class: 'm' }, sep([x.title, x.year])))), p.problems.wall ? signInToView(p.problems.wall, true) : null] : p.problems?.wall ? [h('h3', {}, 'open problems on their papers'), signInToView(p.problems.wall, false)] : null,
    p.awards?.length ? [h('h3', {}, 'awards held as lead ', h('span', { class: 'muted' }, `${full(p.n_awards)} on record${p.award_usd > 0 ? ', ' + usd(p.award_usd) + ' declared' : ''} · matched by name and institution where the award has no ORCID`)), p.awards.map((w) => awardRow(w))] : null,
    p.topics?.length ? [h('h3', {}, 'topics ', h('span', { class: 'muted' }, 'by works')), h('ul', { class: 'rows', style: 'max-width:620px' }, p.topics.map((t) => row(nm('n/' + t.id, t.name), h('span', { class: 'num' }, full(t.n)))))] : null,
    h('h3', {}, 'is this you?'),
    p.mine ? h('p', {}, tag('your page', 'k-ok'), p.claimed?.how === 'address' ? 'claimed with your institutional address and your name.' : 'claimed with the ORCID iD you verified.', ' when you review a problem from one of your own papers, the review is marked as the author’s.')
      : p.claimed ? h('p', {}, 'claimed by its owner, ', a('work/member/' + p.claimed.uid, 'who has an account here'), p.claimed.how === 'address' ? ', shown by an address at this institution and a matching name.' : ', shown by a verified ORCID iD.')
        : claimBox(p, id, redraw),
    h('details', {}, h('summary', {}, 'ask for this page to be corrected or taken down'), h('p', { class: 'note' }, 'the page was built from public records of research. a person reads each request. a page taken down stays down when the map is rebuilt. ', a('privacy', 'the privacy notice'), '.'),
      form([rKind, rText, session.user ? null : rContact], 'send', () => post(`person/${id}/request`, { kind: rKind.value, text: rText.value, contact: rContact.value }), () => { rSaid.textContent = 'recorded. a person will read it.'; }), rSaid),
    aboutBlock(p.about, ['homepage', 'correction'], p.homepage ? 'something wrong?' : 'know their homepage? add it'),
  ];
}

// the funder's workbench: every microfield with stated problems, sortable by what matters to someone deciding where money should go
export async function explore() {
  const sp = query(), t = await tree(); tint(null);
  const nodeId = sp.get('node') || '', sort = sp.get('sort') || 'neglect';
  const SORTS = [['neglect', 'most problems per dollar running'], ['problems', 'most open problems'], ['open', 'most left open'], ['desk', 'most that need no lab'], ['growth', 'fastest growing'], ['running', 'most money running'], ['described', 'most money declared'], ['traced', 'most money traced'], ['impact', 'most cited against the norm']];
  const check = (k, label) => h('label', {}, h('input', { type: 'checkbox', checked: sp.get(k) === '1', onchange: (e) => setQuery(k, e.target.checked ? '1' : '') }), ' ' + label);
  const total = h('b', {}, '…'), q = h('input', { type: 'search', placeholder: 'containing…', value: sp.get('q') || '', onchange: (e) => setQuery('q', e.target.value) });
  const here = nodeId && (await api('node/' + nodeId).catch(() => null));
  const found = h('div', {}), big = h('input', { class: 'bigsearch', type: 'search', placeholder: 'search open problems: a topic, a method, a disease, a question…', autofocus: true });
  let timer, turn = 0;
  big.oninput = () => { clearTimeout(timer); const v = big.value.trim(), mine = ++turn; if (v.length < 2) { found.replaceChildren(); return; }
    timer = setTimeout(async () => { const r = await api('search?q=' + encodeURIComponent(v) + '&kind=topics').catch(() => ({})); if (mine !== turn) return;
      found.replaceChildren((r.topics || []).length ? h('ul', { class: 'rows', style: 'max-width:760px' }, r.topics.slice(0, 12).map((x) => row(nm(x.kind === 'node' ? 'n/' + x.ref : kwHref(x.ref), x.name), h('span', { class: 'sub' }, x.sub || 'microfield')))) : h('p', { class: 'muted' }, 'no topic by that name. try fewer words, or post it as a new problem.')); }, 120); };
  return [h('h2', {}, 'explore open problems' + (here ? ' in ' + here.name : '')),
    h('form', { onsubmit: (e) => { e.preventDefault(); if (big.value.trim()) go('s/' + encodeURIComponent(big.value.trim())); } }, big),
    h('div', { class: 'out' }, h('button', { class: 'btn-y', type: 'button', onclick: () => big.focus() }, 'search for a problem'), h('a', { class: 'btn-y', href: 'post' }, 'post a new problem')),
    found,
    h('p', { class: 'note' }, 'or pick a field. each microfield opens its open problems; every problem has a bounty button, a place for solutions, and the names of who is working on it.'),
    h('div', { class: 'filter' }, select(t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name)).map((f) => [f.id, f.name]), nodeId, (v) => setQuery('node', v), 'every field'),
      select(SORTS, sort, (v) => setQuery('sort', v)), q, check('desk', 'needs no lab'), check('unfunded', 'nothing running'), check('rising', 'rising')),
    h('div', { class: 'facts' }, total, ' microfields', here ? [' in ', a('n/' + here.id, here.name)] : ''),
    pager((off) => api(`explore?${sp}&offset=${off}`).then((r) => { if (r.total != null) total.textContent = full(r.total); return r.rows; }),
      (r) => row(nm(kwHref(r.slug), r.name), h('span', { class: 'sub' }, r.topic_name || 'cross-cutting'), h('span', { class: 'num w2', title: 'open problems stated · left open · needing no lab' }, `${full(r.n_prob)} · ${full(r.n_open)} · ${full(r.n_desk)}`),
        h('span', { class: 'num w', title: 'papers 2024–25 against 2021–22' }, growth(r)), h('span', { class: 'num w', title: 'declared amount of running awards that name it' }, usd(r.usd_active)), h('span', { class: 'num w', title: 'typical award' }, usd(r.median_award))),
      h('li', { class: 'row head' }, h('span', { class: 'nm' }, 'microfield'), h('span', { class: 'num w2' }, 'problems · open · no lab'), h('span', { class: 'num w' }, 'growth'), h('span', { class: 'num w' }, 'running'), h('span', { class: 'num w' }, 'typical award')), 'nothing matches'),
  ];
}
