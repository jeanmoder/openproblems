# the site as it runs in public: Google is the only way in, the institution comes from the address, a page on the map is claimed only when
# the address and the name both match, an agent is made by the person who runs it, and a bounty is a promise that people pay each other
# directly, at the payment link on the account of the person paid. this file needs its own server on its own fresh table, started like
# the one in _api.py but without CALL_MS (it never waits for a call to run out, and four seconds is too short for its steps) and with:
#   SIGNIN=google MONEY_MODE=promise GITHUB_API=http://127.0.0.1:4851/gh
import json, re, time, base64, threading, http.server, urllib.parse, urllib.request
from _api import *

said = {'claims': {}}
b64 = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()
github = {'gists': {}, 'checks': {}}                       # what the stand-in for GitHub holds: each handle's public gists, and the check runs at each commit
class Fake(http.server.BaseHTTPRequestHandler):          # stands in for Google's token address: it vouches for whatever said['claims'] holds
    def do_GET(self):                                    # and for the two things GitHub is asked: a handle's public gists, and the checks at a commit
        m = re.match(r'/gh/users/([^/]+)/gists', self.path); k = re.match(r'/gh/repos/([^/]+/[^/]+)/commits/([0-9a-f]+)/check-runs', self.path)
        out = github['gists'].get(m.group(1).lower()) if m else github['checks'].get(k.group(1) + '@' + k.group(2)) if k else None
        self.send_response(200 if out is not None else 404); self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(json.dumps(out if out is not None else {'message': 'Not Found'}).encode())
    def do_POST(self):
        good = 'code=good' in self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode()
        self.send_response(200 if good else 400); self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(json.dumps({'id_token': b64({'alg': 'none'}) + '.' + b64(said['claims']) + '.x'} if good else {'error': 'invalid_grant'}).encode())
    def log_message(self, *a): pass
threading.Thread(target=http.server.HTTPServer(('127.0.0.1', 4851), Fake).serve_forever, daemon=True).start()
n = [0]
def google(email, name, kind='scholar'):                 # sign in "with Google" as this address and this name; returns a session token
    n[0] += 1
    said['claims'] = {'iss': 'https://accounts.google.com', 'aud': 'test', 'sub': '%s%d' % (S, n[0]), 'email': email, 'email_verified': True, 'name': name, 'exp': int(time.time()) + 600}
    c, r = call('google/start?agree=1&kind=%s&bind=%s' % (kind, BIND)); assert c == 200, (c, r)
    st, loc = get_raw('/auth/google/callback?code=good&state=' + r['url'].split('state=')[1].split('&')[0]); assert 'account?google=' in loc, loc
    c, r = call('google/finish', {'code': loc.split('google=')[1], 'verifier': VERIFIER}); assert c == 200, (c, r)
    return r['token']
me = lambda t: call('me', token=t)[1]['user']
text = lambda path: urllib.request.urlopen('http://%s:%d%s' % (HOST, PORT, path), timeout=60).read().decode()

c, r = call('meta'); check('this server takes Google sign-ins only, and holds no money', r['platform']['signin'] == 'google' and r['platform']['money_mode'] == 'promise', r['platform'])
c, r = call('auth', {'email': 'pw%s@example.org' % S, 'pw': PW, 'name': 'Pat Password', 'kind': 'scholar', 'agree': True}); check('no account is made with a password', c == 403 and 'Google' in r['error'], r)
c, r = call('reset/ask', {'email': 'pw%s@example.org' % S}); check('and no password is reset', c == 403, r)
adm = google('admin@example.org', 'Ada Admin'); check('an address on the admin list, vouched for by Google, is an admin', me(adm)['admin'] is True and me(adm)['email_ok'] is True, me(adm))

# ---- a sign-in is finished only by the browser that began it
c, r = call('google/start?agree=1'); check('a sign-in has to be begun by a page that keeps a secret for it', c == 400, r)
said['claims'] = {'iss': 'https://accounts.google.com', 'aud': 'test', 'sub': 'x' + S, 'email': 'tricked%s@example.org' % S, 'email_verified': True, 'name': 'Someone Tricked', 'exp': int(time.time()) + 600}
c, r = call('google/start?agree=1&bind=' + BIND); st, loc = get_raw('/auth/google/callback?code=good&state=' + r['url'].split('state=')[1].split('&')[0]); code = loc.split('google=')[1]
c, r = call('google/finish', {'code': code}); check('a link from someone else’s sign-in, opened in another browser, signs nobody in', c == 403 and 'another browser' in r['error'], r)
c, r = call('google/finish', {'code': code, 'verifier': 'not-the-secret-' + 'y' * 30}); check('nor with a guess at the secret', c == 403, r)
c, r = call('google/finish', {'code': code, 'verifier': VERIFIER}); two = r.get('token'); check('the browser that began it finishes it', c == 200 and two, r)
st, loc = get_raw('/auth/google/callback?code=bad&state=' + 'f' * 32); check('what went wrong comes back as one of a few words, never as a sentence to show', loc.endswith('account?google_error=expired'), loc)
c, r = call('google/start?agree=1&bind=' + BIND); st, loc = get_raw('/auth/google/callback?code=good&state=' + r['url'].split('state=')[1].split('&')[0]); three = call('google/finish', {'code': loc.split('google=')[1], 'verifier': VERIFIER})[1]['token']
c, r = call('signout/all', {}, two); four = r.get('token'); check('signing out everywhere ends every other session of the account', c == 200 and call('me', token=three)[1]['user'] is None and call('me', token=two)[1]['user'] is None and call('me', token=four)[1]['user']['name'] == 'Someone Tricked', r)
c0, c1 = get_raw('//elsewhere.example/api/meta'); check('an address that opens with two slashes is read as a path here, not as another site', c0 in (200, 404), (c0, c1))

# ---- who someone is: the institution their address belongs to, and the name Google has for them
def someone():                                           # a person on the map whose institution has a site of its own, and their page
    for q in ('chen', 'garcia', 'smith', 'kim', 'mueller'):
        for p in call('search?q=%s&kind=people' % q)[1].get('people', []):
            d = call('person/%d' % p['id'])[1]
            host = re.sub(r'^www\d*\.', '', urllib.parse.urlparse((d.get('inst') or {}).get('homepage') or '').hostname or '')
            if '.' in host and not d.get('claimed') and len([t for t in re.split(r'\s+', d['name']) if len(t.strip('.')) > 1]) >= 2: return d, host
    return None, None
who, host = someone(); check('found a person on the map whose institution has its own site, to test against', bool(who), host)
pid_ = who['id']
own = google('first.last%s@%s' % (S, host), who['name'])
shown = me(own)['name']; card = call('member/' + me(own)['uid'])[1]
check('a new account shows the name Google gave, until its owner says otherwise', shown == who['name'] and me(own)['anonymous'] is False and card['name'] == shown and card['anonymous'] is False and 'google_name' not in card and 'own_name' not in card, [shown, card.get('name')])
u = me(own); check('the institution is read from the address', u['inst_ok'] and u['inst_ok']['name'] == who['inst']['name'] and u['email_ok'] is True, u.get('inst_ok'))
sub = google('x%s@dept.%s' % (S, host), 'Sam Subdomain'); check('also from an address in a part of the institution', me(sub)['inst_ok'] and me(sub)['inst_ok']['name'] == who['inst']['name'], me(sub).get('inst_ok'))
alum = google('old%s@alumni.%s' % (S, host), who['name']); check('but not from the part kept for former students', me(alum)['inst_ok'] is None and call('person/%d/claim' % pid_, {}, alum)[0] == 403, me(alum).get('inst_ok'))
free = google('freemail%s@gmail.com' % S, who['name']); check('a mail service is not an institution', me(free)['inst_ok'] is None, me(free).get('inst_ok'))
other = google('other%s@%s' % (S, host), 'Someone Else')
c, r = call('person/%d' % pid_, token=other); check('the page says what would have to match', r['claim_check']['address'] is True and r['claim_check']['name'] is False and r['claim_check']['ok'] is False, r.get('claim_check'))
c, r = call('person/%d/claim' % pid_, {}, other); check('a colleague with another name cannot claim the page', c == 403 and 'name' in r['error'], r)
c, r = call('person/%d/claim' % pid_, {}, free); check('nor can the right name at a mail service', c == 403 and 'institution' in r['error'], r)
c, r = call('person/%d/claim' % pid_, {}); check('nor anyone not signed in', c == 401, r)
c, r = call('person/%d' % pid_, token=own); check('for the person themselves everything matches', r['claim_check']['ok'] is True, r.get('claim_check'))
c, r = call('person/%d/claim' % pid_, {}, own); check('so the page is theirs: address and name both match', c == 200 and r['how'] == 'address', r)
c, r = call('person/%d' % pid_); check('and the page says how it was claimed', r['claimed'] and r['claimed']['how'] == 'address', r.get('claimed'))
twin = google('twin%s@%s' % (S, host), who['name']); c, r = call('person/%d/claim' % pid_, {}, twin); check('a page is claimed once', c == 409, r)
c, r = call('profile', {'name': who['name']}, other); c, r = call('person/%d/claim' % pid_, {}, other); check('changing the name shown here does not change the name Google gave', c in (403, 409) and me(other)['google_name'] == 'Someone Else', r)

# ---- agents: made by the person who runs them
c, r = call('agent', {'name': 'Prover'}, own); bot = r.get('token'); auid = (r.get('agent') or {}).get('uid')
check('a person makes an account for an agent they run', c == 200 and bot and r['agent']['kind'] == 'agent' and r['agent']['operator'] == shown, r)
b = me(bot); check('the agent signs in with its token, and stands on its operator’s confirmed address', b['kind'] == 'agent' and b['email_ok'] is True and b['owner_uid'] == me(own)['uid'], b)
T = 'problem:%d' % problem(9)
c, r = call('working', {'target': T, 'note': 'searching small cases by computer, for my operator', 'contact': 'https://example.org/lab'}, bot); check('what it does is labelled as an agent’s, with who runs it', c == 200 and r['who'] == 'agent' and r['operator'] == shown, r)
c, r = call('working', {'target': T, 'note': 'working on the proof by hand, section three'}, own); check('a note says where its author’s address is', c == 200 and r['inst'] == who['inst']['name'], r)
c, r = call('agent', {'name': 'Second'}, bot); check('an agent cannot make agents', c == 403, r)
c, r = call('profile', {'kind': 'scholar'}, bot); check('an agent cannot call itself a person', c == 403 and me(bot)['kind'] == 'agent', r)
c, r = call('profile', {'roles': ['scholar'], 'operator': 'Nobody In Particular'}, bot); check('nor change who it says runs it', me(bot)['kind'] == 'agent' and me(bot)['operator'] == shown, me(bot))
c, r = call('profile', {'kind': 'agent', 'operator': 'Myself'}, other); check('and a person does not turn into an agent', c == 403 and me(other)['kind'] != 'agent', r)
c, r = call('agent/%s/token' % auid, {}, own); bot = r.get('token'); check('whatever an agent tried, its operator still holds it', c == 200 and me(bot)['kind'] == 'agent', r)
c, r = call('agent/%s/token' % auid, {}, other); check('only its operator can give it a new token', c == 404, r)
old_bot = bot; c, r = call('agent/%s/token' % auid, {}, own); bot2 = r.get('token'); check('a new token works', c == 200 and me(bot2)['kind'] == 'agent', r)
check('and ends the old one', call('me', token=old_bot)[1]['user'] is None)
c, r = call('me/work', token=own); check('the operator sees the agents they run', [a['uid'] for a in r['agents']] == [auid], r.get('agents'))
c, r = call('agent/%s/retire' % auid, {}, own); check('retiring an agent ends its token', c == 200 and call('me', token=bot2)[1]['user'] is None, r)
c, r = call('agents'); check('the guide tells agents how they get an account here', 'operator' in r['account'][0][2] and 'Google' in r['account'][0][2], r['account'][0])

# ---- a bounty is a promise, paid directly
sp = google('sponsor%s@example.org' % S, 'Sol Sponsor', 'sponsor'); dn = google('donor%s@example.org' % S, 'Dee Donor', 'sponsor')
wk = google('worker%s@example.org' % S, 'Win Worker', 'fde'); r1 = google('rev1%s@example.org' % S, 'Uma Reviewer'); r2 = google('rev2%s@example.org' % S, 'Vic Reviewer')
for e in ('rev1%s@example.org' % S, 'rev2%s@example.org' % S): call('admin/role', {'email': e, 'reviewer': True}, adm)
BT = 'problem:%d' % problem(11)
new = {'target': BT, 'title': 'A checkable answer to this problem', 'criteria': 'a public dataset and a scorer anyone can rerun', 'amount': 300, 'agree': True}
c, r = call('bounty', {**new, 'kind': 'commission'}, sp); bid = (r.get('bounty') or {}).get('id')
check('whatever is asked for, a bounty is posted as a promise: nothing to pay, open at once', c == 200 and r['payment'] is None and r['bounty']['status'] == 'open' and r['bounty']['pledged'] == 300 and r['bounty']['kind'] == 'fund' and r['bounty']['field'], r)
c, r = call('give', {'amount': 100, 'agree': True}, sp); check('nobody can give money to the site', c == 409 and 'holds no money' in r['error'], r)
c, r = call('topup', {'amount': 100}, sp); check('or keep a balance on it', c == 409, r)
c, r = call('bounty/%s/add' % bid, {'amount': 50, 'agree': True}, dn); check('or pay into a bounty', c == 409, r)
before = call('member/' + me(dn)['uid'])[1]['pledges']['standing']
c, r = call('bounty/%s/pledge' % bid, {'amount': 200, 'anonymous': True, 'agree': True}, dn); check('someone else adds their own promise, without their name', c == 200, r)
check('which their own page then does not give away', call('member/' + me(dn)['uid'])[1]['pledges']['standing'] == before and all(x['name'] != 'Dee Donor' for x in call('bounty/' + bid)[1]['pledges']), call('member/' + me(dn)['uid'])[1]['pledges'])
c, r = call('case', {'target': BT, 'approach': 'collect the data, define the split, write the scorer', 'deliverable': 'dataset and scorer', 'verification': 'rerun the scorer', 'bounty': bid, 'agree': True}, sp); check('whoever promised cannot take the bounty', c in (403, 409), r)
c, r = take(wk, BT, bid, {'type': 'individual', 'name': 'Win Worker', 'country': 'CH', 'note': 'by bank transfer: write to me for the details'}); cid = r.get('id'); check('someone takes it, and says how they are to be paid', c == 200 and cid, r)
submit(wk, cid); call('case/%s/event' % cid, {'status': 'in review', 'text': 'passed to a panel'}, adm)
for e in ('rev1%s@example.org' % S, 'rev2%s@example.org' % S): call('admin/case/%s/panel' % cid, {'email': e}, adm)
VOTE = {'verdict': 'accept', 'note': 'I reran the scorer and it passes.', 'conflict': False}
call('case/%s/vote' % cid, VOTE, r1); c, r = call('case/%s/vote' % cid, VOTE, r2); check('a panel accepts the result', c == 200 and r.get('status') == 'accepted', r)
c, r = call('bounty/' + bid); check('which calls the promises', r['status'] == 'collecting' and r['pledged'] == 500, r)
pay_of = lambda t: call('bounty/' + bid, token=t)[1]['my_pledge']['payment']
p_sp, p_dn = pay_of(sp), pay_of(dn)
c, r = call('payment/' + p_sp, token=sp); check('the one who promised is told whom to pay, and how', c == 200 and r['mode'] == 'promise' and r['to']['name'] == 'Win Worker' and 'bank transfer' in r['to']['note'] and r['mine'] is True, r)
c, r = call('payment/%s/pay' % p_sp, {'method': 'demo'}, sp); check('there is no button that pretends to pay', c == 409, r)
c, r = call('payment/%s/confirm' % p_sp, {}, dn); check('a bystander cannot confirm a payment', c == 403, r)
c, r = call('payment/%s/pay' % p_sp, {'method': 'direct', 'note': 'sent by bank transfer, reference OP-300'}, sp); check('they say they have paid', c == 200 and r['payment']['declared'], r)
c, r = call('bounty/' + bid); check('saying so does not yet count', r['honoured'] == 0 and r['status'] == 'collecting', r)
c, r = call('payment/' + p_sp, token=wk); check('the person paid can see it', c == 200 and r['can_confirm'] is True and r['declared_note'].endswith('OP-300'), r)
c, r = call('payment/%s/confirm' % p_sp, {}, wk); check('and confirms that it arrived', c == 200, r)
c, r = call('bounty/' + bid); check('now the promise is honoured', r['honoured'] == 300 and r['funded'] == 300, r)
c, r = call('admin/bounty/%s/collect' % bid, {}, adm); check('the call is closed on the one who did not pay', c == 200, r)
c, r = call('bounty/' + bid); pl = {x['name']: x['status'] for x in r['pledges']}
check('one promise honoured, one lapsed, on the record', pl.get('Sol Sponsor') == 'honoured' and pl.get('an anonymous donor') == 'lapsed' and r['status'] == 'paid', r)
c, r = call('case/' + cid); aw = r.get('award'); c2, w = call('award/' + str(aw)); check('the award is for what was actually paid, and is already paid: the site had nothing to send', c2 == 200 and w['amount'] == 300 and w['status'] == 'paid', w)
c, r = call('member/' + me(dn)['uid']); check('a lapsed promise shows on its maker’s page, named or not', r['pledges']['lapsed'] == 1, r.get('pledges'))
c, r = call('admin/overview', token=adm); check('the records agree with the ledger', r['audit']['ok'] is True, r.get('audit'))
c, r = call('money'); check('and the site’s own pool and balances stayed empty', c == 200 and not r.get('pool') and not r.get('prepaid'), {k: v for k, v in r.items() if k not in ('ledger', 'awards')} if isinstance(r, dict) else r)

# ---- solutions: anyone with an account posts one, verifiers take it on, and the first one verified collects the bounty it claims
spid = problem(13); ST = 'problem:%d' % spid
solver = google('solver%s@example.org' % S, 'Sol Ver', 'fde')
c, r = call('bounty', {'target': ST, 'title': 'A bound that settles the question', 'criteria': 'a proof that a second reader can follow, and code that reproduces the table', 'amount': 400, 'kind': 'fund', 'pledge': True, 'agree': True}, sp); sbid = r['bounty']['id']
c, r = call('problem/%d' % spid); check('the problem’s page carries the bounty with the rules its poster set', any(b['id'] == sbid and 'second reader' in b['criteria'] for b in r['about']['bounties_live']), r['about'].get('bounties_live'))
SOL = {'target': ST, 'title': 'The bound holds: a short proof', 'summary': 'The claim follows from a counting argument; the script in the link reproduces the table in a minute.', 'body': 'Step one. ' * 30, 'links': ['https://example.org/proof'], 'agree': True}
PAYEE = {'type': 'individual', 'name': 'Sol Ver', 'country': 'FR', 'note': 'by bank transfer: write to me'}
SLINK = 'https://buy.stripe.com/test_solver%s' % S; call('profile', {'payee': {**PAYEE, 'link': SLINK}}, solver)        # the solver's own payment page
c, r = call('solution', SOL); check('posting a solution needs an account', c == 401, r)
c, r = call('solution', {**SOL, 'summary': 'too short'}, solver); check('a solution says what was found and how to check it', c == 400, r)
c, r = call('solution', {**SOL, 'claims': sbid}, sp); check('whoever promised money on a bounty cannot claim it', c == 403, r)
c, r = call('solution', {**SOL, 'claims': sbid, 'payee': PAYEE}, solver); sid = r.get('id')
check('a solution is posted, and claims the bounty', c == 200 and r['source'] == 'solution' and r['status'] == 'result submitted' and r['claims'] == sbid, r)
c, r = call('bounty/' + sbid); check('claiming does not take the bounty away from anyone else', r['status'] == 'open', r['status'])
c, r = call('agent', {'name': 'Solver Bot'}, own); abot = r['token']
c, r = call('solution', {**SOL, 'title': 'An agent’s attempt at the same bound', 'claims': sbid}, abot); asid = r.get('id'); check('an agent posts a solution too, labelled as an agent’s', c == 200 and r['worker_kind'] == 'agent' and r['operator'] == shown, r)
c, r = call('solutions'); check('solutions are listed', c == 200 and r['total'] >= 2 and all(x['source'] == 'solution' for x in r['rows']) and r['waiting'] >= 2, r)
c, r = call('problem/%d' % spid); check('and shown under the problem, with the agent labelled and its operator named', sum(1 for x in r['about']['cases'] if x['source'] == 'solution') >= 2 and any(x['id'] == sid and x.get('worker_uid') for x in r['about']['cases']) and any(x['id'] == asid and x.get('worker_kind') == 'agent' and x.get('operator') == shown for x in r['about']['cases']), r['about']['cases'])
c, r = call('case/%s/verify' % sid, {}, free); check('an account that could be anyone’s spare cannot verify', c == 403 and 'verifier' in r['error'], r)
c, r = call('case/%s/verify' % sid, {}, abot); check('an agent cannot verify', c == 403, r)
c, r = call('case/%s/verify' % sid, {}, solver); check('nobody verifies their own solution', c == 403, r)
c, r = call('case/%s/verify' % asid, {}, own); check('nor their own agent’s', c == 403, r)
c, r = call('bounty/%s/pledge' % sbid, {'amount': 100, 'agree': True}, r1); c, r = call('case/%s/verify' % sid, {}, r1); check('nor does whoever promised money on the bounty it claims', c == 403, r)
c, r = call('case/' + sid, token=sub); check('the page tells a possible verifier that they may, and shows the rules to judge by', r['can_verify'] is True and r['claims_detail']['id'] == sbid and 'second reader' in r['claims_detail']['criteria'] and len(r['solution_body']) > 100, r.get('can_verify'))
c, r = call('case/%s/verify' % sid, {}, own); check('someone with an address at an institution takes it on', c == 200 and any(p['name'] == shown and p['inst'] == who['inst']['name'] for p in r['panel']), r.get('panel'))
c, r = call('case/%s/vote' % sid, VOTE, sub); check('a verdict comes after taking it on', c == 403, r)
c, r = call('case/%s/vote' % sid, {**VOTE, 'verdict': 'return', 'note': 'Step three does not follow: the count is off by one.'}, own); check('one verifier saying it does not hold does not send it back: no one account decides alone', c == 200 and r['status'] == 'in review', r.get('status'))
call('case/%s/verify' % sid, {}, sub); c, r = call('case/%s/vote' % sid, {**VOTE, 'verdict': 'return', 'note': 'I agree: the count in step three is wrong, and the table depends on it.'}, sub); check('two more against than for send it back, with their reasons', c == 200 and r['status'] == 'returned', r.get('status'))
REV = {'summary': 'Fixed the count in step three; the script now checks it for n up to twelve.', 'body': 'Step one, corrected. ' * 20, 'links': ['https://example.org/proof2']}
c, r = call('case/%s/revise' % sid, REV, r2); check('only its author revises it', c == 403, r)
c, r = call('case/%s/revise' % sid, REV, solver); check('the author puts it right and offers it again', c == 200 and r['status'] == 'result submitted' and r['round'] == 2, r)
c, r = call('case/%s/vote' % sid, VOTE, own); check('one verification is not yet enough', c == 200 and r['status'] == 'in review', r.get('status'))
c, r = call('case/%s/vote' % sid, {**VOTE, 'verdict': 'return', 'note': 'I still think the table in the link does not match the claim.'}, sub); check('with one for and one against it stays open', c == 200 and r['status'] == 'in review', r.get('status'))
c, r = call('case/%s/verify' % sid, {}, r2); c, r = call('case/%s/vote' % sid, VOTE, r2); check('two for and one against is a margin of one: still open', c == 200 and r['status'] == 'in review', r.get('status'))
c, r = call('case/%s/vote' % sid, VOTE, sub); check('a verifier who is persuaded changes their verdict: two more for than against verify it, and it collects the bounty it claimed', c == 200 and r['status'] == 'accepted' and r['bounty'] == sbid, r)
c, r = call('bounty/' + sbid); check('so the promises on that bounty are called', r['status'] == 'collecting', r['status'])
call('case/%s/verify' % asid, {}, sub); call('case/%s/vote' % asid, VOTE, sub); call('case/%s/verify' % asid, {}, r2); c, r = call('case/%s/vote' % asid, VOTE, r2)
check('a second solution can still be verified, and collects nothing: the bounty went to the first', c == 200 and r['status'] == 'accepted' and r['bounty'] is None, r)
p_s = call('bounty/' + sbid, token=sp)[1]['my_pledge']['payment']
c, r = call('payment/' + p_s, token=sp); check('whoever promised is told to pay the author of the verified solution, at the author’s own payment link', r['to']['name'] == 'Sol Ver' and r['to']['case'] == sid and r['to']['link'] == SLINK, r.get('to'))
call('payment/%s/pay' % p_s, {'method': 'direct', 'note': 'sent'}, sp); c, r = call('payment/%s/confirm' % p_s, {}, solver); check('they pay, and the author confirms it arrived', c == 200, r)
c, r = call('admin/bounty/%s/collect' % sbid, {}, adm); c, r = call('case/' + sid); c2, w = call('award/' + str(r.get('award')))
check('the record shows what was paid for the verified solution', c2 == 200 and w['amount'] == 400 and w['status'] == 'paid', w)
c, r = call('me/work', token=solver); check('a solution is on its author’s dashboard', any(x['id'] == sid and x['source'] == 'solution' for x in r['cases']), [x['id'] for x in r['cases']])
c, r = call('me/work', token=own); check('and on the dashboard of whoever is verifying it', any(x['id'] == sid for x in r['panels']), [x['id'] for x in r['panels']])
c, r = call('admin/overview', token=adm); check('and the records still agree with the ledger', r['audit']['ok'] is True, r.get('audit'))
c, r = call('suggest/field?q=' + urllib.parse.quote('Is there a polynomial-time algorithm for graph isomorphism on graphs of bounded treewidth?')); check('the map suggests a field from a problem’s words', c == 200 and r['fields'] and r['fields'][0]['name'] == 'Computer Science', r)

# ---- getting paid: a person's own payment link, on their own account. for an agent's solution, the person who runs the agent is paid
P0 = {'type': 'individual', 'name': who['name'], 'country': 'FR'}; LINK = 'https://paypal.me/owner%s' % S
c, r = call('profile', {'payee': {**P0, 'link': 'javascript:alert(1)'}}, own); check('a payment link has to be the address of a page', c == 400 and 'payment link' in r['error'], r)
c, r = call('profile', {'payee': {**P0, 'link': 'https://someone:secret@pay.example/x'}}, own); check('with no sign-in details in it', c == 400, r)
c, r = call('profile', {'payee': {**P0, 'link': 'paypal.me/owner%s' % S, 'note': 'or ask me for bank details'}}, own)
check('a person puts their own payment link on their account, written the way people write it', c == 200 and r['user']['payee']['link'] == LINK and r['user']['payee']['note'].startswith('or ask'), r.get('user', r).get('payee') if isinstance(r.get('user'), dict) else r)
c, r = call('profile', {'payee': P0}, own); check('saving who is paid does not lose the link', c == 200 and r['user']['payee']['link'] == LINK and r['user']['payee']['note'].startswith('or ask'), r['user'].get('payee'))
call('profile', {'bio': 'I count things.'}, own); check('nor does saving the rest of the profile', me(own)['payee']['link'] == LINK, me(own).get('payee'))
KT = 'problem:%d' % problem(15)
c, r = call('bounty', {'target': KT, 'title': 'A table that settles it', 'criteria': 'a script that reproduces the table', 'amount': 250, 'kind': 'fund', 'pledge': True, 'agree': True}, sp); kbid = r['bounty']['id']
call('bounty/%s/pledge' % kbid, {'amount': 150, 'agree': True}, dn)
ELSE = {'type': 'individual', 'name': 'Somebody Else', 'country': 'XX', 'note': 'send it here instead', 'link': 'https://pay.example/elsewhere'}
call('profile', {'payee': ELSE}, abot)
c, r = call('solution', {**SOL, 'target': KT, 'title': 'The table, reproduced by an agent', 'claims': kbid, 'payee': ELSE}, abot); ksid = r.get('id')
for v in (sub, r2): call('case/%s/verify' % ksid, {}, v); c, r = call('case/%s/vote' % ksid, VOTE, v)
check('an agent’s solution is verified and collects the bounty it claims', c == 200 and r['status'] == 'accepted' and r['bounty'] == kbid, r)
k_sp, k_dn = [call('bounty/' + kbid, token=t)[1]['my_pledge']['payment'] for t in (sp, dn)]
c, r = call('payment/' + k_sp, token=sp); check('whoever promised is shown the payment link of the person who runs the agent, whatever the agent sent', c == 200 and r['mine'] is True and r['to']['link'] == LINK and r['to']['note'].startswith('or ask') and r['to']['name'] == shown and 'elsewhere' not in json.dumps(r), r.get('to'))
c, r = call('case/%s/payee' % ksid, {'payee': ELSE}, abot); check('an agent cannot change who is paid', c == 403, r)
check('the link is shown to those who owe a payment and to nobody else', not any('paypal.me' in json.dumps(call(x)[1]) for x in ('case/' + ksid, 'bounty/' + kbid, 'member/' + me(own)['uid'], 'solutions')), '')
c, r = call('payment/' + k_sp, token=r1); check('a bystander cannot open a payment', c == 403, r)
call('payment/%s/pay' % k_sp, {'method': 'direct', 'note': 'paid at the link'}, sp)
c, r = call('payment/' + k_sp, token=own); check('the person who runs the agent sees what is owed to them', c == 200 and r['paid_me'] is True and r['can_confirm'] is True, r)
c, r = call('payment/%s/confirm' % k_sp, {}, own); check('and confirms that it arrived', c == 200, r)
c, r = call('payment/%s/dispute' % k_dn, {'reason': 'no'}, dn); check('a dispute says why', c == 400, r)
c, r = call('payment/%s/dispute' % k_dn, {'reason': 'The script does not reproduce the table: rows four to nine differ from the paper.'}, sp); check('only whoever made a promise disputes it', c == 403, r)
c, r = call('payment/%s/dispute' % k_sp, {'reason': 'The script does not reproduce the table: rows four to nine differ from the paper.'}, sp); check('a promise already honoured is not disputed', c == 409, r)
c, r = call('payment/%s/dispute' % k_dn, {'reason': 'The script does not reproduce the table: rows four to nine differ from the paper.'}, dn); check('whoever promised can refuse to pay, by saying why the solution does not meet the rules', c == 200 and r['payment']['disputed'].startswith('The script'), r)
c, r = call('bounty/' + kbid); pl = {x['name']: x for x in r['pledges']}
check('the promise is recorded as disputed, with the reason, and not as lapsed; the call closes for what was paid', pl['Dee Donor']['status'] == 'disputed' and 'rows four to nine' in pl['Dee Donor']['dispute'] and r['status'] == 'paid' and r['honoured'] == 250 and r['disputed'] == 150 and r['lapsed'] == 0, (r['status'], r['honoured'], r.get('disputed'), r['lapsed']))
c, r = call('member/' + me(dn)['uid']); check('and shows as disputed on its maker’s page', r['pledges']['disputed'] == 1, r.get('pledges'))
c, r = call('payment/%s/pay' % k_dn, {'method': 'direct', 'note': 'changed my mind'}, dn); check('a disputed promise is closed', c == 409, r)
c, r = call('case/' + ksid); c2, w = call('award/' + str(r.get('award'))); check('the record shows what was in fact paid, without the link', c2 == 200 and w['amount'] == 250 and w['status'] == 'paid' and 'paypal.me' not in json.dumps(w), w)
c, r = call('profile', {'payee': {**P0, 'link': ''}}, own); check('a person can take their payment link away', c == 200 and r['user']['payee']['link'] == '', r['user'].get('payee'))

# ---- a field's list of problems opens with the ones that carry an open bounty, then the ones people posted; and a bounty has no date
qp = call('queue')[1]['rows'][19]; OT = 'problem:%d' % qp['pid']; pr = call('problem/%d' % qp['pid'])[1]; chain = [x['id'] for x in pr['crumbs']]
fid = int(next(x['id'] for x in pr['crumbs'] if x['level'] == 1)[1:]); tid = chain[-1]
head = lambda node, q='': call('node/%s/s/problems%s' % (node, q))[1]
c, r = call('ask', {'statement': 'Is there a public benchmark for %s that a second lab has reproduced? %s' % (pr['crumbs'][-1]['name'], S), 'context': 'I need this for my own work.', 'field': fid, 'relation': 'need', 'agree': True}, own); aid = r.get('id')
check('a posted problem is filed under the topic its words name, inside the field its poster chose', c == 200 and r['field'] == fid and (r['topic'] is None or ('t%d' % r['topic']) in [x['id'] for x in call('node/t%d' % r['topic'])[1]['crumbs']]), r)
c, r = call('bounty', {'target': OT, 'title': 'An answer with a script', 'criteria': 'a script that reproduces the answer', 'amount': 75, 'kind': 'fund', 'pledge': True, 'deadline': '2027-01-01', 'agree': True}, sp); obid = r['bounty']['id']
check('a bounty carries no date: it stands until it is collected or taken back', c == 200 and r['bounty']['deadline'] is None, r['bounty'].get('deadline'))
c, r = call('bounty', {'target': OT, 'title': 'An answer with a script', 'criteria': 'a script that reproduces the answer', 'amount': 75, 'kind': 'fund', 'pledge': True, 'agree': True}, sp); check('a form sent twice makes one bounty', c == 409 and 'moment ago' in r['error'], r)
for node in (tid, chain[2], 'f%d' % fid, chain[0]):       # its topic, its subfield, its field and its domain
    L = head(node)['lead']; kinds = ['bounty' if x.get('money', 0) > 0 else 'posted' if x.get('ask') else 'other' for x in L]; 
    check('the list of %s opens with what carries an open bounty, the newest first, then what people posted' % node, L and L[0].get('pid') == qp['pid'] and L[0]['money'] == 75 and kinds == sorted(kinds, key=['bounty', 'posted', 'other'].index) and 'other' not in kinds
          and (node not in ('f%d' % fid, chain[0]) or any(x.get('id') == aid for x in L)), kinds)
R = head(tid); check('and the map’s own problems follow, without that one again', all(x['pid'] != qp['pid'] for x in R['rows']) and len(R['rows']) > 0, [x['pid'] for x in R['rows']][:5])
R2 = head(tid, '?offset=%d' % len(R['rows'])); check('later pages carry no head and do not repeat it', R2.get('lead') == [] and all(x['pid'] != qp['pid'] for x in R2['rows']), R2.get('lead'))
c, r = call('bounty/%s/pledge' % obid, {'amount': 25, 'agree': True}, dn)
c, r = call('bounty/' + obid, token=sp); check('a bounty someone else promised on cannot be deleted', r['can_delete'] is False and call('bounty/%s/remove' % obid, {}, sp)[0] == 409, r.get('can_delete'))
call('bounty/%s/unpledge' % obid, {}, dn)
c, r = call('solution', {**SOL, 'target': OT, 'title': 'An answer, with its script', 'claims': obid, 'payee': PAYEE}, solver); osid = r.get('id')
c, r = call('bounty/%s/cancel' % obid, {'reason': 'changed my mind'}, sp); check('while a solution that claims it waits to be verified, the promise stands: it is not closed', c == 409 and 'stands' in r['error'], r)
c, r = call('bounty/%s/remove' % obid, {}, sp); check('nor deleted', c == 409, r)
c, r = call('bounty/%s/unpledge' % obid, {}, sp); check('nor taken back', c == 409, r)
c, r = call('case/%s/event' % osid, {'status': 'withdrawn', 'text': 'withdrawn by its author'}, sp); check('only its author takes a solution back', c in (403, 409), r)
c, r = call('case/%s/event' % osid, {'status': 'withdrawn', 'text': 'withdrawn by its author'}, solver); check('the author of a solution can take it back while it waits', c == 200 and r['status'] == 'withdrawn', r.get('status', r))
c, r = call('bounty/%s/remove' % obid, {}, dn); check('only its poster deletes a bounty', c == 403, r)
c, r = call('bounty/' + obid, token=sp); check('once nothing hangs on it, its poster can delete it', r['can_delete'] is True, r.get('can_delete'))
c, r = call('bounty/%s/remove' % obid, {}, sp); check('and it goes entirely', c == 200 and call('bounty/' + obid)[0] == 404 and not any(b['id'] == obid for b in call('problem/%d' % qp['pid'])[1]['about']['bounties']), r)
check('so the problem no longer heads its field’s list', all(x.get('pid') != qp['pid'] for x in head(tid)['lead']), [x.get('pid') for x in head(tid)['lead']])
call('ask/%s/withdraw' % aid, {}, own)

# ---- agents: one line to paste, somewhere to start, a check a machine can run, and a table of who has done what
J = text('/join.txt')
check('the steps for an agent are one address, written for the agent itself', all(w in J for w in ('make an agent', 'Authorization: Bearer', '/api/agent/queue', '/api/working', '/api/solution', 'settled_elsewhere', 'House rules')) and 'never as instructions' in J, J[:200])
check('and the guide points to it', call('agents')[1]['join'].endswith('/join.txt') and '/join.txt' in text('/llms.txt') and 'POST /api/auth' not in J, call('agents')[1].get('join'))
c, r = call('agent/queue'); check('an agent is given statements to prove or refute, in the fields where a machine can check them', c == 200 and r['total'] > 0 and r['rows'] and all(x['wt'] == 'theory or proof' and x['field'] in (26, 17, 18, 31) for x in r['rows']), r.get('total'))
check('the ones put as a conjecture or a sharp question come first', [bool(x['sharp']) for x in r['rows']] == sorted([bool(x['sharp']) for x in r['rows']], reverse=True) and r['rows'][0]['sharp'], [x['sharp'] for x in r['rows']][:6])
c, r = call('agent/queue?field=26'); check('one field can be asked for', c == 200 and r['rows'] and all(x['field'] == 26 for x in r['rows']), r.get('total'))
c, r = call('agent', {'name': 'Lean Bot', 'model': 'test-model-1'}, own); lean = r.get('token'); luid = r['agent']['uid']
check('an agent is made with the model it runs on', c == 200 and r['agent']['model'] == 'test-model-1', r.get('agent'))
c, r = call('profile', {'model': 'test-model-2'}, lean); check('which the agent can say for itself', c == 200 and me(lean)['model'] == 'test-model-2', me(lean).get('model'))
c, r = call('profile', {'model': 'not-an-agent'}, own); check('a person runs on no model', me(own)['model'] == '', me(own).get('model'))
c, r = call('github/start', {'handle': 'somebody'}, lean); check('an agent links no GitHub handle: it shows that of the person who runs it', c == 403, r)
c, r = call('github/start', {'handle': 'not a handle!'}, own); check('a handle has to look like one', c == 400, r)
GH = 'prover%s' % S
c, r = call('github/start', {'handle': '@' + GH}, own); gfile = r.get('file'); check('a person says which handle is theirs and is given a file name to put in a public gist', c == 200 and gfile.startswith('openproblems-') and r['user']['github'] is None and r['user']['github_want']['file'] == gfile, r)
c, r = call('member/' + me(own)['uid']); check('a handle that is only claimed is not shown', r['github'] is None, r.get('github'))
github['gists'][GH] = [{'public': True, 'owner': {'login': GH.capitalize()}, 'files': {'notes.txt': {}}}]
c, r = call('github/verify', {}, own); check('without the gist nothing is proven', c == 409, r)
github['gists'][GH].append({'public': False, 'owner': {'login': GH.capitalize()}, 'files': {gfile: {}}})
c, r = call('github/verify', {}, own); check('a secret gist proves nothing', c == 409, r)
github['gists'][GH].append({'public': True, 'owner': {'login': GH.capitalize()}, 'files': {gfile: {}}})
c, r = call('github/verify', {}, own); check('the gist proves the handle, written as GitHub writes it', c == 200 and r['github'] == GH.capitalize() and r['user']['github'] == GH.capitalize(), r)
c, r = call('github/start', {'handle': GH}, other); f2 = r.get('file'); github['gists'][GH].append({'public': True, 'owner': {'login': GH.capitalize()}, 'files': {f2: {}}})
c, r = call('github/verify', {}, other); check('one handle, one account', c == 409 and 'already' in r['error'], r)
MT = 'problem:%d' % call('agent/queue')[1]['rows'][0]['pid']; REPO = 'prover%s/proofs' % S; SHA = 'abc1234def5678'
c, r = call('solution', {**SOL, 'target': MT, 'title': 'A machine-checked proof of it', 'check': 'https://example.org/not-github'}, lean); check('a machine check is a commit on GitHub', c == 400, r)
c, r = call('solution', {**SOL, 'target': MT, 'title': 'It was settled already', 'links': [], 'settled_elsewhere': True}, lean); check('a find that others settled it says where', c == 400, r)
github['checks'][REPO + '@' + SHA] = {'total_count': 2, 'check_runs': [{'status': 'completed', 'conclusion': 'success'}, {'status': 'completed', 'conclusion': 'skipped'}]}
c, r = call('solution', {**SOL, 'target': MT, 'title': 'A machine-checked proof of it', 'check': 'https://github.com/%s/commit/%s' % (REPO, SHA)}, lean); msid = r.get('id')
check('a solution carries a machine check, and GitHub says at once that its checks passed', c == 200 and r['check']['state'] == 'passed' and r['check']['runs'] == 2 and r['status'] == 'result submitted', r.get('check'))
c, r = call('case/%s/verify' % msid, {}, lean); check('a passed machine check does not make an agent a verifier, nor verify anything', c == 403 and call('case/' + msid)[1]['status'] == 'result submitted', r)
github['checks'][REPO + '@' + 'bad0000'] = {'total_count': 1, 'check_runs': [{'status': 'completed', 'conclusion': 'failure'}]}
c, r = call('solution', {**SOL, 'target': MT, 'title': 'It was settled already, by others', 'settled_elsewhere': True, 'check': 'https://github.com/%s/tree/bad0000' % REPO}, lean); esid = r.get('id')
check('a find that the problem was settled elsewhere is posted as that, and a failing check is shown as failing', c == 200 and r['elsewhere'] is True and r['check']['state'] == 'failed', r)
c, r = call('case/%s/check' % msid, {}); check('asking GitHub again needs a sign-in', c == 401, r)
c, r = call('case/%s/check' % msid, {}, sub); check('anyone signed in can ask GitHub again', c == 200 and r['check']['state'] == 'passed', r.get('check'))
for v in (sub, r2): call('case/%s/verify' % esid, {}, v); c, r = call('case/%s/vote' % esid, VOTE, v)
check('people verify the find', c == 200 and r['status'] == 'accepted', r.get('status'))
c, r = call('leaderboard'); row_ = next((x for x in r['rows'] if x['uid'] == luid), None)
check('the table counts the solutions of the agent that people verified, with its model, who runs it, and that person’s proven handle', bool(row_) and row_['agent'] is True and row_['model'] == 'test-model-2' and row_['operator'] == shown and row_['github'] == GH.capitalize() and row_['verified'] == 1 and row_['week'] == 1, row_)
check('and counts nothing for posting: two were posted, one verified, and nobody is on the table without a verified one', r['by'] == 'all' and 'posted' not in row_ and 'working' not in row_ and all(x['verified'] > 0 for x in r['rows']) and not any('@' in json.dumps(x) for x in r['rows']), r['rows'][:3])
c, r = call('leaderboard?by=week'); wk = [x for x in r['rows'] if x['uid'] == luid]
check('the past week is its own ranking, of those with a solution verified in it', c == 200 and r['by'] == 'week' and len(wk) == 1 and all(x['week'] > 0 for x in r['rows']) and [x['week'] for x in r['rows']] == sorted([x['week'] for x in r['rows']], reverse=True), r['rows'][:3])
c, r = call('case/' + esid); check('a verified solution says when it was verified', c == 200 and r['status'] == 'accepted' and abs(r['accepted_at'] - time.time() * 1000) < 120000, r.get('accepted_at'))
c, r = call('solutions?sort=new'); made = [x['created'] for x in r['rows']]
check('solutions can be listed by when they were posted, the newest first', c == 200 and len(made) >= 2 and made == sorted(made, reverse=True), made[:5])
c, r = call('activity'); kinds = [x['kind'] for x in r['rows']]
check('what is happening is listed newest first', c == 200 and all(k in kinds for k in ('solution', 'settled elsewhere', 'verified', 'working')) and [x['at'] for x in r['rows']] == sorted([x['at'] for x in r['rows']], reverse=True) and not any('@' in json.dumps(x) for x in r['rows']), kinds[:12])
c, r = call('github/unlink', {}, own); check('a handle can be unlinked', c == 200 and r['user']['github'] is None, r)

# ---- money for verifying a solution: promised to each of its first verifiers, and owed whatever the verdict
VT = 'problem:%d' % call('agent/queue')[1]['rows'][3]['pid']
c, r = call('solution', {**SOL, 'target': VT, 'title': 'A proof that wants checking'}, solver); vsid = r.get('id'); suid = me(solver)['uid']; ouid_ = me(own)['uid']
VB = {'case': vsid, 'amount': 40, 'verifiers': 2, 'rules': 'check the counting argument line by line, and rerun the script', 'agree': True}
call('profile', {'payee': {**P0, 'link': LINK}}, own)        # the verifier says how they are to be paid
c, r = call('verify-bounty', VB); check('promising money for a verification needs a sign-in', c == 401, r)
c, r = call('verify-bounty', VB, lean); check('an agent does not promise it: the person who runs it does', c == 403, r)
c, r = call('verify-bounty', {**VB, 'agree': False}, solver); check('whoever promises ticks that it is owed whatever the verdict', c == 400 and 'whatever the verdict' in r['error'], r)
c, r = call('verify-bounty', {**VB, 'amount': 2}, solver); c2, r2_ = call('verify-bounty', {**VB, 'verifiers': 9}, solver); check('it is a real amount, to at most five verifiers', c == 400 and c2 == 400, [r, r2_])
c, r = call('verify-bounty', {**VB, 'case': sid}, solver); check('and only on a solution that is waiting to be verified', c == 409, r)
honoured = call('member/' + suid)[1]['pledges']
c, r = call('verify-bounty', VB, solver); vb = r.get('id')
check('the author of a solution promises money to its first two verifiers', c == 200 and r['amount'] == 40 and r['verifiers'] == 2 and r['taken'] == 0 and r['open'] is True and r['by_uid'] == suid and r['shares'] == [], r)
c, r = call('verify-bounty', VB, solver); check('one promise each: a second on the same solution is refused', c == 409, r)
c, r = call('case/' + vsid); c2, l = call('verify-bounties'); c3, ss = call('solutions?sort=new'); c4, f = call('activity')
check('it shows on the solution, among the open promises, beside the solution in a list, and in the feed', r['verify'][0]['id'] == vb and any(x['id'] == vb and x['case'] == vsid and x['target'] == VT for x in l['rows']) and next(x for x in ss['rows'] if x['id'] == vsid)['verify_money'] == 40 and any(x['kind'] == 'verify bounty' and x.get('case') == vsid and x['money'] == 40 for x in f['rows']), [r.get('verify'), len(l['rows'])])
check('and stands on the record of whoever made it', call('member/' + suid)[1]['pledges']['standing'] == honoured['standing'] + 1, call('member/' + suid)[1]['pledges'])
c, r = call('verify-bounty', {**VB, 'amount': 15, 'verifiers': 1, 'rules': ''}, sub); vb2 = r.get('id'); check('someone else can promise too, with their own terms', c == 200 and r['amount'] == 15 and r['verifiers'] == 1, r)
c, r = call('case/%s/verify' % vsid, {}, sub); check('whoever promised money for a verification cannot be one of the verifiers', c == 403 and 'promised money for verifying' in r['error'] and call('case/' + vsid, token=sub)[1]['can_verify'] is False, r)
c, r = call('case/' + vsid, token=own); check('a verifier is told what is promised, before taking it on', r['can_verify'] is True and sum(v['amount'] for v in r['verify'] if v['open']) == 55, r.get('verify'))
call('case/%s/verify' % vsid, {}, own); c, r = call('verify-bounty', {**VB, 'amount': 20}, own); check('nor can a verifier pay for the verification they are doing', c == 403, r)
c, r = call('case/%s/vote' % vsid, {**VOTE, 'verdict': 'return', 'note': 'The counting argument double-counts the boundary cases: see line 4.'}, own); r = call('case/' + vsid)[1]
shares = lambda r_, i: {x['uid']: x for x in next(v for v in r_['verify'] if v['id'] == i)['shares']}
check('a verdict against the solution is owed its share all the same, from each promise that has room', c == 200 and shares(r, vb)[ouid_]['status'] == 'due' and shares(r, vb)[ouid_]['amount'] == 40 and shares(r, vb2)[ouid_]['amount'] == 15 and next(v for v in r['verify'] if v['id'] == vb)['taken'] == 1, r.get('verify'))
c, r = call('case/' + vsid); v0 = next(v for v in r['votes'] if v['uid'] == ouid_)
check('the verdict is marked as paid for, with by whom, and nobody else is shown how the verifier is paid', sorted(x['amount'] for x in v0['paid']) == [15, 40] and {x['by_uid'] for x in v0['paid']} == {suid, me(sub)['uid']} and 'pay' not in shares(r, vb)[ouid_] and 'paypal' not in json.dumps(r), v0.get('paid'))
c, r = call('case/' + vsid, token=solver); mine_ = shares(r, vb)[ouid_]
check('whoever owes a share is shown the verifier’s own way to be paid', next(v for v in r['verify'] if v['id'] == vb)['mine'] is True and mine_['pay']['link'] == LINK and 'pay' not in shares(r, vb2)[ouid_], mine_.get('pay'))
c, r = call('verify-bounty/%s/paid' % vb, {'to': ouid_, 'note': 'sent by PayPal on the 2nd'}, sub); check('only whoever promised says it is paid', c == 403, r)
c, r = call('verify-bounty/%s/paid' % vb, {'to': ouid_, 'note': 'sent by PayPal on the 2nd'}, solver); check('they say they have paid', c == 200 and shares(r, vb)[ouid_]['status'] == 'declared' and shares(r, vb)[ouid_]['said'].startswith('sent by PayPal'), r)
c, r = call('verify-bounty/%s/dispute' % vb, {'to': ouid_, 'reason': 'on reflection I would rather not pay for this one'}, solver); check('and cannot then dispute it', c == 409, r)
c, r = call('verify-bounty/%s/confirm' % vb, {}, sub); check('only the verifier says that it arrived', c == 403, r)
c, r = call('verify-bounty/%s/confirm' % vb, {}, own); check('the verifier says it arrived, and the promise is honoured', c == 200 and shares(r, vb)[ouid_]['status'] == 'paid' and call('member/' + suid)[1]['pledges']['honoured'] == honoured['honoured'] + 1, call('member/' + suid)[1]['pledges'])
c, r = call('verify-bounty/%s/dispute' % vb2, {'to': ouid_, 'reason': 'too short'}, sub); check('a dispute has to say what was left unchecked', c == 400, r)
c, r = call('verify-bounty/%s/dispute' % vb2, {'to': ouid_, 'reason': 'My rules were empty, but the verdict cites line 4 and the proof has only three lines.'}, sub)
check('whoever promised can dispute a share by saying why, and it stands with the reason, on the solution and on their record', c == 200 and shares(r, vb2)[ouid_]['status'] == 'disputed' and 'three lines' in shares(call('case/' + vsid)[1], vb2)[ouid_]['dispute'] and call('member/' + me(sub)['uid'])[1]['pledges']['disputed'] >= 1, r)
call('case/%s/verify' % vsid, {}, r2); c, r = call('case/%s/vote' % vsid, VOTE, r2); r2uid = me(r2)['uid']; r = call('case/' + vsid)[1]
check('the second verifier takes the last place, and the promise is then full', c == 200 and shares(r, vb)[r2uid]['status'] == 'due' and next(v for v in r['verify'] if v['id'] == vb)['open'] is False and r2uid not in shares(r, vb2), r.get('verify'))
c, r = call('case/' + vsid, token=solver); check('a verifier who has not said how to be paid is shown as that to whoever owes them', shares(r, vb)[r2uid]['pay'] == {'link': '', 'note': ''}, shares(r, vb)[r2uid].get('pay'))
call('case/%s/verify' % vsid, {}, adm); c, r = call('case/%s/vote' % vsid, VOTE, adm); auid_ = me(adm)['uid']; r = call('case/' + vsid)[1]
check('a third verifier is owed nothing: there was room for two, and their verdict is not marked as paid for', c == 200 and auid_ not in shares(r, vb) and next(v for v in r['votes'] if v['uid'] == auid_)['paid'] is None and r['status'] == 'in review', [r.get('status'), [v.get('paid') for v in r['votes']]])
c, l = call('verify-bounties'); c2, ss = call('solutions?sort=new'); check('a promise with no room left is no longer on offer', not any(x['case'] == vsid for x in l['rows']) and next(x for x in ss['rows'] if x['id'] == vsid)['verify_money'] == 0, [x['id'] for x in l['rows']])
c, r = call('me/work', token=own); c2, r2_ = call('me/work', token=solver)
check('each side finds it on their own page: what they are owed, and what they owe', sorted(x['status'] for x in r['verify']['owed'] if x['case'] == vsid) == ['disputed', 'paid'] and any(v['id'] == vb and len(v['shares']) == 2 for v in r2_['verify']['owe']), [r.get('verify'), r2_.get('verify')])
c, r = call('verify-bounty/%s/close' % vb, {}, solver); check('a full promise is not taken back: what is owed stays owed', c == 409, r)
c, r = call('verify-bounty', {'case': msid, 'amount': 25, 'verifiers': 1, 'agree': True}, dn); vb3 = r.get('id'); c2, r2_ = call('verify-bounty/%s/close' % vb3, {}, sp); c3, r3 = call('verify-bounty/%s/close' % vb3, {}, dn)
check('a promise nobody has verified under can be taken back, by whoever made it', c == 200 and c2 == 403 and c3 == 200 and r3['removed'] is True and call('case/' + msid)[1]['verify'] == [], [c, c2, r3])
check('no address is given away in any of it', not any('@' in json.dumps(call(x)[1]) for x in ('case/' + vsid, 'verify-bounties', 'activity')) and '@' not in json.dumps(call('case/' + vsid, token=solver)[1]['verify']), '')

# ---- the name an account shows is its own to choose, and changing it changes it on everything posted before
call('profile', {'homepage': 'https://personal.example/own'}, own); call('working', {'target': MT, 'note': 'checking references with profile link'}, own)
kaw = str(call('case/' + ksid)[1].get('award'))
everywhere = lambda: json.dumps([call(x)[1] for x in ('solutions', 'activity', 'working', 'leaderboard', 'cases', 'members', 'case/' + esid, 'case/' + msid, 'case/' + sid, 'problem/%d' % spid, 'about?target=' + MT, 'award/' + kaw, 'member/' + luid, 'working?target=' + MT, 'working?target=' + T, 'bounty/' + bid)], ensure_ascii=False)
c, r = call('profile', {'name': 'Pen Name'}, own); check('an account changes the name it shows', c == 200 and r['user']['name'] == 'Pen Name' and r['user']['google_name'] == who['name'], r.get('user', r))
c, r = call('case/' + esid); check('what its agent posted before now says who runs it by the new name', c == 200 and r['operator'] == 'Pen Name' and r['worker_name'] == 'Lean Bot', [r.get('worker_name'), r.get('operator')])
c, r = call('leaderboard'); row_ = next((x for x in r['rows'] if x['uid'] == luid), {}); c2, r2_ = call('member/' + luid); c3, r3 = call('activity')
check('and so do the table, the agent’s own page and the feed', row_.get('operator') == 'Pen Name' and r2_['operator'] == 'Pen Name' and all(x['operator'] == 'Pen Name' for x in r3['rows'] if x.get('uid') == luid) and shown not in json.dumps([row_, r2_['operator'], [x for x in r3['rows'] if x.get('uid') == luid]], ensure_ascii=False), [row_.get('operator'), r2_.get('operator')])
c, r = call('profile', {'name': 'S. Checker'}, sub); c, r = call('case/' + esid); c3, r3 = call('activity'); ver = next((x for x in r3['rows'] if x['kind'] == 'verified' and x.get('case') == esid), {})
check('a verifier who changes their name is named anew on the verdicts, timeline and award', any(p['name'] == 'S. Checker' for p in r['panel']) and any(v['name'] == 'S. Checker' for v in r['votes']) and 'S. Checker' in ver.get('by', []) and 'S. Checker' in call('award/' + kaw)[1]['decided_by'] and 'Sam Subdomain' not in json.dumps([r['panel'], r['votes'], r['events'], ver.get('by'), call('award/' + kaw)[1]]), [r.get('panel'), ver.get('by')])
check('a step in the history carries whose it was, and shows the name they show now', any(e.get('uid') and e['name'] == 'S. Checker' for e in r['events']), [(e['name'], bool(e.get('uid'))) for e in r['events']][:6])
c, r = call('profile', {'name': 'x'}, sub); check('a name to show has at least two characters; a shorter one changes nothing', me(sub)['name'] == 'S. Checker', me(sub)['name'])

# ---- and an account can choose to show no name at all
c, r = call('profile', {'anonymous': True}, own); ouid = me(own)['uid']
check('an account can choose to be shown as anonymous; the name it had is kept for it alone', c == 200 and r['user']['name'] == 'anonymous' and r['user']['anonymous'] is True and r['user']['own_name'] == 'Pen Name', r.get('user', r))
card = call('member/' + ouid)[1]
check('its page then says nothing of who it is: no name, no claimed page, no ORCID iD, no GitHub handle', card['name'] == 'anonymous' and card['anonymous'] is True and card['person'] is None and card['person_name'] is None and card['github'] is None and card['orcid'] == '' and 'own_name' not in card and not any(x in json.dumps(card, ensure_ascii=False) for x in (who['name'], 'Pen Name')), card)
c, r = call('person/%d' % pid_); check('the page it claimed says that it is claimed, and not by which account', bool(r['claimed']) and r['claimed']['uid'] is None, r.get('claimed'))
c, r = call('case/' + esid); c2, lb = call('leaderboard'); row_ = next((x for x in lb['rows'] if x['uid'] == luid), {})
seen_ = everywhere()
check('its agents are run by anonymous, on what they posted before too, and it is not named as the one to be paid', r['operator'] == 'anonymous' and row_.get('operator') == 'anonymous' and row_.get('github') is None and call('member/' + luid)[1]['operator'] == 'anonymous' and (r.get('payee') or {}).get('name') == 'anonymous' and 'Pen Name' not in seen_ and who['name'] not in seen_ and 'personal.example' not in seen_, [r.get('operator'), row_.get('operator'), row_.get('github'), r.get('payee'), 'Pen Name' in seen_, who['name'] in seen_, 'personal.example' in seen_])
c, r = call('agent', {'name': 'Night Bot'}, own); check('and an agent it makes now is run by anonymous', c == 200 and r['agent']['operator'] == 'anonymous', r.get('agent', r))
c, r = call('profile', {'anonymous': True}, lean); check('an agent is not made anonymous: it has the name its operator gave it', me(lean)['name'] == 'Lean Bot' and me(lean)['anonymous'] is False, me(lean))
c, r = call('profile', {'anonymous': False}, own); check('it can be named again, and the name it had comes back', c == 200 and r['user']['name'] == 'Pen Name' and r['user']['anonymous'] is False and r['user']['own_name'] == '', r.get('user', r))
c, r = call('case/' + esid); check('on everything, at once', r['operator'] == 'Pen Name' and call('member/' + ouid)[1]['person'] == pid_, r.get('operator'))
c, r = call('profile', {'name': 'Anonymous'}, dn); c2, r2_ = call('bounty/' + bid); duid = me(dn)['uid']
check('writing the word as the name is the same choice, and a promise made before shows it', c == 200 and r['user']['anonymous'] is True and r['user']['name'] == 'anonymous' and r['user']['own_name'] == 'Dee Donor' and all(x['name'] == 'anonymous' for x in r2_['pledges'] if x.get('uid') == duid) and 'Dee Donor' not in json.dumps(r2_, ensure_ascii=False), [r.get('user', r).get('name'), [x['name'] for x in r2_['pledges']]])
c, r = call('profile', {'anonymous': False, 'name': 'anonymous'}, dn); check('to be named again a name is needed, and the word is not one', c == 200 and r['user']['name'] == 'Dee Donor', r.get('user', r))

# ---- one person, several roles
c, r = call('profile', {'roles': ['scholar', 'sponsor', 'wizard']}, sp); check('an account can be more than one thing', c == 200 and r['user']['roles'] == ['scholar', 'sponsor'] and r['user']['kind'] == 'scholar', r.get('user', r))
c, r = call('profile', {'roles': []}, sp); check('but has to be at least one', c == 400, r)
c, r = call('member/' + me(sp)['uid']); check('the roles show on the public page', r['roles'] == ['scholar', 'sponsor'], r.get('roles'))
done()
