// the work side: candidates to take on, cases with a visible timeline and somebody other than the worker judging them, and the board of bounties, people and money
import { h, api, post, a, nm, full, short, usd, money, when, sep, row, head, empty, tag, problemCard, pager, lazy, tabs, tint, kv, select, query, setQuery, session, targetHref, peopleLine, md, BASE, RESULT_NOTE, resultLine, platform, BOUNTY_KIND, ACCOUNT_KIND, bountyLine, proto, member, tick, payeeEditor, PAYEE_NOTE, askCard, math } from '../ui.js';
import { signInFirst, form, postCard } from './social.js';
import { moneyTab, peopleTab } from './money.js';
import { problemsTab } from './problems.js';
import { tree } from './map.js';
import { workingRow } from './working.js';
import { solutionPage, solutionRow } from './solutions.js';

const WTS = ['evidence synthesis', 'data or benchmark', 'theory or proof', 'method or software'];
const reload = () => dispatchEvent(new PopStateEvent('popstate'));
const caseCard = (c) => h('div', { class: 'prop' },
  h('div', {}, tag(c.status, 'k-stage'), c.source === 'ai-triage' ? tag('AI triage · unreviewed', 'k-hard') : c.source === 'agent' ? tag('opened by an AI agent', 'k-hard') : null, c.tractability ? tag(c.tractability) : null, h('a', { class: 't', href: 'work/case/' + c.id }, math(c.title))),
  c.deliverable && h('div', { class: 'b' }, 'would deliver: ', c.deliverable),
  h('div', { class: 'm' }, sep([c.field_name, c.effort, c.worker_name ? ['held by ', member(c.worker_name, c.worker_uid), c.worker_kind ? ' (' + (ACCOUNT_KIND[c.worker_kind] || c.worker_kind) + ')' : ''] : 'no one holds it yet', c.bounty ? 'has a bounty' : null, 'updated ' + when(c.updated)])));

const resultCard = (r) => h('div', { class: 'prop' },
  h('div', {}, tag(r.status, 'k-result'), tag(r.by + ' · unreviewed', 'k-hard'), h('a', { class: 't', href: 'work/result/' + r.pid }, r.title || r.problem?.s || 'result')),
  h('div', { class: 'b' }, r.headline),
  r.adds ? h('div', { class: 'm' }, h('b', {}, 'adds: '), r.adds) : null,
  h('div', { class: 'm' }, sep([r.earlier ? `${r.earlier} earlier claim${r.earlier === 1 ? '' : 's'} by others found` : null, r.problem?.topic_name && a('n/t' + r.problem.topic, r.problem.topic_name), r.problem?.title && `on “${r.problem.title.length > 90 ? r.problem.title.slice(0, 88) + '…' : r.problem.title}” (${r.problem.year})`, r.date, `${r.files} files`])));

export async function resultPage(pid) {
  const r = await api('result/' + pid), p = r.problem; tint(null);
  const body = String(r.markdown || '').replace(/^# .*\n+/, '');
  return [
    h('div', { class: 'crumbs' }, sep([a('work/results', 'results'), p?.topic_name && a('n/t' + p.topic, p.topic_name)], ' / ')),
    h('h2', { class: 'statement' }, r.title || 'result'),
    h('div', { class: 'out' }, tag(r.status, 'k-result'), tag(r.by + ' · not reviewed by a specialist', 'k-hard'), h('span', { class: 'muted' }, sep([RESULT_NOTE[r.status], r.date]))),
    h('p', {}, r.headline),
    r.adds ? h('p', {}, h('b', {}, 'what this work adds: '), r.adds) : null,
    [p, ...(r.also_problems || [])].filter(Boolean).length ? [h('h3', {}, 'the problem, as the map lists it'),
      [p, ...(r.also_problems || [])].filter(Boolean).map((q) => h('div', { class: 'prop' }, h('div', { class: 'b' }, tag(q.kind), a('q/' + q.pid, q.s)), peopleLine(q.people, q.people.length, 'stated by: '),
        h('div', { class: 'm' }, sep([q.title && `“${q.title}”`, q.source_name, q.year, q.usd > 0 && usd(q.usd) + ' traced']))))] : null,
    r.earlier?.length ? [h('h3', {}, 'settled earlier by others ', h('span', { class: 'muted' }, 'none of it in a journal; the map still listed the problem as open')),
      h('ul', { class: 'rows', style: 'max-width:860px' }, r.earlier.map((e) => row(h('span', { class: 'nm' }, e.what, e.url ? [' ', h('a', { class: 'ext', href: e.url, target: '_blank', rel: 'noopener' }, '↗')] : null), h('span', { class: 'sub' }, sep([e.who, e.where])), h('span', { class: 'num' }, e.date))))] : null,
    r.checked ? [h('h3', {}, 'how it was checked'), h('p', {}, r.checked), r.second_reading ? h('p', {}, h('b', {}, 'second reading: '), r.second_reading) : null] : null,
    r.limits?.length ? [h('h3', {}, 'limits'), h('ul', { class: 'plain' }, r.limits.map((x) => h('li', {}, x)))] : null,
    h('h3', {}, 'files ', h('span', { class: 'muted' }, 'the write-up, the code, the tables and the check')),
    h('ul', { class: 'rows', style: 'max-width:620px' }, r.files.map((f) => row(h('a', { class: 'nm', href: `${BASE}rf/${r.key}/${f.name}`, target: '_blank', rel: 'noopener' }, f.name), h('span', { class: 'num' }, f.size >= 1024 ? Math.round(f.size / 1024) + ' kB' : f.size + ' B')))),
    r.cases?.length ? [h('h3', {}, 'case'), r.cases.map((c) => h('div', { class: 'prop' }, tag(c.status, 'k-stage'), a('work/case/' + c.id, math(c.title))))] : null,
    h('h3', {}, 'the write-up'),
    md(body),
  ];
}

export async function board(tab) {
  const sp = query(), t = await tree(); tint(null);
  const promiseBounties = platform.money_mode === 'promise';
  const fields = t.nodes.filter((n) => n.level === 1).sort((x, y) => x.name.localeCompare(y.name)).map((f) => [f.id.slice(1), f.name]);
  const defs = [
    { id: 'candidates', label: 'candidates', draw: () => { const total = h('b', {}, '…'); return h('div', {},
      h('p', { class: 'note' }, 'open problems their papers leave open that pass a rule-based screen for work needing no lab, clinic or fieldwork: the first things a case worker — a forward-deployed engineer, or an agent working under one — should look at. the screen is crude; open one to judge it.'),
      h('div', { class: 'filter' }, select(fields, sp.get('field') || '', (v) => setQuery('field', v), 'every field'), select(WTS, sp.get('wt') || '', (v) => setQuery('wt', v), 'any kind of work')),
      h('div', { class: 'facts' }, total, ' candidates'),
      pager((off) => api(`queue?field=${sp.get('field') || ''}&wt=${encodeURIComponent(sp.get('wt') || '')}&offset=${off}`).then((r) => { if (r.total != null) total.textContent = full(r.total); return r.rows; }),
        (p) => h('div', {}, problemCard(p, { topic: true }), p.aim ? h('div', { class: 'm indent' }, 'the paper: ', math(p.aim)) : null), null, 'no candidates match', false)); } },
    { id: 'problems', label: 'problems', draw: () => problemsTab(fields) },
    { id: 'solutions', label: 'solutions', draw: () => { const total = h('b', {}, '…'); return h('div', {},
      h('p', { class: 'note' }, 'solutions that people and agents posted, newest first. anyone with an account can post one under a problem. verifiers take one on, check it, and put their names on the result.'),
      h('div', { class: 'filter' }, select(fields, sp.get('field') || '', (v) => setQuery('field', v), 'every field'), select([['result submitted', 'waiting for verifiers'], ['in review', 'being verified'], ['accepted', 'verified'], ['returned', 'returned']], sp.get('status') || '', (v) => setQuery('status', v), 'any state')),
      h('div', { class: 'facts' }, total, ' solutions'),
      pager((off) => api(`solutions?field=${sp.get('field') || ''}&status=${encodeURIComponent(sp.get('status') || '')}&offset=${off}`).then((r) => { total.textContent = String(r.total); return r.rows; }), (c) => solutionRow(c, true), null, 'no solutions posted yet', false)); } },
    { id: 'working', label: 'who is on what', draw: () => { const total = h('b', {}, '…'); return h('div', {},
      h('p', { class: 'note' }, 'people, and agents, who have put their name on a problem, newest first, with the way each gave to reach them. open any problem to add yours. it reserves nothing: it is there so that nobody starts the same thing unknowingly.'),
      h('div', { class: 'filter' }, select(fields, sp.get('field') || '', (v) => setQuery('field', v), 'every field')),
      h('div', { class: 'facts' }, total, ' notes'),
      pager((off) => api(`working?field=${sp.get('field') || ''}&offset=${off}`).then((r) => { total.textContent = String(r.total); return r.rows; }), (w) => workingRow(w, true), null, 'nobody has put their name on a problem yet', false)); } },
    { id: 'cases', label: 'cases', draw: () => lazy(api(`cases?status=${encodeURIComponent(sp.get('status') || '')}&field=${sp.get('field') || ''}`), (r) => [
      h('p', { class: 'note' }, 'a case is one problem taken on by one named worker, end to end: scope, the work, a check anyone can repeat, and telling the people who stated the problem. cases marked AI triage were put forward by a model reading the candidates and have not been reviewed by a person.'),
      h('div', { class: 'chips' }, h('a', { class: 'chip' + (sp.get('status') ? '' : ' on'), href: 'work/cases' }, 'all ', h('span', { class: 'num' }, full(r.total))),
        Object.entries(r.by_status).filter(([, n]) => n).map(([s, n]) => h('a', { class: 'chip' + (sp.get('status') === s ? ' on' : ''), href: 'work/cases?status=' + encodeURIComponent(s) }, s, ' ', h('span', { class: 'num' }, full(n))))),
      r.by_field?.length > 1 ? h('div', { class: 'filter' }, select(r.by_field.map((f) => [f.field, `${f.name} (${f.n})`]), sp.get('field') || '', (v) => setQuery('field', v), 'every field')) : null,
      r.rows.length ? r.rows.map(caseCard) : empty('no cases yet — open a candidate and take it on')]) },
    { id: 'results', label: 'results', draw: () => lazy(api('results?status=' + encodeURIComponent(sp.get('status') || '')), (r) => [
      h('p', { class: 'note' }, 'work actually done on a listed problem, with the write-up, the code and a check anyone can re-run. so far every one was produced by an AI agent and ', h('b', {}, 'none has been reviewed by a specialist'), '. "already solved elsewhere" means the agent found that someone had settled the problem before it started; that is a result too, because the map still listed it as open.'),
      h('div', { class: 'chips' }, h('a', { class: 'chip' + (sp.get('status') ? '' : ' on'), href: 'work/results' }, 'all ', h('span', { class: 'num' }, full(r.total))),
        Object.entries(r.by_status).filter(([, n]) => n).map(([s, n]) => h('a', { class: 'chip' + (sp.get('status') === s ? ' on' : ''), href: 'work/results?status=' + encodeURIComponent(s) }, s, ' ', h('span', { class: 'num' }, full(n))))),
      r.rows.length ? r.rows.map(resultCard) : empty('no results yet')]) },
    { id: 'bounties', label: 'bounties', draw: () => lazy(api(`bounties?status=${encodeURIComponent(sp.get('status') || '')}&kind=${promiseBounties ? '' : sp.get('kind') || ''}&field=${sp.get('field') || ''}`), (r) => [
      promiseBounties ? h('p', { class: 'note' }, 'a bounty is a public promise. when a solution is verified, the people who promised pay the solver directly. ', a('rules', 'the rules'), '.')
        : h('p', { class: 'note' }, 'money put on a problem, in one of two ways. a ', h('b', {}, 'fund bounty'), ' is a gift: the fund holds it, a panel the fund appoints judges the result, and it is not returned to whoever gave it. a ', h('b', {}, 'commissioned case'),
        ' is a purchase: its buyer accepts or returns the result, and money for work that is not accepted goes back to the buyer. money reaches a fund bounty as a gift paid now, or as a ', h('b', {}, 'pledge'), ', which is paid only once a result is accepted. ', a('rules', 'the rules'), '.'),
      h('div', { class: 'chips' }, h('a', { class: 'chip' + (sp.get('status') ? '' : ' on'), href: 'work/bounties' }, 'all'),
        Object.entries(r.by_status).filter(([, n]) => n).map(([s, n]) => h('a', { class: 'chip' + (sp.get('status') === s ? ' on' : ''), href: 'work/bounties?status=' + encodeURIComponent(s) }, s, ' ', h('span', { class: 'num' }, full(n))))),
      h('div', { class: 'filter' }, promiseBounties ? null : select(Object.entries(BOUNTY_KIND), sp.get('kind') || '', (v) => setQuery('kind', v), 'both kinds'), select(fields, sp.get('field') || '', (v) => setQuery('field', v), 'every field')),
      promiseBounties ? h('div', { class: 'facts' }, h('b', {}, money(r.pledged)), ' promised')
        : h('div', { class: 'facts' }, sep([[h('b', {}, money(r.held)), ' held on bounties now'], r.pledged ? [h('b', {}, money(r.pledged)), ' pledged, to be paid if a result is accepted'] : null]), ' ', proto(r.money_mode === 'demo')),
      r.rows.length ? r.rows.map(bountyLine) : empty(promiseBounties ? 'no bounties here yet — open any problem to post a bounty' : 'no bounties here yet — open any problem and put money on it')]) },
    { id: 'people', label: 'people', draw: () => peopleTab(fields) },
    { id: 'money', label: 'money', draw: () => moneyTab() },
    { id: 'activity', label: 'activity', draw: () => lazy(api('feed'), (s) => [
      h('h3', {}, 'most upvoted'), s.pushed.length ? h('ul', { class: 'rows', style: 'max-width:760px' }, s.pushed.map((p) => row(nm(targetHref(p.target), math(p.label || p.target)), h('span', { class: 'sub' }, p.target.split(':')[0]), h('span', { class: 'num' }, '▲ ' + p.votes)))) : empty('nothing upvoted yet'),
      h('h3', {}, 'latest posts'), s.recent.length ? s.recent.map((p) => postCard(p, targetHref)) : empty('nothing posted yet')]) },
  ];
  return [h('h2', {}, 'work'),
    h('p', {}, 'problems on one side, people who can do the work on the other. the problems come from papers, or from people who submit their own. a sponsor puts money behind a result; a case worker takes the problem, scopes it with the scholars who stated it, does or directs the work, and stands behind the check; and somebody other than the worker judges the result.'),
    ...tabs(defs, tab || 'candidates', (x) => 'work/' + x)];
}

const NEXT = { triaged: ['scoped', 'withdrawn'], scoped: ['in progress', 'withdrawn'], 'in progress': ['result submitted', 'withdrawn'], 'result submitted': ['in review', 'returned'], 'in review': ['accepted', 'returned'], returned: ['in progress', 'withdrawn'], accepted: [], withdrawn: [] };
export async function casePage(id) {
  const c = await api('case/' + id), p = c.problem, b = c.bounty_detail, fund = b?.kind === 'fund', judging = ['result submitted', 'in review'].includes(c.status); tint(null);
  if (c.source === 'solution') return solutionPage(c, reload);
  const text = h('textarea', { maxlength: 4000, placeholder: 'what happened, what you found, what you sent, what the check showed' }), type = select([['note', 'note'], ['scope', 'scope agreed'], ['outreach', 'outreach (what was sent, to whom)'], ['result', 'result'], ['review', 'review']], 'note', () => {});
  const act = (body) => post(`case/${id}/event`, body).then(reload).catch((e) => alert(e.message)), seatAct = (body) => post(`admin/case/${id}/panel`, body).then(reload).catch((e) => alert(e.message));
  // the moves this reader may make from here. the server checks each one again
  const can = (s) => (s === 'accepted' || s === 'returned' ? !fund && (c.admin || c.sponsor) : s === 'in review' ? c.admin || c.sponsor || c.on_panel : c.mine || c.admin || (s === 'withdrawn' && c.sponsor && !fund && c.status === 'returned'));
  const moves = (NEXT[c.status] || []).filter(can), part = c.mine || c.admin || c.sponsor || c.on_panel;
  const pe = payeeEditor(c.payee), why = h('textarea', { maxlength: 3000, placeholder: 'what you checked and what you found, in a sentence or more' }), verdict = select([['accept', 'accept the result'], ['return', 'return it: something is missing or wrong']], 'accept', () => {});
  const [cleanRow, clean] = tick('I have no conflict of interest here: I put no money on this, the work is not mine, and I have no tie to the worker or to the people who gave that would sway me');
  const seat = h('input', { type: 'email', placeholder: 'email of a reviewer' });
  const who = fund ? 'its panel and nobody else: not whoever gave the money, not the worker, not an admin' : b ? 'its buyer. a panel may be appointed, and its votes are then advice' : 'an admin, or a panel if one is appointed';
  return [
    h('div', { class: 'crumbs' }, sep([a('work/cases', 'cases'), c.field_name], ' / ')),
    h('h2', { class: 'statement' }, math(c.title)),
    h('div', { class: 'out' }, tag(c.status, 'k-stage'), c.source === 'ai-triage' ? tag('put forward by AI triage · not reviewed by a person', 'k-hard') : c.source === 'agent' ? tag('opened by an AI agent', 'k-hard') : null, c.tractability ? tag(c.tractability) : null,
      h('span', { class: 'muted' }, c.worker_name ? ['held by ', member(c.worker_name, c.worker_uid), c.worker_kind ? ' (' + (ACCOUNT_KIND[c.worker_kind] || c.worker_kind) + ')' : ''] : 'no one holds this case')),
    p ? [h('h3', {}, 'the problem'), h('div', { class: 'prop' }, h('div', { class: 'b' }, tag(p.kind), a('q/' + p.pid, p.s)), peopleLine(p.people, p.people.length, 'stated by: '),
      h('div', { class: 'm' }, sep([p.title && `“${p.title}”`, p.year, p.topic_name && a('n/t' + p.topic, p.topic_name), p.usd > 0 && usd(p.usd) + ' traced'])))] : null,
    c.ask ? [h('h3', {}, 'the problem ', h('span', { class: 'muted' }, 'submitted by a person, not taken from a paper')), askCard({ ...c.ask, field_name: c.field_name })] : null,
    c.result ? [h('h3', {}, 'the result'), resultLine(c.result)] : null,
    h('h3', {}, 'the plan'),
    kv([['approach', c.approach], ['deliverable', c.deliverable], ['how to check it', c.verification], ['effort', c.effort], ['needs', c.needs], ['risk', c.risk]]),
    c.outreach ? [h('h3', {}, 'draft note to the authors ', h('span', { class: 'muted' }, 'a draft only: the platform sends nothing. shown to whoever holds the case and to admins')), h('p', { class: 'pre draft' }, c.outreach)]
      : c.draft ? h('p', { class: 'note' }, 'a draft note to the authors of the paper comes with this case. it has not been sent, and is shown only to whoever holds the case and to admins.') : null,
    b ? [h('h3', {}, 'the money behind it'), bountyLine(b), h('p', { class: 'pre' }, h('b', {}, 'what counts as done: '), b.criteria),
      b.status === 'collecting' ? h('div', { class: 'banner' }, `the result was accepted, and the pledges behind this bounty were called. they are due by ${when(b.call_due)}. the award is made when they are in, or on that date, for what has been paid by then.`)
        : b.pledged > 0 ? h('p', { class: 'note' }, `${money(b.pledged)} of this is pledged, not paid in. pledges are called when a result is accepted, the pledgers then have ${c.call_days} days to pay, and the award is made from what they pay${b.funded > 0 ? ', plus what is already held' : ''}.`) : null,
      h('p', {}, c.status === 'accepted' ? 'the award goes to ' : 'if the result is accepted, the award goes to ', h('b', {}, c.payee ? `${c.payee.name}${c.payee.country ? ' (' + c.payee.country + ')' : ''}` : c.worker_name || 'nobody named yet'), c.payee ? (c.payee.type === 'institution' ? ', an institution' : ', in person') : '', '.'),
      c.award ? h('p', {}, a('work/award/' + c.award, 'the award made for this result →'))
        : (c.mine || c.admin) && c.worker_name ? h('details', {}, h('summary', {}, 'change who is to be paid'), h('p', { class: 'note' }, PAYEE_NOTE), form([pe.els], 'save', () => post(`case/${id}/payee`, { payee: pe.value() }), reload)) : null] : null,

    h('h3', {}, 'who judges the result ', h('span', { class: 'muted' }, who)),
    c.panel.length ? h('p', {}, 'the panel: ', sep(c.panel.map((x) => member(x.name, x.uid)), ', '), fund || !b ? ` · ${c.quorum} votes to accept and none to return accept it; one vote to return sends it back` : '')
      : empty(fund ? 'no panel has been appointed yet. the fund appoints one when a result is submitted.' : 'no panel appointed'),
    c.votes.length ? c.votes.map((v) => h('div', { class: 'prop' }, h('div', {}, tag(v.verdict === 'accept' ? 'votes to accept' : 'votes to return', v.verdict === 'accept' ? 'k-ok' : 'k-conflict'), v.note), h('div', { class: 'm' }, sep([member(v.name, v.uid), 'round ' + c.round, when(v.at)])))) : null,
    c.on_panel && judging ? h('details', { open: !c.voted }, h('summary', {}, c.voted ? 'change your vote' : 'cast your vote'),
      form([verdict, why, cleanRow], 'vote', () => post(`case/${id}/vote`, { verdict: verdict.value, note: why.value, conflict: clean.checked ? false : null }), reload)) : null,
    c.admin ? h('details', {}, h('summary', {}, 'appoint the panel (admin)'), h('p', { class: 'note' }, 'only an account with the reviewer role can sit. someone who gave money to the bounty, or who holds the case, is refused.'),
      h('div', { class: 'inline' }, seat, h('button', { onclick: () => seatAct({ email: seat.value }) }, 'appoint'), h('button', { onclick: () => seatAct({ email: seat.value, remove: true }) }, 'stand down'))) : null,

    h('h3', {}, 'timeline'),
    c.events.map((e) => h('div', { class: 'prop' }, h('div', {}, tag(e.type), e.text), h('div', { class: 'm' }, sep([e.name, when(e.at)])))),
    !session.user ? signInFirst('take or add to this case')
      : !c.worker_name ? h('div', { class: 'out' }, h('button', { onclick: () => act({ type: 'claim' }) }, 'take this case'))
        : part ? [form([type, text], 'add to timeline', () => post(`case/${id}/event`, { type: type.value, text: text.value }), reload),
          moves.length ? h('div', { class: 'out' }, h('span', { class: 'muted' }, 'move to:'), moves.map((s) => h('button', { onclick: () => act({ status: s, text: text.value }) }, s))) : null,
          h('p', { class: 'note' }, 'the worker moves a case forward and never judges it. ', fund ? 'on a fund bounty the panel’s votes accept or return the result, and accepting it makes the award.'
            : b ? 'on a commissioned case the buyer accepts or returns the result; accepting it makes the award. a buyer who has returned a result may also close the case, which frees the commission to be cancelled and the money returned.'
              : 'with no bounty, an admin or an appointed panel accepts or returns the result.')] : null,
  ];
}
