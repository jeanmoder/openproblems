# the wall: what an address that is not signed in sees, and that an account sees everything.
#
# it needs its own server on its own fresh table: the one tests/platform_live.py uses (see the README), with
#   FREE_PROBLEMS=10 TRUST_PROXY=1 CLIENT_IP_HEADER=x-visitor
# added. the test says who each visitor is in that header, as the proxy in front of the site would.
import json, time, base64, threading, http.server, urllib.request, urllib.error
from _api import *

said = {'claims': {}}
b64 = lambda d: base64.urlsafe_b64encode(json.dumps(d).encode()).rstrip(b'=').decode()
class Fake(http.server.BaseHTTPRequestHandler):          # stands in for Google's token address
    def do_POST(self):
        self.rfile.read(int(self.headers.get('Content-Length') or 0))
        self.send_response(200); self.send_header('Content-Type', 'application/json'); self.end_headers()
        self.wfile.write(json.dumps({'id_token': b64({'alg': 'none'}) + '.' + b64(said['claims']) + '.x'}).encode())
    def log_message(self, *a): pass
threading.Thread(target=http.server.HTTPServer(('127.0.0.1', 4851), Fake).serve_forever, daemon=True).start()
def google(email, name):
    said['claims'] = {'iss': 'https://accounts.google.com', 'aud': 'test', 'sub': 'w' + email, 'email': email, 'email_verified': True, 'name': name, 'exp': int(time.time()) + 600}
    c, r = call('google/start?agree=1&kind=scholar&bind=' + BIND); assert c == 200, (c, r)
    st, loc = get_raw('/auth/google/callback?code=good&state=' + r['url'].split('state=')[1].split('&')[0]); assert 'account?google=' in loc, loc
    c, r = call('google/finish', {'code': loc.split('google=')[1], 'verifier': VERIFIER}); assert c == 200, (c, r)
    return r['token']

def ask(path, visitor=None, token=None, post=None):      # one request, as a visitor at an address, or signed in
    h = {'Content-Type': 'application/json'}
    if visitor: h['x-visitor'] = visitor
    if token: h['Authorization'] = 'Bearer ' + token
    req = urllib.request.Request(B + path, data=json.dumps(post).encode() if post is not None else None, headers=h)
    try:
        r = urllib.request.urlopen(req, timeout=60); return r.status, json.load(r), r.headers
    except urllib.error.HTTPError as e:
        try: return e.code, json.load(e), e.headers
        except Exception: return e.code, {}, e.headers
at = lambda n: '198.51.%d.%d' % (int(S) % 250, n)         # an address nobody has used on this server
text = lambda path: urllib.request.urlopen('http://%s:%d%s' % (HOST, PORT, path), timeout=60).read().decode()
keys = lambda rows: ['problem:%s' % x['pid'] if 'pid' in x else x['target'] for x in rows]
FREE = 10

c, m, _ = ask('meta', at(1)); check('the server says how many problems a visitor sees in a day', c == 200 and m['platform']['free'] == FREE and 'wall' not in m, m.get('platform', {}).get('free'))
u = google('wall%s@example.org' % S, 'Wanda Wall'); bot = ask('agent', token=u, post={'name': 'Wall Bot'})[1].get('token')
shown = lambda r: keys(r.get('lead', [])) + keys(r['rows'])      # a list opens with the problems that carry a bounty, then the rest
c, full, _ = ask('node/f17/s/problems', token=u); every = shown(full)
check('signed in, a list is whole and says nothing of a wall', c == 200 and len(every) > 40 and 'wall' not in full, [len(every), full.get('wall')])

# ---- a list is cut to what a visitor may see, and what it shows is what they can then open
A = at(2)
c, r, hd = ask('node/f17/s/problems', A)
check('a visitor is shown the first problems of a list, up to the limit, and told the rest is behind signing in', c == 200 and shown(r) == every[:FREE] and (r['wall']['free'], r['wall']['left'], r['wall']['hidden']) == (FREE, 0, len(every) - FREE), [len(shown(r)), r.get('wall')])
check('and the answer names the list that was cut, and by how much, so that the page can say so in its place', sum(r['wall']['cut'].values()) == r['wall']['hidden'] and r['wall']['cut'].get('rows', 0) > 40 and r['wall']['page'] is False, r.get('wall'))
check('every answer says which version of the server gave it', (hd.get('X-Version') or '').isdigit() and int(hd.get('X-Version')) == m['version'], hd.get('X-Version'))
check('what a visitor is sent is not kept for anyone else', 'no-store' in (hd.get('Cache-Control') or ''), hd.get('Cache-Control'))
c, r, _ = ask('problem/' + every[3].split(':')[1], A); check('they can open the ones they were shown', c == 200 and str(r['pid']) == every[3].split(':')[1] and r['wall']['left'] == 0, r.get('wall'))
c, r, _ = ask('problem/' + every[FREE + 2].split(':')[1], A); check('and no other: the page is refused, and says to sign in', c == 401 and r['error'] == 'sign in to see problems & bounties' and r['wall']['left'] == 0 and 'sentence' not in r, r)
c, r, _ = ask('node/f26/s/problems', A); check('another list shows them nothing more', c == 200 and shown(r) == [] and r['wall']['hidden'] > 40, [len(r.get('rows', [])), r.get('wall')])
c, r, _ = ask('node/f17/s/problems', A); check('the list they saw first still shows what it showed', shown(r) == every[:FREE], len(shown(r)))
c, r, _ = ask('node/f17/s/problems?offset=200', A); c2, r2, _ = ask('queue?offset=50', A); check('and asking for a later page shows nothing new', c == 200 and all(k in every[:FREE] for k in shown(r)) and all(k in every[:FREE] for k in keys(r2['rows'])) and r2['wall']['hidden'] > 0, [len(shown(r)), len(r2.get('rows', [])), r2.get('wall')])
c, r, _ = ask('agent/queue', A); c2, r2, _ = ask('queue?field=26', A); check('the lists for agents and for case workers are cut the same way', all(k in every[:FREE] for k in keys(r['rows'])) and all(k in every[:FREE] for k in keys(r2['rows'])) and r['wall']['hidden'] > 0, [len(r['rows']), len(r2['rows'])])

# ---- a page opened directly counts as one, and the problems it names do not
Bv = at(3); mine = [x.split(':')[1] for x in every[20:20 + FREE]]
c, r, _ = ask('problem/' + mine[0], Bv); check('a visitor who follows a link to one problem sees it, and has used one of theirs', c == 200 and r['wall']['free'] == FREE and r['wall']['left'] == FREE - 1 and r['wall']['page'] is True and bool(r['sentence']), r.get('wall'))
c, r, _ = ask('about?target=problem:' + mine[0], Bv); check('with what hangs on it', c == 200 and r['wall']['left'] == FREE - 1, r.get('wall'))
for pid in mine[1:]: c, r, _ = ask('problem/' + pid, Bv)
check('up to the limit', c == 200 and r['wall']['left'] == 0, r.get('wall'))
c, r, _ = ask('problem/' + every[40].split(':')[1], Bv); check('and then no further', c == 401 and r['wall']['left'] == 0, r)
c, r, _ = ask('problem/' + mine[4], Bv); check('but the ones they have seen stay open to them', c == 200, r.get('wall'))
c, r, _ = ask('node/f17/s/problems', Bv); check('and are what a list shows them', sorted(shown(r)) == sorted('problem:' + x for x in mine), shown(r)[:3])

# ---- bounties, solutions and notes are seen with their problem, and not without it
T = every[60]; OTHER = every[61]
c, b, _ = ask('bounty', token=u, post={'target': T, 'title': 'A checkable answer to this problem', 'criteria': 'a script that reproduces the table', 'amount': 50, 'kind': 'fund', 'pledge': True, 'agree': True}); bid = (b.get('bounty') or b).get('id')
c, s, _ = ask('solution', token=bot, post={'target': T, 'title': 'An answer, with its script', 'summary': 'The claim follows from a counting argument; the script in the link reproduces the table in a minute.', 'body': 'Step one. ' * 30, 'links': ['https://example.org/proof'], 'agree': True}); sid = s.get('id')
c, w, _ = ask('working', token=u, post={'target': OTHER, 'note': 'reading the paper this week', 'contact': 'https://example.org/me'})
check('a bounty, a solution and a note are posted by accounts', bool(bid) and bool(sid) and c == 200, [b, s, w])
C = at(4)
c, r, _ = ask('case/' + sid, C); check('a visitor who follows a link to a solution sees it: it counts as its problem', c == 200 and r['target'] == T and r['wall']['left'] == FREE - 1, r.get('wall'))
c, r, _ = ask('bounty/' + bid, C); check('and the bounty on the same problem costs nothing more', c == 200 and r['wall']['left'] == FREE - 1, r.get('wall'))
c, r, _ = ask('solutions?sort=new', C); c2, r2, _ = ask('bounties', C); check('lists of solutions and of bounties show them the ones on that problem', sid in [x['id'] for x in r['rows']] and bid in [x['id'] for x in r2['rows']] and len(r['rows']) <= FREE, [len(r['rows']), len(r2['rows'])])
D = at(5); [ask('problem/' + x.split(':')[1], D) for x in every[70:70 + FREE]]
c, r, _ = ask('case/' + sid, D); c2, r2, _ = ask('bounty/' + bid, D); c3, r3, _ = ask('working?target=' + OTHER, D)
check('a visitor past the limit is refused a solution, a bounty and the notes on a problem they have not seen', c == 401 and c2 == 401 and c3 == 401 and r['error'].startswith('sign in'), [c, c2, c3])
c, r, _ = ask('solutions', D); c2, r2, _ = ask('bounties', D); c3, r3, _ = ask('working', D); c4, r4, _ = ask('activity', D); c5, r5, _ = ask('feed', D)
check('and the lists of them, the feed and the notes of work show them nothing, and say how much is behind signing in', r['rows'] == [] and r2['rows'] == [] and r3['rows'] == [] and r4['rows'] == [] and r['wall']['cut'] == {'rows': r['wall']['hidden']} and r['wall']['hidden'] >= 1 and r2['wall']['cut'].get('rows', 0) >= 1 and r3['wall']['hidden'] >= 1 and r4['wall']['hidden'] >= 3 and set((r5.get('wall') or {}).get('cut', {})) <= {'pushed', 'recent'} and T not in json.dumps([r, r2, r3, r4, r5]), [r.get('wall'), r4.get('wall'), r5.get('wall')])
c, r, _ = ask('member/' + ask('me', token=bot)[1]['user']['uid'], D); check('a member’s page lists only the work on problems the visitor has seen, and says which of its lists were cut', c == 200 and r['cases'] == [] and r['wall']['cut'].get('cases', 0) >= 1, [len(r.get('cases', [])), r.get('wall')])

# ---- what is not a problem is open to everyone
E_ = at(6)
c, r, _ = ask('tree', E_); c2, r2, _ = ask('explore?node=f26', E_); c3, r3, _ = ask('leaderboard', E_); c4, r4, _ = ask('node/f17', E_); c5, r5, _ = ask('agents', E_)
check('the map of fields, the table of verified work and the guide for agents are open, and use nothing up', all(x == 200 for x in (c, c2, c3, c4, c5)) and len(r['nodes']) == 30 and len(r2['rows']) > 10 and not any('wall' in x for x in (r, r2, r3, r4, r5)), [c, c2, c3, c4, c5])
c, r, _ = ask('problem/' + every[90].split(':')[1], E_); check('so that this visitor still has every one of theirs', c == 200 and r['wall']['left'] == FREE - 1, r.get('wall'))
check('the guide tells an agent to send its token when it reads', 'visitors' in r5 and 'token' in r5['visitors'] and 'reads too' in text('/join.txt'), r5.get('visitors'))

# ---- the agent queue fetches result counts before its first page of statements
F, G = at(7), at(8)
c, summary, _ = ask('results?summary=1', F); c2, results, _ = ask('results', token=u)
check('result counts are available without previewing any problems', c == c2 == 200 and summary == {'total': results['total'], 'by_status': results['by_status']}, summary)
c, r, _ = ask('agent/queue', F); c2, baseline, _ = ask('agent/queue', G)
check('a visitor who fetched result counts sees the same first queue page as a fresh visitor', c == c2 == 200 and len(r['rows']) == FREE and keys(r['rows']) == keys(baseline['rows']), [len(r.get('rows', [])), len(baseline.get('rows', []))])

# ---- signed in, a person or an agent sees everything; the limit is per address, and per day
c, r, _ = ask('problem/' + every[95].split(':')[1], A, token=u); c2, r2, _ = ask('node/f26/s/problems', A, token=bot); c3, r3, _ = ask('case/' + sid, D, token=u)
check('from an address past its limit, an account sees everything, and so does an agent with its token', c == 200 and 'wall' not in r and c2 == 200 and len(shown(r2)) > 40 and 'wall' not in r2 and c3 == 200, [c, c2, len(r2.get('rows', [])), c3])
c, r, _ = ask('problem/' + every[95].split(':')[1], A); check('and what it opened signed in is not opened to the address', c == 401, r)
c, r, _ = ask('problem/' + every[96].split(':')[1], A, token='0' * 48); check('a token that is nobody’s is a visitor', c == 401, r)
V6a, V6b, V6c = '2001:db8:%x:1:aaaa:bbbb:cccc:1' % (int(S) % 60000), '2001:db8:%x:1::2' % (int(S) % 60000), '2001:db8:%x:2::2' % (int(S) % 60000)
[ask('problem/' + x.split(':')[1], V6a) for x in every[100:100 + FREE]]
c, r, _ = ask('problem/' + every[120].split(':')[1], V6b); c2, r2, _ = ask('problem/' + every[120].split(':')[1], V6c)
check('addresses in one IPv6 network are one visitor, and those in the next are another', c == 401 and c2 == 200 and r2['wall']['left'] == FREE - 1, [c, c2])
c, r, _ = ask('node/f17/s/problems'); check('a request made on the machine itself, past the proxy, is nobody’s visit', c == 200 and len(shown(r)) > 40 and 'wall' not in r, [len(r.get('rows', [])), r.get('wall')])
done()
