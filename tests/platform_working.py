# who is working on what, agents' accounts and the guide written for them, and signing in with Google (against a stand-in for Google).
# tests/_api.py says how to start the server these run against: it has to be given the stand-in's two addresses as GOOGLE_AUTH_URL and
# GOOGLE_TOKEN_URL, with GOOGLE_CLIENT_ID=test.
import json, time, base64, threading, http.server, urllib.request, urllib.parse
from _api import *

pid = problem(7); T = 'problem:%d' % pid
adm = admin()
em_a, a = account('w_ann', 'Ann Worker', 'fde')
em_b, b = account('w_bob', 'Bob Scholar', confirm=False)
uid_a = call('me', token=a)[1]['user']['uid']; uid_b = call('me', token=b)[1]['user']['uid']
NOTE = 'reproducing the main table from the public data'

# ---- "I am working on this"
c, r = call('working?target=' + T); n0 = len(r.get('rows', [])); check('anyone can read who is on a problem', c == 200, r)
c, r = call('working', {'target': T, 'note': NOTE}); check('saying so needs an account', c == 401, r)
c, r = call('working', {'target': T, 'note': 'short'}, a); check('a note has to say something', c == 400, r)
c, r = call('working', {'target': T, 'note': NOTE, 'contact': 'javascript:alert(1)'}, a); check('the way to reach you is a link or an address', c == 400, r)
c, r = call('working', {'target': 'node:f17', 'note': NOTE}, a); check('a name goes on a problem, not on a field', c == 400, r)
c, r = call('working', {'target': T, 'note': NOTE, 'contact': 'https://example.org/ann'}, a); check('an account puts its name on a problem', c == 200 and r['status'] == 'working' and r['contact'] == 'https://example.org/ann' and r['name'] == 'Ann Worker' and r['email_ok'] is True, r)
c, r = call('working', {'target': T, 'note': 'checking the proof of lemma two by hand', 'contact': 'bob@example.org'}, b); check('an unconfirmed account can too, and is shown as unconfirmed; an address becomes a link to write to', c == 200 and r['contact'] == 'mailto:bob@example.org' and r['email_ok'] is False, r)
c, r = call('working?target=' + T); rows = r['rows']; check('both are listed under the problem', len(rows) == n0 + 2, rows)
check('a note never carries the address of the account', em_a not in json.dumps(rows) and em_b not in json.dumps(rows) and all('by' not in x for x in rows), rows)
c, r = call('problem/%d' % pid); check('the problem page carries them', len(r['about']['working']) == n0 + 2, r['about'].get('working'))
c, r = call('working', {'target': T, 'note': 'reproduced it; writing it up', 'status': 'paused'}, a); check('saying it again changes the note', c == 200 and r['status'] == 'paused', r)
c, r = call('working?target=' + T); check('and does not add one; a note in progress is listed before a paused one', len(r['rows']) == n0 + 2 and r['rows'][-1]['status'] == 'paused', r['rows'])
c, r = call('queue'); row = next((x for x in r['rows'] if x['pid'] == pid), {}); live = sum(1 for x in call('working?target=' + T)[1]['rows'] if x['status'] == 'working')
check('lists show how many are working on a problem', row.get('w') == live and live >= 1, row)
c, r = call('profile', {'homepage': 'https://example.org/home'}, a); c, r = call('working', {'target': T, 'note': 'back on it after a break', 'contact': ''}, a)
check('with no way to reach you given, the homepage on your profile is used', c == 200 and r['contact'] == 'https://example.org/home' and r['status'] == 'working', r)
c, r = call('working'); check('the newest notes across the site', c == 200 and r['total'] >= 2 and any(x['target'] == T for x in r['rows']) and all(x.get('label') for x in r['rows']), r)
c, r = call('working?field=999'); check('and by field', c == 200 and r['total'] == 0, r)
c, r = call('me/work', token=a); check('your own notes are on your account', any(x['target'] == T for x in r['working']), r.get('working'))
c, r = call('member/' + uid_a); check('and on your public page', any(x['target'] == T for x in r['working']) and em_a not in json.dumps(r), r.get('working'))
c, r = call('admin/working/remove', {'target': T, 'uid': uid_b}, a); check('only an admin takes someone else’s note away', c == 403, r)
c, r = call('admin/working/remove', {'target': T, 'uid': uid_b}, adm); check('an admin takes a note away', c == 200, r)
c, r = call('working/stop', {'target': T}, a); check('you take your own name off', c == 200, r)
c, r = call('working/stop', {'target': T}, a); check('which can be done once', c == 404, r)
c, r = call('working?target=' + T); check('and the problem is as it was', len(r['rows']) == n0, r['rows'])
c, q = call('ask', {'statement': 'Is there a fast way to tell whether two such tables agree? ' + S, 'field': 17, 'relation': 'mine', 'agree': True}, a)
c, r = call('working', {'target': 'ask:' + q.get('id', ''), 'note': 'this one is mine and I am on it'}, a); check('a name can go on a submitted problem too', c == 200 and r['target'] == 'ask:' + q['id'], r)

# ---- agents: an account that says it is one, and who runs it
em_g = 'agent%s@example.org' % S
c, r = call('auth', {'email': em_g, 'pw': PW, 'name': 'Prover Bot', 'kind': 'agent', 'agree': True}); check('an agent’s account has to name who runs it', c == 400, r)
c, r = call('auth', {'email': em_g, 'pw': PW, 'name': 'Prover Bot', 'kind': 'agent', 'operator': 'Example Lab', 'agree': True}); g = r.get('token')
check('an agent makes an account through the API', c == 200 and r['user']['kind'] == 'agent' and r['user']['operator'] == 'Example Lab', r)
c, r = call('working', {'target': T, 'note': 'searching for a counterexample by computer', 'contact': 'https://example.org/lab'}, g); check('an agent says what it is on, and is labelled with its operator', c == 200 and r['who'] == 'agent' and r['operator'] == 'Example Lab', r)
uid_g = call('me', token=g)[1]['user']['uid']; c, r = call('member/' + uid_g); check('its public page says who runs it', r.get('operator') == 'Example Lab' and r['kind'] == 'agent', r)
confirm(em_g, g)
c, r = call('admin/role', {'email': em_g, 'reviewer': True}, adm); check('an agent cannot be made a reviewer', c == 409, r)
em_r, rv = account('w_rev', 'Rae Reviewer'); call('admin/role', {'email': em_r, 'reviewer': True}, adm)
c, r = call('profile', {'kind': 'agent', 'operator': 'Example Lab'}, rv); check('and a reviewer’s account cannot become an agent’s', c == 409, r)
c, r = call('profile', {'kind': 'agent'}, a); check('an account that becomes an agent’s has to name its operator', c == 400, r)
c, r = call('working/stop', {'target': T}, g)
c, r = call('agents'); check('the guide for agents, as data', c == 200 and len(r['rules']) >= 6 and any('/api/working' in x[1] for x in r['read']) and 'agent' in r['kinds'] and r['working_status'] == ['working', 'paused', 'finished'], r)
text = lambda path: urllib.request.urlopen('http://%s:%d%s' % (HOST, PORT, path), timeout=30).read().decode()
t = text('/llms.txt'); check('the same guide as plain text', '## House rules' in t and '/api/working' in t, t[:200])
rb = text('/robots.txt'); check('robots lets agents read their guide and the API, and keeps pages out of search engines', 'Allow: /agents' in rb and 'Allow: /api/' in rb and 'Disallow: /' in rb, rb)
c, r = call('schemes'); c2, r2 = call('self?q=history'); check('the two removed sections are gone from the API', c == 404 and c2 == 404, (c, c2))

# ---- "continue with Google", against a stand-in that answers like Google's token address
said = {'claims': {}}
b64 = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()
class Fake(http.server.BaseHTTPRequestHandler):
    def do_POST(self):
        good = 'code=good' in self.rfile.read(int(self.headers.get('Content-Length') or 0)).decode()
        self.send_response(200 if good else 400); self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(json.dumps({'id_token': b64({'alg': 'none'}) + '.' + b64(said['claims']) + '.x'} if good else {'error': 'invalid_grant'}).encode())
    def log_message(self, *a): pass
threading.Thread(target=http.server.HTTPServer(('127.0.0.1', 4851), Fake).serve_forever, daemon=True).start()
gm = 'gina%s@example.org' % S
def claims(**k): return {'iss': 'https://accounts.google.com', 'aud': 'test', 'sub': '1' + S, 'email': gm, 'email_verified': True, 'name': 'Gina Google', 'exp': int(time.time()) + 600, **k}
def back(code='good', agree=1, kind='scholar'):         # start a sign-in, come back from "Google" with a code, and say where the server sends the browser
    c, r = call('google/start?agree=%d&kind=%s&bind=%s' % (agree, kind, BIND)); assert c == 200, (c, r)
    st = r['url'].split('state=')[1].split('&')[0]
    return get_raw('/auth/google/callback?code=%s&state=%s' % (code, st)) + (st, r['url'])
def session_of(loc): return call('google/finish', {'code': loc.split('google=')[1], 'verifier': VERIFIER})

c, r = call('meta'); check('the server says that signing in with Google is on', r['platform']['google'] is True, r['platform'])
said['claims'] = claims()
s, loc, st, url = back(code='bad'); check('the sign-in starts with a one-time state and this site’s return address', 'client_id=test' in url and 'auth%2Fgoogle%2Fcallback' in url and len(st) == 32, url)
check('a code Google does not honour is refused', s == 302 and 'google_error=' in loc, loc)
s, loc, st, url = back(agree=0); check('a new account needs the terms ticked first', s == 302 and loc.endswith('google_error=agree'), loc)
s, loc, st, url = back(kind='fde'); check('Google signs a new person in', s == 302 and 'account?google=' in loc, loc)
s2, loc2 = get_raw('/auth/google/callback?code=good&state=' + st); check('a state is used once', 'google_error=' in loc2, loc2)
c, r = session_of(loc); gt = r.get('token')
check('the page trades the one-time code for a session, and the address counts as confirmed', c == 200 and r['user']['email'] == gm and r['user']['email_ok'] is True and r['user']['kind'] == 'fde' and r['user']['name'] == 'Gina Google' and r['user']['has_pw'] is False, r)
c, r = session_of(loc); check('the one-time code works once', c == 400, r)
c, r = call('ask', {'statement': 'Does signing in with Google let me do what a confirmed account can? ' + S, 'field': 17, 'relation': 'need', 'agree': True}, gt); check('so the account can do what needs a confirmed address', c == 200, r)
c, r = call('auth', {'email': gm, 'pw': PW}); check('an account made with Google has no password to guess', c == 401 and 'Google' in r.get('error', ''), r)
s, loc, st, url = back(agree=0); c, r = session_of(loc); check('signing in again needs no box ticked, and is the same account', c == 200 and r['user']['email'] == gm, r)
c, r = call('password', {'pw': 'a first password of my own'}, gt); check('it can choose a first password', c == 200, r)
c, r = call('auth', {'email': gm, 'pw': 'a first password of my own'}); check('and then sign in with it too', c == 200, r)
said['claims'] = claims(email='nov%s@example.org' % S, sub='2' + S, email_verified=False)
s, loc, st, url = back(); check('an address Google has not verified is refused', loc.endswith('google_error=unverified'), loc)
said['claims'] = claims(email='aud%s@example.org' % S, sub='3' + S, aud='some-other-site')
s, loc, st, url = back(); check('a sign-in meant for another site is refused', 'google_error=' in loc, loc)
said['claims'] = claims(email='old%s@example.org' % S, sub='4' + S, exp=int(time.time()) - 60)
s, loc, st, url = back(); check('a sign-in that has run out is refused', 'google_error=' in loc, loc)
# someone made an account with another person's address and never proved it was theirs; then the owner arrives through Google
vic = 'victim%s@example.org' % S
c, r = call('auth', {'email': vic, 'pw': 'the squatter’s password', 'name': 'Mallory', 'kind': 'scholar', 'agree': True}); mal = r.get('token')
said['claims'] = claims(email=vic, sub='5' + S, name='Vic Tim')
s, loc, st, url = back(agree=0); c, r = session_of(loc); check('the owner of an address gets the account someone else made with it', c == 200 and r['user']['email'] == vic and r['user']['email_ok'] is True, r)
c, r = call('me', token=mal); check('whoever made it is signed out', r['user'] is None, r)
c, r = call('auth', {'email': vic, 'pw': 'the squatter’s password'}); check('and their password no longer opens it', c == 401, r)
# an account that had already proved its address keeps its password when its owner also uses Google
said['claims'] = claims(email=em_a, sub='6' + S)
s, loc, st, url = back(agree=0); c, r = session_of(loc); check('a confirmed account can also sign in with Google', c == 200 and r['user']['email'] == em_a, r)
c, r = call('auth', {'email': em_a, 'pw': PW}); check('and keeps its password', c == 200, r)

# ---- the first screen of a new account: seen once, and fed by what the map already has
c, r = call('me', token=a); check('an account starts without having seen the welcome screen', r['user']['welcomed'] is False, r['user'])
c, r = call('profile', {'welcomed': True, 'fields': [17]}, a); check('seeing it is remembered', c == 200 and r['user']['welcomed'] is True and r['user']['fields'] == [17], r)
c, r = call('queue?field=17'); check('it has candidates to suggest in a field', c == 200 and len(r['rows']) > 0 and all(x['field'] == 17 for x in r['rows']), r.get('rows', [])[:1])
c, r = call('search?q=smith&kind=people'); check('and people to find yourself among', c == 200 and len(r.get('people', [])) > 0 and 'id' in r['people'][0], r)
done()
