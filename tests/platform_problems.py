# problems people submit, upvotes, and pledges: a promise to give that is called when a result is accepted.
# tests/_api.py says how to start the server these run against. two settings matter here:
#   CALL_MS=4000      a called pledge has four seconds to be paid, so the test can watch one lapse
#   ASK_PER_DAY=4     an account may submit four problems a day, so the test can reach the limit
import json, time
from _api import *

adm = admin()
em_au, au = account('p_author', 'Ada Author', 'scholar')
em_ot, ot = account('p_other', 'Otto Other', 'scholar')
em_sp, sp = account('p_sponsor', 'Sol Sponsor', 'sponsor')
em_dn, dn = account('p_donor', 'Dee Donor', 'sponsor')
em_e1, e1 = account('p_eng1', 'Ann Engineer', 'fde')
em_e2, e2 = account('p_eng2', 'Bo Engineer', 'fde')
em_r1, rv1 = account('p_rev1', 'Rae Reviewer', 'scholar')
em_r2, rv2 = account('p_rev2', 'Rex Reviewer', 'scholar')
em_un, un = account('p_unconfirmed', 'Una Unconfirmed', 'scholar', confirm=False)
for e in (em_r1, em_r2, em_ot):
    c, r = call('admin/role', {'email': e, 'reviewer': True}, adm); assert c == 200, (c, r)
VOTE = {'verdict': 'accept', 'note': 'I reran the check on the released files and got the stated numbers.', 'conflict': False}
ASK = {'statement': f'Nobody has measured how often a stated open problem is already solved when it is read ({S}).', 'context': 'Maps of open problems go stale, and nobody knows how fast.',
       'done': 'A sample of stated problems checked by hand, with the share already solved and the method.', 'field': 17, 'relation': 'need', 'links': [], 'agree': True}

def accept(case, eng):                     # submit the result, pass it to review, appoint the two reviewers, and let both vote to accept
    submit(eng, case)
    c, r = call('case/%s/event' % case, {'status': 'in review', 'text': 'to the panel'}, adm); assert c == 200, (c, r)
    for e in (em_r1, em_r2):
        c, r = call('admin/case/%s/panel' % case, {'email': e}, adm); assert c == 200, (c, r)
    call('case/%s/vote' % case, VOTE, rv1)
    return call('case/%s/vote' % case, VOTE, rv2)

# ---- what the server says about itself ----
c, r = call('meta'); pf = r.get('platform', {})
check('the server knows about pledges and submitted problems', r['version'] >= 7 and 'collecting' in pf.get('bounty_status', []) and pf.get('call_days') == 14 and pf.get('asks_per_day') == 4 and 'need' in pf.get('ask_relations', []), pf)

# ---- submitting a problem ----
c, r = call('ask', ASK); check('submitting needs a sign-in', c == 401, r)
c, r = call('ask', ASK, un); check('and a confirmed address', c == 403, r)
c, r = call('ask', {**ASK, 'statement': 'too short'}, au); check('a problem is stated in a sentence', c == 400, r)
c, r = call('ask', {**ASK, 'field': None}, au); check('a problem names its field', c == 400, r)
c, r = call('ask', {**ASK, 'field': 999999}, au); check('and the field must be one on the map', c == 400, r)
c, r = call('ask', {**ASK, 'relation': 'because'}, au); check('the author says how they come to it', c == 400, r)
c, r = call('ask', {**ASK, 'links': ['not a link']}, au); check('a link must be a link', c == 400, r)
c, r = call('ask', {**ASK, 'relation': 'paper'}, au); check('a problem said to come from a paper links the paper', c == 400, r)
c, r = call('ask', {**ASK, 'agree': False}, au); check('the author agrees that it is public under their name', c == 400, r)
c, r = call('ask', ASK, au); check('a problem is submitted', c == 200 and r['status'] == 'open' and r['by_name'] == 'Ada Author' and r['field_name'] and r['target'] == 'ask:' + r['id'], r)
q1 = r['id']; T1 = 'ask:' + q1
c, r = call('ask', {**ASK, 'statement': ASK['statement'].upper()}, ot); check('the same words are not taken twice', c == 409, r)
c, r = call('ask/' + q1); check('its page is public and shows no address', c == 200 and r['statement'] == ASK['statement'] and r['about']['votes'] == 0 and '@' not in json.dumps(r), r)
c, r = call('asks'); check('it is on the list', any(x['id'] == q1 for x in r['rows']) and '@' not in json.dumps(r), r['rows'][:2])
c, r = call('asks?field=17'); in17 = any(x['id'] == q1 for x in r['rows'])
c, r = call('asks?field=27'); check('the list can be read by field', in17 and not any(x['id'] == q1 for x in r['rows']), r['total'])
c, r = call('me/work', token=au); check('the author finds it on their account', any(x['id'] == q1 for x in r['asks']), r.get('asks'))
c, r = call('ask/nosuchproblem00'); check('a problem that does not exist is not found', c == 404, r)
em_cap, cap = account('p_capper', 'Cy Capper', 'scholar')
codes = [call('ask', {**ASK, 'statement': f'A distinct problem number {i} that nobody has yet answered, stated for the limit ({S}).'}, cap)[0] for i in range(5)]
check('an account can submit four problems a day and no more', codes == [200, 200, 200, 200, 429], codes)

# ---- upvoting ----
c, r = call('vote', {'target': T1, 'on': True, 'cid': 'b' * 32}); check('an upvote needs no account', c == 200 and r['votes'] == 1, r)
c, r = call('vote', {'target': T1, 'on': True, 'cid': 'b' * 32}); check('a second upvote by the same reader is ignored', r['votes'] == 1, r)
c, r = call('vote', {'target': T1, 'on': True}, ot); check('an account upvotes once too', r['votes'] == 2, r)
c, r = call('ask', {**ASK, 'statement': f'A second problem, submitted later and upvoted less, so that the order can be checked ({S}).'}, au); q2 = r['id']; T2 = 'ask:' + q2
c, r = call('asks?field=17'); ids = [x['id'] for x in r['rows']]
check('the list puts the most upvoted first', ids.index(q1) < ids.index(q2) and next(x for x in r['rows'] if x['id'] == q1)['v'] == 2, ids[:5])
c, r = call('asks?field=17&sort=new'); ids = [x['id'] for x in r['rows']]; check('or the newest first', ids.index(q2) < ids.index(q1), ids[:5])
c, r = call('vote', {'target': 'ask:nosuchproblem00', 'on': True, 'cid': 'b' * 32}); check('nothing is upvoted that is not there', c == 404, r)
c, r = call('post', {'target': T1, 'kind': 'offer', 'title': 'I could sample two hundred of these by hand'}, e1); check('people can post under a submitted problem', c == 200, r)
c, r = call('review', {'target': T1, 'verdict': 'confirm', 'note': 'nobody has measured this'}, rv1); c, r = call('ask/' + q1)
check('and people who know the field can review it', r['about']['reviews']['confirm'] == 1 and len(r['about']['posts']) == 1, r['about'])

# ---- money on a submitted problem, and work on it ----
b1, _ = fund_bounty(sp, T1, 300, title='A hand-checked sample of two hundred stated problems')
c, r = call('bounty/' + b1); check('a fund bounty can be put on a submitted problem', r['status'] == 'open' and r['target'] == T1 and r['field'] == 17 and r['field_name'], r)
c, r = call('asks?field=17&sort=money'); row = next(x for x in r['rows'] if x['id'] == q1)
sums = [x['money'] for x in r['rows']]
check('the list shows the money on it, and can be read by it', row['money'] == 300 and row['b'] == 1 and sums == sorted(sums, reverse=True), (row, sums[:6]))
c, r = call('ask/%s/withdraw' % q1, {}, au); check('a problem with money on it cannot be withdrawn', c == 409, r)
c, r = take(e1, T1, b1); check('an engineer takes it', c == 200 and r['status'] == 'scoped', r); c1 = r.get('id')
c, r = call('case/' + c1); check('the case shows the submitted problem', r['ask'] and r['ask']['id'] == q1 and r['ask']['v'] == 2 and r['problem'] is None, {k: r.get(k) for k in ('ask', 'problem')})
c, r = accept(c1, e1); check('a panel accepts the result and the award is made at once: no pledge stood behind it', c == 200 and r['status'] == 'accepted' and r['award'], r); a1 = r.get('award')
c, r = call('award/' + a1); check('the award names the submitted problem', r['amount'] == 300 and r['target'] == T1 and r['label'].startswith('Nobody has measured'), r)
check('the ledger and the records agree', audit(adm).get('ok') is True, audit(adm))

# ---- withdrawing, and taking down ----
c, r = call('ask/%s/withdraw' % q2, {}, ot); check('only its author withdraws a problem', c == 403, r)
c, r = call('ask/%s/withdraw' % q2, {}, au); check('the author withdraws one that nothing hangs on', c == 200 and r['status'] == 'withdrawn', r)
c, r = call('asks?field=17'); gone = not any(x['id'] == q2 for x in r['rows']); c, r = call('ask/' + q2)
check('it leaves the list and stays on record', gone and c == 200 and r['status'] == 'withdrawn', r)
c, r = call('vote', {'target': T2, 'on': True, 'cid': 'c' * 32}); check('nothing new is hung on a withdrawn problem', c == 404, r)
c, r = call('ask', {**ASK, 'statement': f'A third problem, which an admin will take down and then put back, to check both ({S}).'}, au); q3 = r['id']; T3 = 'ask:' + q3
c, r = call('admin/ask/%s/hide' % q3, {'reason': 'x'}, au); check('only an admin takes a problem down', c == 403, r)
c, r = call('admin/ask/%s/hide' % q3, {'reason': 'not a research problem'}, adm); check('an admin takes it down', c == 200 and r['status'] == 'hidden', r)
c, r = call('ask/' + q3); pub = c; c, r = call('ask/' + q3, token=au)
check('readers are told it was taken down; its author still sees it, and why', pub == 410 and c == 200 and r['status'] == 'hidden' and r['closed_why'] == 'not a research problem', (pub, r))
c, r = call('bounty', {'target': T3, 'kind': 'fund', 'title': 'Money on a problem that was taken down', 'criteria': 'anything that would count as an answer here', 'amount': 100, 'agree': True}, sp); check('no money goes on a problem that was taken down', c == 404, r)
c, r = call('admin/ask/%s/hide' % q3, {'hidden': False}, adm); c2, r2 = call('asks?field=17'); check('an admin can put it back', r['status'] == 'open' and any(x['id'] == q3 for x in r2['rows']), r)

# ---- a pledge: a promise to give, paid only if a result is accepted ----
PT = 'problem:%d' % problem(5)
m0 = call('money')[1]
BP = {'target': PT, 'kind': 'fund', 'title': 'A result on this, backed by pledges', 'criteria': 'a public dataset and a scorer anyone can rerun', 'amount': 500, 'agree': True, 'pledge': True}
c, r = call('bounty', {**BP, 'kind': 'commission'}, sp); check('a commissioned case is paid for, not pledged', c == 409, r)
c, r = call('bounty', BP, un); check('a pledge needs a confirmed address', c == 403, r)
c, r = call('bounty', BP, sp); check('a bounty opens on a pledge alone: nothing is paid and nothing is awaited', c == 200 and r['bounty']['status'] == 'open' and r['bounty']['funded'] == 0 and r['bounty']['pledged'] == 500 and r['payment'] is None, r)
pb = r['bounty']['id']
c, r = call('bounty/%s/pledge' % pb, {'amount': 300}, dn); check('the rules for pledges must be agreed', c == 400, r)
c, r = call('bounty/%s/pledge' % pb, {'amount': 1, 'agree': True}, dn); check('a pledge has a least amount', c == 400, r)
c, r = call('bounty/%s/pledge' % pb, {'amount': 300, 'agree': True}, dn); check('a second person pledges', c == 200 and r['pledge'] == {'amount': 300, 'status': 'standing'} and r['bounty']['pledged'] == 800, r)
c, r = call('bounty/%s/pledge' % pb, {'amount': 100, 'agree': True}, dn); check('pledging again raises the pledge', c == 200 and r['pledge']['amount'] == 400 and r['bounty']['pledged'] == 900, r)
c, r = call('bounty/%s/pledge' % pb, {'amount': 200, 'agree': True, 'anonymous': True}, ot); check('a pledge can be made without a name shown', c == 200, r)
c, r = call('bounty/' + pb); names = {g['name']: g for g in r['pledges']}
check('the bounty shows who pledged what', r['pledged'] == 1100 and r['funded'] == 0 and names['Sol Sponsor']['amount'] == 500 and names['Dee Donor']['amount'] == 400 and names['an anonymous donor']['uid'] is None and all(g['status'] == 'standing' for g in r['pledges']) and '@' not in json.dumps(r), r['pledges'])
c, r = call('bounty/' + pb, token=dn); check('a pledger sees their own pledge', r['my_pledge'] == {'amount': 400, 'status': 'standing', 'payment': None} and r['gave'] is True, r.get('my_pledge'))
m1 = call('money')[1]; check('a pledge is counted as promised, not as held', m1['pledged'] - m0['pledged'] == 1100 and m1['held'] == m0['held'] and m1['gifts'] == m0['gifts'], (m0['pledged'], m1['pledged']))
c, r = call('bounty/%s/unpledge' % pb, {}, dn); check('a pledge can be withdrawn while nobody has taken the bounty', c == 200 and r['status'] == 'open', r)
c, r = call('bounty/' + pb); check('a withdrawn pledge is gone from the bounty', r['pledged'] == 700 and len(r['pledges']) == 2, r['pledges'])
c, r = call('bounty/%s/pledge' % pb, {'amount': 250, 'agree': True}, dn); check('and can be made again', c == 200 and r['pledge']['amount'] == 250 and r['bounty']['pledged'] == 950, r)
c, r = take(dn, PT, pb); check('whoever pledged cannot take the bounty', c == 403, r)
c, r = take(e1, PT, pb); check('an engineer takes a bounty that stands on pledges', c == 200, r); pc = r.get('id')
c, r = call('bounty/%s/unpledge' % pb, {}, dn); check('once someone is working, a pledge stands', c == 409, r)
c, r = call('bounty/%s/pledge' % pb, {'amount': 50, 'agree': True}, e1); check('the holder cannot pledge to their own bounty', c == 403, r)
c, r = call('admin/case/%s/panel' % pc, {'email': em_ot}, adm); check('whoever pledged cannot sit on the panel', c == 409, r)
c, r = accept(pc, e1); check('the panel accepts: the case is accepted and no award is made yet', c == 200 and r['status'] == 'accepted' and not r['award'], r)
c, r = call('bounty/' + pb, token=dn); due = r.get('call_due') or 0
check('the pledges are called, with a date', r['status'] == 'collecting' and due > time.time() * 1000 and all(g['status'] == 'called' for g in r['pledges']) and r['my_pledge']['status'] == 'called' and r['my_pledge']['payment'], r)
pay_dn = r['my_pledge']['payment']
check('each pledger is told the pledge is due', any('your pledge is due' in m['subject'] for m in mails(em_dn)) and any('your pledge is due' in m['subject'] for m in mails(em_sp)), [m['subject'] for m in mails(em_dn)][-3:])
c, r = call('payment/' + pay_dn, token=dn); check('a called pledge is a payment its pledger can see', c == 200 and r['pledge'] is True and r['status'] == 'pending' and r['amount'] == 250, r)
c, r = call('payment/%s/cancel' % pay_dn, {}, dn); check('a called pledge is not cancelled', c == 409, r)
c, r = call('bounty/' + pb, token=sp); pay_sp = r['my_pledge']['payment']; c, r = call('bounty/' + pb, token=ot); pay_ot = r['my_pledge']['payment']
c, r = call('payment/%s/pay' % pay_sp, {'method': 'demo'}, sp); check('a pledger honours the pledge', c == 200 and r['payment']['status'] == 'received', r)
c, r = call('bounty/' + pb); check('what is paid is held, and the rest is still due', r['status'] == 'collecting' and r['funded'] == 500 and r['honoured'] == 500 and r['pledged'] == 450 and any('honours a pledge' in l['memo'] for l in r['trail']), {k: r[k] for k in ('status', 'funded', 'honoured', 'pledged')})
c, r = call('payment/%s/pay' % pay_ot, {'method': 'demo'}, ot); check('a second pledger honours theirs', c == 200, r)
check('the ledger and the records agree while pledges are collected', audit(adm).get('ok') is True, audit(adm))
time.sleep(max(0.5, due / 1000 - time.time() + 0.7))                   # the date passes with one pledge unpaid
c, r = call('bounty/' + pb)
check('when the time is up the unpaid pledge lapses and the award is made from what was paid', r['status'] == 'awarded' and r['award'] and r['pledged'] == 0 and r['lapsed'] == 250 and {g['name']: g['status'] for g in r['pledges']} == {'Sol Sponsor': 'honoured', 'an anonymous donor': 'honoured', 'Dee Donor': 'lapsed'}, r)
pa = r.get('award')
c, r = call('award/' + pa); check('the award is for the pledges honoured, and names who gave', r['amount'] == 700 and sorted(r['funders']) == ['Sol Sponsor', 'an anonymous donor'] and r['decided_by'] == ['Rae Reviewer', 'Rex Reviewer'], r)
c, r = call('case/' + pc); check('the case carries the award, and its timeline says what happened', r['award'] == pa and any(e['type'] == 'award' and 'lapsed' in e['text'] for e in r['events']), r['events'][-2:])
c, r = call('payment/' + pay_dn, token=dn); check('the payment for the lapsed pledge is cancelled', r['status'] == 'cancelled', r)
c, r = call('payment/%s/pay' % pay_dn, {'method': 'demo'}, dn); check('a lapsed pledge can no longer be paid', c == 409, r)
uid_dn = call('me', token=dn)[1]['user']['uid']; uid_sp = call('me', token=sp)[1]['user']['uid']
c, r = call('member/' + uid_dn); c2, r2 = call('member/' + uid_sp)
check('how someone kept their pledges is on their public page', r['pledges']['lapsed'] == 1 and r['pledges']['honoured'] == 0 and r2['pledges']['honoured'] == 1 and r2['pledges']['lapsed'] == 0, (r['pledges'], r2['pledges']))
check('the pledger is told the pledge lapsed', any('lapsed' in m['subject'] for m in mails(em_dn)), [m['subject'] for m in mails(em_dn)][-3:])
c, r = call('admin/award/%s/paid' % pa, {'bank': 'wire 1'}, adm); check('the award is paid like any other', c == 200, r)
check('the ledger and the records agree after the award', audit(adm).get('ok') is True, audit(adm))

# ---- every pledge honoured: the call closes at once ----
PT2 = 'problem:%d' % problem(6)
c, r = call('bounty', {**BP, 'target': PT2, 'amount': 200}, sp); b2 = r['bounty']['id']
c, r = take(e2, PT2, b2); c2_ = r['id']; c, r = accept(c2_, e2)
c, r = call('bounty/' + b2, token=sp); p2 = r['my_pledge']['payment']
c, r = call('payment/%s/pay' % p2, {'method': 'demo'}, sp); c, r = call('bounty/' + b2)
check('when the last pledge is in, the award is made without waiting', r['status'] == 'awarded' and r['award'] and r['honoured'] == 200 and r['lapsed'] == 0, r)
c, r = call('award/' + r['award']); check('for the whole of what was pledged', r['amount'] == 200, r)

# ---- no pledge honoured: nothing to award ----
PT3 = 'problem:%d' % problem(7)
c, r = call('bounty', {**BP, 'target': PT3, 'amount': 150}, dn); b3 = r['bounty']['id']
c, r = take(e1, PT3, b3); c3 = r['id']; c, r = accept(c3, e1)
c, r = call('admin/bounty/%s/collect' % b3, {}, sp); check('only the fund closes a call early', c == 403, r)
c, r = call('admin/bounty/%s/collect' % b3, {}, adm); check('the fund closes the call with nothing paid', c == 200 and r['awarded'] is False, r)
c, r = call('bounty/' + b3); check('a bounty whose pledges all lapsed is closed with nothing to award', r['status'] == 'cancelled' and r['funded'] == 0 and 'none was honoured' in (r['closed_why'] or ''), r)
c, r = call('case/' + c3); check('the result stays accepted, and the timeline says no award could be made', r['status'] == 'accepted' and not r['award'] and any('none was honoured' in e['text'] for e in r['events']), r['events'][-1:])
c, r = call('admin/bounty/%s/collect' % b3, {}, adm); check('a call that is closed cannot be closed again', c == 409, r)
c, r = call('member/' + uid_dn); check('the second lapse is on the record too', r['pledges']['lapsed'] == 2, r['pledges'])

# ---- gifts paid in and pledges on the same bounty: one award for both ----
PT4 = 'problem:%d' % problem(8)
b4, _ = fund_bounty(sp, PT4, 200, title='Paid in part and pledged in part')
c, r = call('bounty/%s/pledge' % b4, {'amount': 100, 'agree': True}, ot)
c, r = call('bounties'); row = next(x for x in r['rows'] if x['id'] == b4); check('the list of bounties shows both', row['amount'] == 200 and row['funded'] == 200 and row['pledged'] == 100 and r['pledged'] >= 100, row)
c, r = take(e2, PT4, b4); c4 = r['id']; c, r = accept(c4, e2)
check('with a pledge outstanding the award waits, even for money already held', r['status'] == 'accepted' and not r['award'], r)
c, r = call('bounty/' + b4, token=ot); p4 = r['my_pledge']['payment']; held = r['funded']
c, r = call('payment/%s/pay' % p4, {'method': 'demo'}, ot); c, r = call('bounty/' + b4)
check('one award is made for the gift and the pledge together', held == 200 and r['status'] == 'awarded' and r['honoured'] == 100, r)
c, r = call('award/' + r['award']); check('it adds them up', r['amount'] == 300 and sorted(r['funders']) == ['Otto Other', 'Sol Sponsor'], r)

# ---- a bounty closed without a winner releases its pledges ----
PT5 = 'problem:%d' % problem(9)
c, r = call('bounty', {**BP, 'target': PT5, 'amount': 120}, sp); b5 = r['bounty']['id']
c, r = call('bounty/%s/pledge' % b5, {'amount': 80, 'agree': True}, ot)
c, r = call('bounty/%s/cancel' % b5, {'reason': 'changed my mind'}, sp); check('a sponsor cannot close a bounty other people have pledged to', c == 403, r)
c, r = call('bounty/%s/cancel' % b5, {'reason': 'settled elsewhere already'}, adm); check('the fund closes it', c == 200 and r['status'] == 'cancelled', r)
c, r = call('bounty/' + b5); check('and every pledge is released: nobody owes anything', r['pledged'] == 0 and all(g['status'] == 'released' for g in r['pledges']) and len(r['pledges']) == 2, r['pledges'])
c, r = call('me/work', token=ot); mine = {g['bounty']: g['status'] for g in r['money']['pledges']}
check('a pledger finds every pledge on their account, with what became of it', mine.get(b5) == 'released' and mine.get(pb) == 'honoured' and mine.get(b4) == 'honoured', mine)
c, r = call('bounty', {**BP, 'target': PT5, 'amount': 90}, sp); b6 = r['bounty']['id']
c, r = call('bounty/%s/unpledge' % b6, {}, sp); c2, r2 = call('bounty/' + b6)
check('a bounty whose only pledge is withdrawn is closed', c == 200 and r['status'] == 'cancelled' and r2['status'] == 'cancelled' and r2['pledged'] == 0, r2)
c, r = take(e1, PT5, b6); check('and cannot be taken', c == 409, r)
m2 = call('money')[1]; check('nothing is left promised on bounties that have closed', m2['pledged'] == m0['pledged'], (m0['pledged'], m2['pledged']))
a_ = audit(adm); check('the ledger and the records agree at the end', a_.get('ok') is True, a_)
done()
