#!/bin/bash
# write the web server's configuration and switch to it: run as root on the machine (deploy/setup.sh and deploy/push.sh do).
#   deploy/caddy.sh <hostname>
# the new configuration is checked before it replaces the one in use, and Caddy takes it up without dropping connections. if it does not
# pass, or Caddy will not take it, the one that was in use stays in use and this stops. neither says anything that would show the key.
set -euo pipefail
H="${1:?usage: caddy.sh <hostname>}" C=/etc/caddy/Caddyfile
hide() { sed -E 's/[0-9a-f]{64}/<key>/g' | tail -6; }
mkdir -p /var/log/caddy && chown caddy:caddy /var/log/caddy
# the configuration can hold the origin's key, so only root and Caddy may read it
( umask 077; "$(dirname "$0")/caddyfile.sh" "$H" > $C.new )
if ! caddy adapt --config $C.new --adapter caddyfile > /dev/null 2> $C.err; then
  echo "the new web server configuration does not pass; the one in use stays:"; hide < $C.err; rm -f $C.new $C.err; exit 1
fi
rm -f $C.err
[ -f $C ] && cp -p $C $C.before
install -m 640 -o root -g caddy $C.new $C && rm -f $C.new
if systemctl is-active --quiet caddy; then
  if ! systemctl reload caddy; then
    echo "Caddy would not take the new configuration; the one before it is back in place:"; journalctl -u caddy -n 6 --no-pager 2>/dev/null | hide
    [ -f $C.before ] && install -m 640 -o root -g caddy $C.before $C && rm -f $C.before
    exit 1
  fi
else
  systemctl restart caddy
fi
rm -f $C.before
