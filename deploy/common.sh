# shared by deploy/launch.sh and deploy/push.sh, which run on your own computer. it names what they create and how they reach it.
REGION=us-east-2 NAME=openproblems-1 IPNAME=openproblems-ip IAMUSER=openproblems-server KEY="$HOME/.ssh/lightsail-$REGION.pem"
WORKER=openproblems
sail() { aws lightsail "$@" --region $REGION; }
wrangler() { npx --yes wrangler@4 "$@"; }
address() { sail get-static-ip --static-ip-name $IPNAME --query staticIp.ipAddress --output text; }
# the web ports stay open so that the machine can renew its certificate, but it answers only requests that carry the origin's key.
# ssh is open only to the address this is run from (run it again from a new place and ssh moves there)
open_ports() {
  local me; me=$(curl -fsS https://checkip.amazonaws.com)
  sail put-instance-public-ports --instance-name $NAME --port-infos \
    '{"fromPort":80,"toPort":80,"protocol":"tcp"}' '{"fromPort":443,"toPort":443,"protocol":"tcp"}' \
    "{\"fromPort\":22,\"toPort\":22,\"protocol\":\"tcp\",\"cidrs\":[\"$me/32\"],\"ipv6Cidrs\":[]}" >/dev/null
}
on_machine() { ssh -i "$KEY" -o StrictHostKeyChecking=accept-new -o ConnectTimeout=10 "ubuntu@$IP" "$@"; }
# copy what the server needs and nothing else: no tests, no documents, no local data, no keys
upload() {
  rsync -az --delete -e "ssh -i $KEY -o StrictHostKeyChecking=accept-new" --exclude node_modules --exclude data --exclude .git --exclude .venv --exclude .g6 \
    --exclude '*.pem' --exclude .idea --exclude .claude --exclude .DS_Store --exclude .wrangler --exclude .dev.vars --exclude .env --exclude '.env.*' --exclude docs --exclude pitch --exclude tests --exclude reviews --exclude gc.xml ./ "ubuntu@$IP:openproblems/"
}
# deploy the Worker and the files in public/ to Cloudflare, handing it the two things it needs to reach the origin: the origin's address,
# which is worked out from the machine's own, and the key the origin asks for, which is read from the machine. both go as secrets of the
# Worker, through a file only this user can read, which is removed again; neither is printed, and neither is written in the repository
edge() {
  local tmp; tmp=$(mktemp -d); chmod 700 "$tmp"
  ( umask 077; printf 'ORIGIN=https://%s.sslip.io\nORIGIN_KEY=%s\n' "${IP//./-}" "$(on_machine 'sudo cat /etc/openproblems-origin.key')" > "$tmp/secrets" )
  local rc=0
  if [ "$(wc -c < "$tmp/secrets")" -lt 110 ]; then echo "the machine has no origin key (/etc/openproblems-origin.key): run deploy/launch.sh"; rc=1
  else
    # Cloudflare's own API sometimes answers 503 for a moment. the server may already be on the new version by now, and the pages have to
    # match it, so this is tried again before giving up
    for try in 1 2 3 4; do rc=0; wrangler deploy --secrets-file "$tmp/secrets" && break || rc=$?; echo "Cloudflare did not take it (try $try); trying again shortly"; sleep 15; done
  fi
  rm -rf "$tmp"; return $rc
}
# settings that are secrets and live in a .env file beside this folder's code, which is never uploaded as a file. this sends the ones the
# site knows about straight from that file to the machine's settings, through the connection and nowhere else: nothing is shown but names.
# the names may be written in either case in the .env
SECRET_KEYS="GOOGLE_CLIENT_ID GOOGLE_CLIENT_SECRET"
secrets() {
  [ -f .env ] || { echo "there is no .env in this folder"; return 1; }
  python3 -c '
import re, sys
want, out = sys.argv[1].split(), {}
for line in open(".env", encoding="utf-8", errors="ignore"):
    m = re.match(r"\s*(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*?)\s*$", line)
    if not m: continue
    k, v = m.group(1).upper(), m.group(2)
    if len(v) >= 2 and v[0] == v[-1] and v[0] in "\"\x27": v = v[1:-1]
    if k in want and v: out[k] = v
sys.stdout.write("".join(k + "=" + v + "\n" for k, v in out.items()))
sys.stderr.write("found in .env: " + (", ".join(sorted(out)) or "none of " + " ".join(want)) + "\n")
' "$SECRET_KEYS" | on_machine "sudo python3 openproblems/deploy/merge-env.py $SECRET_KEYS"
  # Google is asked whether it takes the pair. if it does not, the secret is taken off the machine again, so that the site does not offer a sign-in that fails
  on_machine "sudo python3 openproblems/deploy/check-google.py || { sudo sed -i '/^GOOGLE_CLIENT_SECRET=/d' /etc/openproblems.env; echo 'so signing in with Google stays off until the right secret is in .env'; }; sudo systemctl restart openproblems"
}
