# fills a THROWAWAY table with sample accounts, submitted problems with upvotes, bounties of both kinds, pledges (standing, called, honoured),
# cases, a panel, votes and an award, so that every platform page has something to show. nothing in it is real: every name says "sample", the money is simulated, and the table is deleted afterwards.
#
# needs the same test server as the platform tests (see _api.py): a table with "test" in its name, MAIL_MODE=test, port 4849.
# start that server WITHOUT CALL_MS and LEASE_MS, or the called pledge lapses and the taken bounties are freed within seconds.
#   python3 tests/demo_seed.py        prints one JSON line: the session tokens of the sample accounts and the ids of what it made
#
# every sample account has the password in _api.PW; their addresses end in a number that changes with each run.
import json
from _api import call, account, admin, PW

def must(c, r):
    assert c == 200, (c, r)
    return r

def person(tag, name, kind, **profile):
    email, tok = account(tag, name, kind)
    if profile: must(*call('profile', profile, tok))
    return email, tok

def paid(r, tok, method='demo'):                      # pay the payment a request just made
    if r.get('payment'): must(*call('payment/%s/pay' % r['payment']['id'], {'method': method}, tok))
    return r

def case(tok, target, bounty, approach, deliverable, verification):
    return must(*call('case', {'target': target, 'bounty': bounty, 'approach': approach, 'deliverable': deliverable, 'verification': verification, 'agree': True}, tok))['id']

def step(tok, cid, status, text): return must(*call('case/%s/event' % cid, {'status': status, 'text': text}, tok))

adm = admin('Fund staff (sample)')

em_sp, sp = person('foundation', 'Sample Foundation', 'sponsor', affiliation='Sample Foundation', org='Sample Foundation', org_kind='foundation', fields=[23], listed=True)
em_dn, dn = person('donor', 'A. Donor (sample)', 'sponsor', listed=True)
em_wk, wk = person('engineer', 'E. Engineer (sample)', 'fde', affiliation='Sample University', skills='python, statistics, data cleaning, pipelines that rerun', fields=[23, 17], listed=True,
                   payee={'type': 'institution', 'name': 'Sample University, Department of Environmental Science', 'country': 'CH'})
em_w2, w2 = person('analyst', 'S. Analyst (sample)', 'fde', skills='meta-analysis, R, education research', fields=[17, 33], listed=True, payee={'type': 'individual', 'name': 'S. Analyst (sample)', 'country': 'DE'})
em_by, by = person('researcher', 'R. Researcher (sample)', 'scholar', affiliation='Sample University', position='associate professor', fields=[17], listed=True)
em_r1, r1 = person('reviewer1', 'First Reviewer (sample)', 'scholar', affiliation='Sample Institute', fields=[23], listed=True)
em_r2, r2 = person('reviewer2', 'Second Reviewer (sample)', 'scholar', affiliation='Another Sample University', fields=[23], listed=True)
for e in (em_r1, em_r2): must(*call('admin/role', {'email': e, 'reviewer': True}, adm))

# ---- a fund bounty, from the first gift to the award ----
T1 = 'problem:441001928709'
b1 = paid(must(*call('bounty', {'target': T1, 'kind': 'fund', 'amount': 5000, 'agree': True,
                                 'title': 'One open dataset of the published measurements, in common units',
                                 'criteria': 'A public dataset that brings the published measurements to common units and size classes, the code that builds it, and a script that rebuilds the summary table from the raw sources.'}, sp)), sp)['bounty']['id']
paid(must(*call('bounty/%s/add' % b1, {'amount': 1000, 'anonymous': False, 'agree': True}, dn)), dn)
paid(must(*call('bounty/%s/add' % b1, {'amount': 250, 'anonymous': True, 'agree': True}, by)), by)
c1 = case(wk, T1, b1, 'Collect the published measurement tables, map every unit and size class to one scheme, and record each conversion.',
          'The dataset, the build code and a short write-up of what could not be reconciled.', 'A script that rebuilds the summary table from the raw sources; anyone can run it.')
step(wk, c1, 'in progress', 'Sample step: the source tables are collected and the unit map is drafted.')
step(wk, c1, 'result submitted', 'Sample step: dataset, build code and check script are published. The check rebuilds the summary table from the raw sources.')
step(adm, c1, 'in review', 'Passed to a panel of two reviewers appointed by the fund.')
for e in (em_r1, em_r2): must(*call('admin/case/%s/panel' % c1, {'email': e}, adm))
must(*call('case/%s/vote' % c1, {'verdict': 'accept', 'conflict': False, 'note': 'I ran the check script on the released files and got the stated summary table.'}, r1))
a1 = must(*call('case/%s/vote' % c1, {'verdict': 'accept', 'conflict': False, 'note': 'I compared forty converted values against the source papers by hand; all agreed.'}, r2))['award']

# ---- a commissioned case, waiting for its buyer to decide ----
T2 = 'problem:436784933114'
b2 = paid(must(*call('bounty', {'target': T2, 'kind': 'commission', 'amount': 2500, 'agree': True,
                                 'title': 'The same analysis, extended to studies published since',
                                 'criteria': 'The study list extended to later work, the pooled estimate rerun with heterogeneity reported, and the code and data so that it reruns.'}, by)), by)['bounty']['id']
c2 = case(w2, T2, b2, 'Search for later studies, apply the original inclusion rules, and rerun the pooled model.', 'The extended study list, the analysis code and a write-up.', 'One command that reruns the analysis from the study list.')
step(w2, c2, 'in progress', 'Sample step: the search is done and the inclusion rules are applied.')
step(w2, c2, 'result submitted', 'Sample step: study list, code and write-up are published; the analysis reruns from one command.')

# ---- an open fund bounty nobody has taken, one waiting for a bank transfer, a prepaid balance, and a gift to the pool ----
b3 = paid(must(*call('bounty', {'target': 'problem:432073370810', 'kind': 'fund', 'amount': 1500, 'agree': True,
                                 'title': 'A benchmark of when these methods recover a known effect',
                                 'criteria': 'Simulated data with known effects, the methods run on it, and a scorer anyone can rerun.'}, sp)), sp)['bounty']['id']
r4 = must(*call('bounty', {'target': 'problem:439110916315', 'kind': 'fund', 'amount': 2000, 'agree': True,
                            'title': 'An independent rerun of the comparison on new data',
                            'criteria': 'The comparison repeated on data the original study did not use, with code that reruns.'}, dn))
paid(r4, dn, 'invoice')
paid(must(*call('topup', {'amount': 500}, by)), by)
paid(must(*call('give', {'amount': 400, 'agree': True}, dn)), dn)

# ---- a problem someone submitted themselves: upvoted, with pledges standing behind it and nobody on it yet ----
q1 = must(*call('ask', {'statement': 'How often is a problem that a paper calls open already solved by the time someone reads it?', 'field': 17, 'relation': 'need', 'links': [], 'agree': True,
                        'context': 'Maps of open problems go stale. Nobody has measured how fast, or whether it differs by field.',
                        'done': 'A sample of a few hundred stated problems checked by hand, the share already solved, and the method, so that anyone can repeat it on another sample.'}, by))['id']
for i in range(4): must(*call('vote', {'target': 'ask:' + q1, 'on': True, 'cid': ('%02x' % (i + 1)) * 16}))
for t in (wk, w2, sp): must(*call('vote', {'target': 'ask:' + q1, 'on': True}, t))
q2 = must(*call('ask', {'statement': 'Is there a public benchmark that tells apart a data pipeline that reruns from one that only ran once?', 'field': 17, 'relation': 'mine', 'links': [], 'agree': True,
                        'context': 'Reviewers are asked to check that a result reruns, and have nothing to check it against.', 'done': ''}, wk))['id']
must(*call('vote', {'target': 'ask:' + q2, 'on': True}, by))
b5 = must(*call('bounty', {'target': 'ask:' + q1, 'kind': 'fund', 'pledge': True, 'amount': 2000, 'agree': True, 'title': 'A hand-checked sample of two hundred stated problems',
                           'criteria': 'Two hundred stated problems drawn at random, each checked against the later literature, with the list, the verdicts and the search notes published.'}, sp))['bounty']['id']
must(*call('bounty/%s/pledge' % b5, {'amount': 500, 'agree': True}, dn))

# ---- a bounty that stood on pledges, whose result a panel accepted: the pledges are called, one is paid and one is still due ----
T6 = 'problem:321514080111'
b6 = must(*call('bounty', {'target': T6, 'kind': 'fund', 'pledge': True, 'amount': 1000, 'agree': True, 'title': 'The same test on regions the study did not cover',
                           'criteria': 'The comparison repeated for three regions outside the original study, with the data sources named and code that reruns.'}, sp))['bounty']['id']
must(*call('bounty/%s/pledge' % b6, {'amount': 1500, 'agree': True}, dn))
c6 = case(w2, T6, b6, 'Take three regions with public occurrence data, build the same backgrounds, and rerun the comparison.', 'The three analyses, their code, and a note on what differed.', 'One command per region that reruns the analysis.')
step(w2, c6, 'in progress', 'Sample step: data for the three regions is assembled.')
step(w2, c6, 'result submitted', 'Sample step: the three analyses, their code and the note are published.')
step(adm, c6, 'in review', 'Passed to a panel of two reviewers appointed by the fund.')
for e in (em_r1, em_r2): must(*call('admin/case/%s/panel' % c6, {'email': e}, adm))
must(*call('case/%s/vote' % c6, {'verdict': 'accept', 'conflict': False, 'note': 'I reran one region from the published command and got the stated comparison.'}, r1))
must(*call('case/%s/vote' % c6, {'verdict': 'accept', 'conflict': False, 'note': 'I checked the data sources named for the other two regions; they are public and match.'}, r2))
must(*call('payment/%s/pay' % must(*call('bounty/' + b6, token=sp))['my_pledge']['payment'], {'method': 'demo'}, sp))      # the foundation honours its pledge; the donor's is still due
due = must(*call('bounty/' + b6, token=dn))['my_pledge']['payment']

uid = lambda tok: must(*call('me', token=tok))['user']['uid']
print(json.dumps({'tokens': {'admin': adm, 'foundation': sp, 'donor': dn, 'engineer': wk, 'analyst': w2, 'researcher': by, 'reviewer1': r1, 'reviewer2': r2},
                  'bounties': {'fund': b1, 'commission': b2, 'open': b3, 'transfer': r4['bounty']['id']}, 'payments': {'transfer': r4['payment']['id']},
                  'cases': {'fund': c1, 'commission': c2, 'collecting': c6}, 'award': a1, 'uids': {'engineer': uid(wk), 'foundation': uid(sp), 'donor': uid(dn)},
                  'asks': {'top': q1, 'second': q2}, 'pledged': {'standing': b5, 'collecting': b6}, 'due': due}))
