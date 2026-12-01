# shared by the platform tests: talk to a test server, make accounts with confirmed addresses, read the mail it would have sent.
#
# the tests need a server on a THROWAWAY table, with mail kept in memory and the write limits lifted:
#   export ACADEMIA_BUCKET=the-name-of-your-bucket          (the S3 bucket that holds the map)
#   scripts/table.sh create openproblems_test
#   COMMUNITY_TABLE=openproblems_test ADMIN_EMAILS=admin@example.org,admin2@example.org PORT=4849 MAIL_MODE=test WRITE_LIMIT=100000 AUTH_LIMIT=100000 MAIL_LIMIT=100000 \
#     LEASE_MS=6000 CALL_MS=4000 ASK_PER_DAY=4 ORCID_CLIENT_ID=test ORCID_CLIENT_SECRET=test ORCID_BASE=http://127.0.0.1:4850 \
#     GOOGLE_CLIENT_ID=test GOOGLE_CLIENT_SECRET=test GOOGLE_AUTH_URL=http://127.0.0.1:4851/auth GOOGLE_TOKEN_URL=http://127.0.0.1:4851/token node server.mjs
#   python3 tests/platform_flow.py && python3 tests/platform_rules.py && python3 tests/platform_problems.py && python3 tests/platform_working.py
#   scripts/table.sh delete openproblems_test
import json, re, sys, time, hashlib, http.client, urllib.request, urllib.error

HOST, PORT = '127.0.0.1', 4849
B = f'http://{HOST}:{PORT}/api/'
PW = 'correct horse battery'
S = str(int(time.time()))                 # so that a second run on the same table makes new accounts
VERIFIER = 'kept-by-the-browser-' + S + '-' + 'x' * 16      # the secret a page keeps while a sign-in is away at Google or ORCID
BIND = hashlib.sha256(VERIFIER.encode()).hexdigest()       # and the hash of it that the page sends ahead when it starts one

def call(path, data=None, token=None):
    req = urllib.request.Request(B + path, data=json.dumps(data).encode() if data is not None else None,
                                 headers={'Content-Type': 'application/json', **({'Authorization': 'Bearer ' + token} if token else {})})
    try:
        return 200, json.load(urllib.request.urlopen(req, timeout=60))
    except urllib.error.HTTPError as e:
        try: return e.code, json.load(e)
        except Exception: return e.code, {}

def get_raw(path):                        # one GET that does not follow a redirect
    c = http.client.HTTPConnection(HOST, PORT, timeout=30); c.request('GET', path); r = c.getresponse(); r.read()
    return r.status, r.getheader('Location') or ''

ok, bad = [], []
def check(name, cond, info=''):
    (ok if cond else bad).append(name)
    print(('ok   ' if cond else 'FAIL ') + name, ('· ' + str(info)[:400]) if not cond else '')

def mail_token(email, kind):              # the token in the last "confirm" or "reset" link sent to this address
    for m in reversed(call('dev/outbox')[1].get('rows', [])):
        if m['to'] == email:
            t = re.search(r'account/' + kind + r'\?token=([0-9a-f]{48})', m['text'])
            if t: return t.group(1)
    return None

def mails(email): return [m for m in call('dev/outbox')[1].get('rows', []) if m['to'] == email]

def account(tag, name, kind='scholar', confirm=True):
    email = f'{tag}{S}@example.org'
    c, r = call('auth', {'email': email, 'pw': PW, 'name': name, 'kind': kind, 'agree': True})
    assert c == 200, (c, r)
    if confirm:
        c2, r2 = call('verify', {'token': mail_token(email, 'verify')})
        assert c2 == 200, (c2, r2)
    return email, r['token']

def confirm(email, token):                # confirm an address with the link the server mailed, asking for a new one if this run has none
    t = mail_token(email, 'verify')
    if not t:
        c, r = call('verify/send', {}, token); assert c == 200, (c, r)
        t = mail_token(email, 'verify')
    c, r = call('verify', {'token': t}); assert c == 200, (c, r)

def admin(name='Ada Admin'):              # an address on the server's list is an admin only once it is confirmed, like any other
    c, r = call('auth', {'email': 'admin@example.org', 'pw': PW, 'name': name, 'kind': 'fde', 'agree': True})
    assert c == 200, (c, r)
    if not r['user']['email_ok']: confirm('admin@example.org', r['token'])
    return r['token']

def problem(i=0): return call('queue')[1]['rows'][i]['pid']

def fund_bounty(token, target, amount, title='A checkable result for this problem', pay=True, **extra):
    c, r = call('bounty', {'target': target, 'kind': 'fund', 'title': title, 'criteria': 'a public dataset and a scorer anyone can rerun', 'amount': amount, 'agree': True, **extra}, token)
    assert c == 200, (c, r)
    if pay and r['payment']:
        c2, r2 = call('payment/%s/pay' % r['payment']['id'], {'method': 'demo'}, token); assert c2 == 200, (c2, r2)
    return r['bounty']['id'], (r['payment'] or {}).get('id')

def commission(token, target, amount, title='A commissioned piece of work on this', pay='demo'):
    c, r = call('bounty', {'target': target, 'kind': 'commission', 'title': title, 'criteria': 'the analysis, the code and a check that reruns', 'amount': amount, 'agree': True}, token)
    assert c == 200, (c, r)
    if pay:
        c2, r2 = call('payment/%s/pay' % r['payment']['id'], {'method': pay}, token); assert c2 == 200, (c2, r2)
    return r['bounty']['id'], r['payment']['id']

def take(token, target, bounty, payee=None):
    c, r = call('case', {'target': target, 'approach': 'collect the data, define the split, write the scorer', 'deliverable': 'dataset and scorer', 'verification': 'rerun the scorer', 'bounty': bounty, 'agree': True, **({'payee': payee} if payee else {})}, token)
    return c, r

def submit(token, case):
    for st in ('in progress', 'result submitted'):
        c, r = call('case/%s/event' % case, {'status': st, 'text': 'moved'}, token); assert c == 200, (c, r)
    return r

def audit(adm):
    c, r = call('admin/overview', token=adm)
    return r.get('audit', {})

def done():
    print(len(ok), 'passed,', len(bad), 'failed', bad)
    sys.exit(1 if bad else 0)
