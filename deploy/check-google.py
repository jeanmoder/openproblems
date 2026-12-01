#!/usr/bin/env python3
# runs on the machine, as root: asks Google to redeem a code that does not exist, using the client and secret in the machine's settings.
# Google answers "invalid_grant" when it accepts the client and its secret and only the code is wrong, and "invalid_client" when the secret
# is not the right one. it prints Google's verdict and properties of the two values, never the values.
import json, sys, urllib.error, urllib.parse, urllib.request

env = dict(l.rstrip('\n').split('=', 1) for l in open('/etc/openproblems.env', encoding='utf-8') if '=' in l)
cid, sec = env.get('GOOGLE_CLIENT_ID', ''), env.get('GOOGLE_CLIENT_SECRET', '')
if not cid or not sec: print('Google sign-in is off: the machine has ' + ('no client id' if not cid else 'a client id and no secret')); sys.exit(1)
if sec == cid or sec.endswith('.apps.googleusercontent.com'): print('the secret on the machine is a client id, not a secret: the two settings hold the same kind of value. a secret usually starts with GOCSPX-'); sys.exit(1)
data = urllib.parse.urlencode({'client_id': cid, 'client_secret': sec, 'grant_type': 'authorization_code', 'code': 'not-a-real-code', 'redirect_uri': env.get('PUBLIC_URL', '') + '/auth/google/callback'}).encode()
try:
    urllib.request.urlopen(urllib.request.Request('https://oauth2.googleapis.com/token', data=data), timeout=20); print('unexpected: Google accepted a made-up code'); sys.exit(1)
except urllib.error.HTTPError as e:
    err = json.load(e).get('error')
    print('Google accepts the client and its secret.' if err == 'invalid_grant' else 'Google rejects them: ' + str(err) + '. the secret does not belong to this client.')
    sys.exit(0 if err == 'invalid_grant' else 1)
