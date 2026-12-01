// money: open calls, awards, funders, and where the declared dollars land
import { h, api, a, nm, ext, full, short, usd, country, sep, row, head, empty, problemCard, awardRow, callRow, yearBars, pager, lazy, tint, query, setQuery, select } from '../ui.js';
import { aboutBlock } from './social.js';

export async function grants() {
  const sp = query(), g = await api('grants'), m = g.money; tint(null);
  const status = sp.get('status') || 'open', q = sp.get('q') || '', count = (st) => g.calls.filter((c) => c.status === st).reduce((n, c) => n + c.n, 0);
  const n = (k) => g.extra.filter((x) => x.kind === k).reduce((t, x) => t + x.n, 0), src = (k) => g.extra.filter((x) => x.kind === k).map((x) => `${x.source} ${full(x.n)}`).join(' · ');
  const list = (kind) => { const box = h('div', {}), inp = h('input', { type: 'search', placeholder: 'filter by title, person or funder' });
    const draw = () => box.replaceChildren(pager((off) => api(`extra?kind=${kind}&q=${encodeURIComponent(inp.value)}&offset=${off}`).then((r) => r.rows), (x) => h('div', { class: 'prop' },
      h('div', {}, h('a', { class: 't', href: x.url, target: '_blank', rel: 'noopener' }, x.title)), x.summary && h('div', { class: 'b' }, x.summary.slice(0, 300), x.summary.length > 300 ? '…' : ''),
      h('div', { class: 'm' }, sep([x.people, x.org, x.funder, x.scheme, x.amount && `${x.currency} ${short(x.amount)}`, x.starts && x.starts.slice(0, 7) + (x.ends ? ' → ' + x.ends.slice(0, 7) : ''), x.source]))), null, 'nothing matches', false));
    inp.onchange = draw; draw(); return [h('div', { class: 'filter' }, inp), box]; };
  const fq = h('input', { type: 'search', placeholder: 'find a funder', value: sp.get('funder') || '', onchange: (e) => setQuery('funder', e.target.value) });
  return [h('h2', {}, 'grants'),
    h('div', { class: 'facts' }, sep([[h('b', {}, full(g.totals.awards)), ' awards on record from ', h('b', {}, full(g.totals.funders)), ' funders'], [h('b', {}, full(g.totals.active)), ' running now'], [h('b', {}, full(count('open'))), ' calls open'], [h('b', {}, full(count('forthcoming'))), ' announced']])),
    h('div', { class: 'facts' }, sep([[h('b', {}, usd(m.usd_desc)), ' of declared awards placed in fields by their own text'], [h('b', {}, usd(m.usd_active)), ' of it running'], [h('b', {}, usd(m.usd_traced)), ' traced to specific papers since 2021'], [h('b', {}, usd(m.usd_traced_p)), ' to papers that state an open problem']])),
    h('p', { class: 'note' }, 'what can be known: calls that are open, and awards that were made. applications that are pending or were rejected are published by almost no funder; the few that authors deposited themselves are listed below.'),
    h('h3', {}, 'money by open problem ', h('span', { class: 'muted' }, 'an award’s amount is split over the papers it lists as funded; where such a paper states a problem, that share counts toward it')),
    h('details', {}, h('summary', {}, 'the 150 open problems with the most traced funding'), lazy(api('funded'), (f) => f.rows.map((p) => problemCard(p, { topic: true })))),
    h('h3', {}, 'calls ', h('span', { class: 'muted' }, [...new Set(g.calls.map((c) => c.feed))].join(' · ') + ' · fetched ' + (g.calls[0]?.fetched || ''))),
    h('div', { class: 'chips' }, ['open', 'forthcoming'].map((st) => h('a', { class: 'chip' + (status === st ? ' on' : ''), href: 'grants?status=' + st }, st, ' ', h('span', { class: 'num' }, full(count(st)))))),
    h('div', { class: 'filter' }, h('input', { type: 'search', placeholder: 'filter calls', value: q, onchange: (e) => setQuery('q', e.target.value) })),
    pager((off) => api(`calls?status=${status}&q=${encodeURIComponent(q)}&offset=${off}`).then((r) => r.rows), callRow, head('call', 'deadline'), 'no calls match'),
    h('h3', {}, 'funders ', h('span', { class: 'muted' }, 'by awards running now')), h('div', { class: 'filter' }, fq),
    pager((off) => api(`funders?q=${encodeURIComponent(sp.get('funder') || '')}&offset=${off}`).then((r) => r.rows), (f) => row(nm('funder/' + f.id, f.name), h('span', { class: 'sub' }, country(f.country)), h('span', { class: 'num' }, full(f.active) + ' running · ' + short(f.awards))), head('funder', 'awards')),
    h('h3', {}, 'applications people have published ', h('span', { class: 'muted' }, `${full(n('proposal'))} · ${src('proposal')}`)),
    h('p', { class: 'note' }, 'funded and unfunded are mixed and the outcome is usually not stated.'), h('details', {}, h('summary', {}, 'browse proposals'), list('proposal')),
    h('h3', {}, 'more awards ', h('span', { class: 'muted' }, `${full(n('award'))} from registries the main source lacks · ${src('award')}`)), h('details', {}, h('summary', {}, 'browse these awards'), list('award')),
    h('h3', {}, 'where the awards come from ', h('span', { class: 'muted' }, `${full(g.sources.length)} registries and feeds, ${full(g.sources.filter((x) => x.active).length)} with awards running now`)),
    h('details', {}, h('summary', {}, 'show every source'), h('ul', { class: 'rows', style: 'max-width:720px' }, head('source', 'running · all · latest start'), g.sources.map((x) => row(h('span', { class: 'nm' }, (x.source || 'unlabelled').replaceAll('_', ' ')), h('span', { class: 'num' }, `${full(x.active)} · ${short(x.awards)} · ${x.latest_year || '–'}`))))),
    h('h3', {}, 'by country of the recipient'),
    h('ul', { class: 'rows', style: 'max-width:620px' }, g.countries.slice(0, 80).map((c) => row(h('span', { class: 'nm' }, country(c.country)), h('span', { class: 'num' }, full(c.active) + ' running · ' + short(c.awards)))))];
}

export async function funder(id) {
  const f = await api('funder/' + id); tint(null);
  return [h('div', { class: 'crumbs' }, sep([a('grants', 'grants'), 'funder'], ' / ')), h('h2', {}, f.name),
    h('div', { class: 'facts' }, sep([country(f.country), [h('b', {}, full(f.awards)), ' award records'], f.projects ? [h('b', {}, full(f.projects)), ` funded projects once yearly and partner records are folded (${full(f.projects_active)} running)`] : [h('b', {}, full(f.active)), ' running now'], f.latest_year ? 'latest start ' + f.latest_year : null, f.usd_clean > 0 ? [h('b', {}, usd(f.usd_clean)), ` declared across ${full(f.awards_usd)} awards with an amount`] : 'no amounts declared'])),
    f.median_award ? h('div', { class: 'facts' }, 'typical award ', h('b', {}, usd(f.median_award)), f.median_months ? ` over ${Math.round(f.median_months)} months` : '', f.p90_award ? ` · one in ten above ${usd(f.p90_award)}` : '') : null,
    h('div', { class: 'out' }, ext('https://openalex.org/F' + f.id, 'openalex ↗')),
    yearBars(f.by_year, f.n_by_year) ? [h('h3', {}, 'declared by start year'), yearBars(f.by_year, f.n_by_year)] : null,
    f.portfolio?.length ? [h('h3', {}, 'what it funds ', h('span', { class: 'muted' }, 'topics its awards name or are filed under')), h('ul', { class: 'rows' }, head('topic', 'declared · awards · running'),
      f.portfolio.map((t) => row(nm('n/t' + t.topic, t.name), h('span', { class: 'num' }, `${usd(t.usd)} · ${full(t.awards)} · ${full(t.active)}`))))] : null,
    h('h3', {}, 'awards ', h('span', { class: 'muted' }, 'running first, then most recent; up to 30')),
    f.awards_list.length ? f.awards_list.map((w) => awardRow({ ...w, usd: null }, false)) : empty('none listed'),
    aboutBlock(f.about, ['correction'], 'something wrong or missing?')];
}
