#!/bin/bash
# one-time setup on a fresh Ubuntu 24.04 machine in us-east-2 (2 vCPU, 2 GB RAM is enough). run as root from a copy of this folder.
#   sudo deploy/setup.sh <hostname>
# <hostname> is the name this machine answers at and gets its certificate for: its own <address>.sslip.io name.
# the settings must be in /etc/openproblems.env (deploy/env.example lists them) and, for an origin behind Cloudflare, the key in
# /etc/openproblems-origin.key; deploy/launch.sh writes both before it calls this. safe to run again.
set -euo pipefail
HOSTNAME_="${1:?usage: setup.sh <hostname>}"
export DEBIAN_FRONTEND=noninteractive
apt-get update && apt-get install -y curl ca-certificates gnupg debian-keyring debian-archive-keyring apt-transport-https rsync
command -v node >/dev/null || { curl -fsSL https://deb.nodesource.com/setup_22.x | bash - && apt-get install -y nodejs; }
if ! command -v caddy >/dev/null; then
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/gpg.key | gpg --dearmor --yes -o /usr/share/keyrings/caddy-stable-archive-keyring.gpg
  curl -1sLf https://dl.cloudsmith.io/public/caddy/stable/debian.deb.txt > /etc/apt/sources.list.d/caddy-stable.list
  apt-get update && apt-get install -y caddy
fi
# a little swap, so that installing packages on 2 GB is slow rather than fatal. the site itself is not allowed to swap (see the unit)
[ -n "$(swapon --show --noheadings)" ] || { fallocate -l 1G /swapfile && chmod 600 /swapfile && mkswap /swapfile >/dev/null && swapon /swapfile && echo '/swapfile none swap sw 0 0' >> /etc/fstab; }

id openproblems >/dev/null 2>&1 || useradd --system --home /opt/openproblems --shell /usr/sbin/nologin openproblems
mkdir -p /opt/openproblems
rsync -a --delete --exclude node_modules --exclude data --exclude .git --exclude .venv --exclude .g6 --exclude .duckdb --exclude docs --exclude pitch --exclude tests --exclude .env --exclude '.env.*' --exclude '*.pem' --exclude .dev.vars --exclude reviews --exclude gc.xml ./ /opt/openproblems/
mkdir -p /opt/openproblems/.duckdb
( cd /opt/openproblems && npm ci --omit=dev )
chown -R openproblems:openproblems /opt/openproblems
[ -f /etc/openproblems.env ] || { install -m 600 deploy/env.example /etc/openproblems.env; echo "edit /etc/openproblems.env, then: systemctl restart openproblems"; }

install -m 644 deploy/openproblems.service /etc/systemd/system/openproblems.service
# the machine's own log of the server's lines is kept as long as the web server's: thirty days, which is what the privacy policy says
mkdir -p /etc/systemd/journald.conf.d && printf '[Journal]\nMaxRetentionSec=30day\nSystemMaxUse=300M\n' > /etc/systemd/journald.conf.d/openproblems.conf && systemctl restart systemd-journald
systemctl daemon-reload && systemctl enable openproblems && systemctl restart openproblems
deploy/caddy.sh "$HOSTNAME_"

# the server reads the map from S3 as it starts, which takes a while on a small machine
for _ in $(seq 1 48); do curl -fsS http://127.0.0.1:4848/healthz 2>/dev/null && break; sleep 5; done; echo
curl -fsS -o /dev/null http://127.0.0.1:4848/healthz || { echo "the site did not come up. its last lines:"; journalctl -u openproblems -n 40 --no-pager; exit 1; }
echo "up on this machine, answering at $HOSTNAME_$([ -r /etc/openproblems-origin.key ] && echo ' to requests that carry the key only')."
