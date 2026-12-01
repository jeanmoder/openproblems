#!/bin/bash
# ship a new version of the server: run as root on the machine from a fresh copy of this folder (deploy/push.sh does it from your computer).
# the page checks the API version, so a brief mismatch during the restart shows a notice rather than breaking.
set -euo pipefail
deps=0; { cmp -s package-lock.json /opt/openproblems/package-lock.json && [ -d /opt/openproblems/node_modules ]; } || deps=1
rsync -a --delete --exclude node_modules --exclude data --exclude .git --exclude .venv --exclude .g6 --exclude .duckdb --exclude docs --exclude pitch --exclude tests --exclude .env --exclude '.env.*' --exclude '*.pem' --exclude .dev.vars --exclude reviews --exclude gc.xml ./ /opt/openproblems/
[ $deps = 0 ] || ( cd /opt/openproblems && npm ci --omit=dev )       # only when the list of packages changed: the running site keeps its modules otherwise
chown -R openproblems:openproblems /opt/openproblems
install -m 644 deploy/openproblems.service /etc/systemd/system/openproblems.service && systemctl daemon-reload
systemctl restart openproblems
for _ in $(seq 1 48); do curl -fsS http://127.0.0.1:4848/healthz 2>/dev/null && break; sleep 5; done; echo
curl -fsS -o /dev/null http://127.0.0.1:4848/healthz || { echo "the site did not come back. its last lines:"; journalctl -u openproblems -n 40 --no-pager; exit 1; }
