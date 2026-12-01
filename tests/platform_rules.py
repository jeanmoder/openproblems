# the rules that must refuse, and the corners: who may see and cancel a payment, what happens when a pledge is withdrawn, a holder who
# goes quiet, a panel on a case with no bounty, a panel that only advises, a person's page taken down, and the older rules about posts,
# pushes and reviews. tests/_api.py says how to start the server these run against (LEASE_MS=6000 matters here).
import time
from _api import *

pid = problem(3); T = 'problem:%d' % pid
adm = admin()
em_sp, sp = account('r_sponsor', 'Sol Sponsor', 'sponsor')
em_dn, dn = account('r_donor', 'Dee Donor', 'sponsor')
em_a, wa = account('r_wa', 'Ann Engineer', 'fde')
em_b, wb = account('r_wb', 'Bo Engineer', 'fde')
em_r1, r1 = account('r_rev1', 'Uma Reviewer'); em_r2, r2 = account('r_rev2', 'Vic Reviewer')
for e in (em_r1, em_r2): call('admin/role', {'email': e, 'reviewer': True}, adm)
c, r = call('profile', {'fields': [17], 'listed': True, 'skills': 'proofs, python'}, wa)
VOTE = {'verdict': 'accept', 'note': 'I repeated the check from the write-up and it passes.', 'conflict': False}

# ---- what the server says about itself ----
c, r = call('meta'); pf = r.get('platform', {})
check('the server says no money exists', pf.get('money_mode') == 'demo' and pf.get('quorum') == 2 and pf.get('fund_legal') is None and r['version'] >= 6, pf)
c, r = call('me/work'); check('your own work needs a sign-in', c == 401, r)
c, r = call('admin/overview', token=sp); check('the admin page is for admins', c == 403, r)
for path in ('bounty/nosuch', 'award/nosuch', 'member/000000000000'):
    c, r = call(path); check('unknown ' + path.split('/')[0] + ' is a 404', c == 404, (c, r))
c, r = call('members?kind=fde&field=17'); check('engineers can be found by field', any(u['name'] == 'Ann Engineer' and u['skills'] for u in r['rows']), r['rows'][:3])

# ---- amounts and kinds ----
base = {'target': T, 'title': 'A result for this problem', 'criteria': 'something anyone can check by rerunning it', 'agree': True}
c, r = call('bounty', {**base, 'kind': 'fund', 'amount': 5}, sp); check('an amount below the minimum is refused', c == 400, r)
c, r = call('bounty', {**base, 'kind': 'fund', 'amount': 'lots'}, sp); check('an amount must be a number', c == 400, r)
c, r = call('bounty', {**base, 'kind': 'prize', 'amount': 100}, sp); check('the kind must be one of the two', c == 400, r)
c, r = call('bounty', {**base, 'kind': 'fund', 'amount': 100, 'target': 'problem:1'}, sp); check('a bounty needs a real problem', c == 404, r)

# ---- payments belong to whoever owes them ----
c, r = call('bounty', {**base, 'kind': 'fund', 'amount': 500}, sp); bid, p1 = r['bounty']['id'], r['payment']['id']
c, r = call('payment/' + p1, token=dn); check('a payment is private to its payer', c == 403, r)
c, r = call('payment/' + p1); check('and needs a sign-in', c == 401, r)
c, r = call('payment/' + p1, token=sp); check('the payer sees it, with the reference to quote', c == 200 and r['ref'].startswith('OP-') and r['mode'] == 'demo' and r['mine'], r)
c, r = call('payment/%s/cancel' % p1, {}, dn); check('nobody cancels someone else’s payment', c == 403, r)
c, r = call('payment/%s/pay' % p1, {'method': 'card'}, sp); check('card payments say they are not connected', c == 400, r)
c, r = call('bounty/%s/add' % bid, {'amount': 200, 'agree': True}, dn); p2 = r['payment']['id']
call('payment/%s/pay' % p2, {'method': 'demo'}, dn)
c, r = call('bounty/' + bid); check('a co-funder’s money is held while the first pledge is unpaid', r['status'] == 'awaiting funds' and r['funded'] == 200 and r['amount'] == 700, r)
c, r = call('bounty/%s/cancel' % bid, {}, sp); check('the first pledger cannot close a bounty others have funded', c == 403, r)
c, r = call('payment/%s/cancel' % p1, {}, sp); check('the first pledge is withdrawn', c == 200, r)
c, r = call('bounty/' + bid); check('and the bounty goes ahead on what the others gave', r['status'] == 'open' and r['amount'] == 200 and r['funded'] == 200, r)
c, r = call('payment/%s/pay' % p1, {'method': 'demo'}, sp); check('a cancelled payment cannot be paid', c == 409, r)
c, r = call('bounty', {**base, 'kind': 'fund', 'amount': 80}, sp); b0, p0 = r['bounty']['id'], r['payment']['id']
c, r = call('payment/%s/cancel' % p0, {}, sp); c, r = call('bounty/' + b0); check('a bounty never paid for is cancelled with its pledge', r['status'] == 'cancelled', r)

# ---- a holder who goes quiet loses the bounty; one who keeps working keeps it ----
c, r = take(wa, T, bid); check('first engineer takes it', c == 200, r); ca = r.get('id')
time.sleep(4); call('case/%s/event' % ca, {'type': 'note', 'text': 'still on it'}, wa)
time.sleep(4); c, r = take(wb, T, bid); check('a holder who took a step keeps the bounty', c == 409, r)
time.sleep(7); c, r = take(wb, T, bid); check('a holder who went quiet loses it to the next', c == 200, r); cb = r.get('id')
c, r = call('case/' + ca); check('the lapsed case is withdrawn, and says why', r['status'] == 'withdrawn' and any('lapsed' in e['text'] for e in r['events']), r['events'][-2:])
c, r = call('bounty/' + bid); check('the bounty now belongs to the second case', r['status'] == 'claimed' and r['case'] == cb, r)

# ---- a reviewer who puts money on the bounty can no longer judge it ----
submit(wb, cb)
for e in (em_r1, em_r2): call('admin/case/%s/panel' % cb, {'email': e}, adm)
c, r = call('bounty/%s/add' % bid, {'amount': 20, 'agree': True}, r1); call('payment/%s/pay' % r['payment']['id'], {'method': 'demo'}, r1)
c, r = call('case/%s/vote' % cb, VOTE, r1); check('a panel member who then gave money cannot vote', c == 403, r)
c, r = call('case/%s/vote' % cb, VOTE, r2); check('one valid vote does not decide', c == 200 and r['status'] == 'in review', r)
c, r = call('case/%s/payee' % cb, {'payee': {'type': 'person', 'name': 'x'}}, wb); check('a payee is an institution or an individual', c == 400, r)
c, r = call('case/%s/payee' % cb, {'payee': {'type': 'individual', 'name': 'Bo Engineer', 'country': 'CH'}}, wa); check('only the case worker names the payee', c == 403, r)
c, r = call('case/%s/payee' % cb, {'payee': {'type': 'individual', 'name': 'Bo Engineer', 'country': 'CH'}}, wb); check('the worker names the payee before the award', c == 200 and r['payee']['name'] == 'Bo Engineer', r)

# ---- a panel can accept a case that has no bounty (how an agent's result gets a human judgement) ----
c, r = call('case', {'target': T, 'approach': 'an independent attempt at this problem, written up with a check'}, wa); c0 = r['id']; submit(wa, c0)
for e in (em_r1, em_r2): call('admin/case/%s/panel' % c0, {'email': e}, adm)
c, r = call('case/%s/vote' % c0, VOTE, r1); c, r = call('case/%s/vote' % c0, VOTE, r2)
check('two panel votes accept a case with no money on it, and no award is made', c == 200 and r['status'] == 'accepted' and r['award'] is None, r)
c, r = call('case/%s/vote' % c0, VOTE, r2); check('an accepted case takes no more votes', c == 409, r)

# ---- on a commissioned case the buyer decides, and a panel only advises ----
em_by, by = account('r_buyer', 'Bix Buyer', 'sponsor')
b2, _ = commission(by, T, 120)
c, r = take(by, T, b2); check('a buyer cannot take their own commission', c == 403, r)
c, r = take(wa, T, b2); c2 = r['id']; submit(wa, c2)
call('admin/case/%s/panel' % c2, {'email': em_r1}, adm)
c, r = call('case/%s/vote' % c2, {**VOTE, 'verdict': 'return', 'note': 'I could not rerun the check as written.'}, r1); check('a panel vote on a commissioned case is advice', c == 200 and r['status'] == 'in review' and len(r['votes']) == 1, r)
c, r = call('case/%s/event' % c2, {'status': 'accepted', 'text': 'it does what I asked'}, by); check('the buyer still decides', c == 200 and r['status'] == 'accepted' and r['award'], r)
check('the ledger and the records agree', audit(adm).get('ok') is True, audit(adm))

# ---- a person's page: anyone may ask for it to be corrected or taken down ----
people = call('search?q=maria+garcia&kind=people')[1].get('people', [])
person = people[0]['id'] if people else None
check('found a person on the map', bool(person))
if person:
    c, r = call('person/%d' % person); check('a person page carries no address', c == 200 and 'email' not in r, list(r)[:8])
    c, r = call('person/%d/request' % person, {'kind': 'remove', 'text': 'this is my page and I want it taken down'}); check('an anonymous request needs somewhere to answer', c == 400, r)
    c, r = call('person/%d/request' % person, {'kind': 'tidy', 'text': 'this is my page and I want it taken down', 'contact': 'me@example.org'}); check('a request is to correct or to remove', c == 400, r)
    c, r = call('person/%d/request' % person, {'kind': 'remove', 'text': 'this is my page and I want it taken down', 'contact': 'me@example.org'}); check('a request is recorded', c == 200 and r['id'], r); rq = r.get('id')
    c, r = call('admin/overview', token=adm); check('the admin sees it', any(x['id'] == rq and x['person'] == person for x in r['requests']), r['requests'][:2])
    c, r = call('admin/request/%s/done' % rq, {'hide': True}, sp); check('only an admin acts on it', c == 403, r)
    c, r = call('admin/request/%s/done' % rq, {'hide': True, 'note': 'taken down'}, adm); check('admin takes the page down', c == 200, r)
    c, r = call('person/%d' % person); check('the page is gone, and says why', c == 410, (c, r))
    c, r = call('search?q=maria+garcia&kind=people'); check('and the person is left out of lists', all(x['id'] != person for x in r.get('people', [])), [x['id'] for x in r.get('people', [])][:5])
    named = lambda node: [p for row in call('node/%s/s/problems' % node)[1].get('rows', []) for p in (row.get('people') or [])]
    FIELD = next((f for f in ('f17', 'f27', 'f13', 'f33') if named(f)), None); seen_there = named(FIELD)[0]['id'] if FIELD else None
    if seen_there:
        call('admin/person/%d/hide' % seen_there, {'hidden': True}, adm)
        check('someone taken down is also gone from the problems that name them, in every field’s list', all(p['id'] != seen_there for p in named(FIELD)) and len(named(FIELD)) > 0, seen_there)
        call('admin/person/%d/hide' % seen_there, {'hidden': False}, adm)
        check('and is back when the page is put back', any(p['id'] == seen_there for p in named(FIELD)), seen_there)
    c, r = call('admin/person/%d/hide' % person, {'hidden': False}, adm); c, r = call('person/%d' % person); check('an admin can put it back', c == 200, c)

# ---- the older rules: pushes, posts, reviews, moderation ----
T2 = 'problem:%d' % problem(5)
v0 = call('about?target=' + T2)[1]['votes']
c, r = call('vote', {'target': T2, 'on': True, 'cid': 'a' * 32}); check('an anonymous push', c == 200 and r['votes'] == v0 + 1, r)
c, r = call('vote', {'target': T2, 'on': True, 'cid': 'a' * 32}); check('a second push by the same reader is ignored', r['votes'] == v0 + 1, r)
c, r = call('vote', {'target': T2, 'on': True}, wa); check('a push by an account', r['votes'] == v0 + 2, r)
c, r = call('vote', {'target': T2, 'on': False, 'cid': 'a' * 32}); check('a push taken back', r['votes'] == v0 + 1, r)
c, r = call('post', {'target': T2, 'kind': 'offer', 'title': 'I can build the benchmark'}); check('a post needs a sign-in', c == 401, r)
c, r = call('post', {'target': T2, 'kind': 'offer', 'title': 'a post to be hidden ' + S, 'body': 'x'}, wa); post_id = r.get('id'); check('a post is made', c == 200 and post_id, r)
rv0 = call('about?target=' + T2)[1]['reviews']
c, r = call('review', {'target': T2, 'verdict': 'confirm', 'note': 'still open as of this year'}, wa); check('a review', c == 200, r)
c, r = call('review', {'target': T2, 'verdict': 'solved', 'note': 'see the newer paper'}, wa); check('a review changed', c == 200, r)
c, r = call('about?target=' + T2); check('review counts move, they do not add', r['reviews']['solved'] == rv0['solved'] + 1 and r['reviews']['confirm'] == rv0['confirm'], r['reviews'])
c, r = call('admin/hide', {'target': T2, 'id': post_id}, wa); check('a non-admin cannot hide a post', c == 403, r)
c, r = call('admin/hide', {'target': T2, 'id': post_id}, adm); check('an admin hides the post', c == 200, r)
c, r = call('about?target=' + T2); check('a hidden post is no longer shown', all(p.get('id') != post_id for p in r.get('posts', [])), [p.get('id') for p in r.get('posts', [])])
c, r = call('problem/%d' % pid); check('a problem shows the bounties and cases on it', len(r['about']['bounties']) >= 3 and len(r['about']['cases']) >= 4 and all('kind' in b for b in r['about']['bounties']), r['about']['bounties'])
c, r = call('bounties?kind=fund&status=claimed'); check('bounties can be listed by kind and status', all(b['kind'] == 'fund' and b['status'] == 'claimed' for b in r['rows']) and any(b['id'] == bid for b in r['rows']), r['rows'][:2])
c, r = call('reset/ask', {'email': em_a}); c, r = call('verify', {'token': mail_token(em_a, 'reset')}); check('a reset link does not confirm an address', c == 400, r)

# ---- who is an admin: an address on the server's list, once it is proven to belong to the account. the test server lists admin2@example.org too ----
c, r = call('auth', {'email': 'admin2@example.org', 'pw': PW, 'name': 'Second Admin', 'kind': 'scholar', 'agree': True}); a2 = r.get('token')
if c == 200 and not r['user']['email_ok']:
    check('signing up with a listed address does not make an admin', r['user']['admin'] is False, r['user'])
    c2, r2 = call('admin/overview', token=a2); check('nor does it open the admin page', c2 == 403, r2)
    c2, r2 = call('admin/confirm', {'email': 'admin2@example.org'}, a2); check('nor can it confirm itself', c2 == 403, r2)
    c2, r2 = call('admin/role', {'email': em_a, 'reviewer': True}, a2); check('nor give anyone a role', c2 == 403, r2)
    c2, r2 = call('give', {'amount': 100, 'agree': True}, a2); check('and like any unconfirmed account it can touch no money', c2 == 403, r2)
    confirm('admin2@example.org', a2)
    c2, r2 = call('me', token=a2); check('once the address is confirmed it is an admin', r2['user']['admin'] is True and r2['user']['email_ok'] is True, r2['user'])
    c2, r2 = call('admin/overview', token=a2); check('and the admin page opens', c2 == 200, c2)
else:
    check('the second listed address was confirmed in an earlier run on this table, and is an admin', c == 200 and r['user']['admin'] is True, r)
c, r = call('me', token=wa); check('a confirmed address that is not on the list is not an admin', r['user']['email_ok'] is True and r['user']['admin'] is False, r['user'])
st, _ = get_raw('/robots.txt'); check('robots.txt is served', st == 200, st)

# ---- money for verifying a solution: a share not paid in time lapses, and the time runs only while the verifier can be paid ----
uid = lambda t: call('me', token=t)[1]['user']['uid']
boss = admin(); em_va, va = account('v_author', 'Ann Author'); em_vp, vp = account('v_payer', 'Pat Payer', 'sponsor'); em_v1, v1 = account('v_ver1', 'Uma Verifier'); em_v2, v2 = account('v_ver2', 'Vic Verifier')
for e in (em_v1, em_v2): call('admin/role', {'email': e, 'reviewer': True}, boss)
c, r = call('solution', {'target': 'problem:%d' % problem(6), 'title': 'A bound, with its proof', 'summary': 'The claim follows from a counting argument; the script in the link reproduces the table in a minute.', 'body': 'Step one. ' * 30, 'links': ['https://example.org/proof'], 'agree': True}, va); vs = r.get('id')
check('a solution is posted', c == 200 and bool(vs), r)
c, r = call('verify-bounty', {'case': vs, 'amount': 30, 'verifiers': 2, 'rules': 'rerun the script', 'agree': True}, vp); vb = r.get('id'); check('money is promised for verifying it', c == 200 and r['open'] is True and r['amount'] == 30, r)
call('profile', {'payee': {'type': 'individual', 'name': 'Uma Verifier', 'country': 'FR', 'link': 'https://pay.example/uma'}}, v1)        # one verifier says how to be paid; the other does not
before = call('member/' + uid(vp))[1]['pledges']['lapsed']
for v in (v1, v2): call('case/%s/verify' % vs, {}, v); call('case/%s/vote' % vs, VOTE, v)
c, r = call('case/' + vs); sh = {x['uid']: x for x in r['verify'][0]['shares']}
check('both verifiers are owed their share, and the solution is verified', r['status'] == 'accepted' and sh[uid(v1)]['status'] == 'due' and sh[uid(v2)]['status'] == 'due' and r['verify'][0]['taken'] == 2, [r['status'], sh])
time.sleep(5)                                            # the time to pay runs out (CALL_MS)
c, r = call('case/' + vs); sh = {x['uid']: x for x in r['verify'][0]['shares']}
check('the share that could be paid and was not has lapsed; the one whose verifier never said how to be paid has not', sh[uid(v1)]['status'] == 'lapsed' and sh[uid(v2)]['status'] == 'due' and sh[uid(v2)]['due'] is None, sh)
check('a lapsed share stands on the record of whoever promised', call('member/' + uid(vp))[1]['pledges']['lapsed'] == before + 1, call('member/' + uid(vp))[1]['pledges'])
c, r = call('verify-bounty/%s/confirm' % vb, {}, v1); check('a lapsed share is not confirmed afterwards', c == 409, r)
call('profile', {'payee': {'type': 'individual', 'name': 'Vic Verifier', 'country': 'FR', 'note': 'by bank transfer: write to me'}}, v2)
c, r = call('case/' + vs, token=vp); sh = {x['uid']: x for x in r['verify'][0]['shares']}
check('once the other verifier says how, whoever promised has the full time from then, and is shown how', sh[uid(v2)]['status'] == 'due' and sh[uid(v2)]['due'] > time.time() * 1000 and sh[uid(v2)]['pay']['note'].startswith('by bank transfer'), sh[uid(v2)])
c, r = call('verify-bounty/%s/paid' % vb, {'to': uid(v2)}, vp); c2, rr = call('verify-bounty/%s/confirm' % vb, {}, v2)
check('and pays it', c == 200 and c2 == 200 and {x['uid']: x for x in rr['verify'][0]['shares']}[uid(v2)]['status'] == 'paid', rr)

c, r = call('signout', {}, wa); c, r = call('me', token=wa); check('signed out', r['user'] is None, r)
done()
