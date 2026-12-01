#!/bin/bash
# prints the Caddy configuration for the machine. Caddy obtains and renews the certificate for <hostname> itself.
#   deploy/caddyfile.sh <hostname>
# when /etc/openproblems-origin.key exists the machine is an origin behind Cloudflare: it answers only requests that carry that key, which
# the Worker sends (cloudflare/worker.mjs), and tells everyone else that this is not the site's address. while a key is being replaced
# (deploy/push.sh rotate) the one before it sits in /etc/openproblems-origin.key.old and is accepted too, so that the site does not blink.
# without the file, the machine serves the site to anyone at <hostname>.
# the access log keeps visitors' network addresses, to look into abuse, for thirty days, which is what the privacy policy says. it does not
# keep the key, and it does not keep the one-time codes that pass through addresses when someone signs in. it is cut off at 50 MB a file
# and ten files, so that requests nobody answers cannot fill the disk.
set -euo pipefail
H="${1:?usage: caddyfile.sh <hostname>}" KEYFILE=/etc/openproblems-origin.key
echo "# written by deploy/caddyfile.sh"
echo "$H {"
printf '\tencode zstd gzip\n\theader Strict-Transport-Security "max-age=31536000"\n'
if [ -r "$KEYFILE" ]; then
  # one line for each key that is accepted: lines that name the same header are alternatives
  printf '\t@worker {\n\t\theader X-Origin-Key %s\n' "$(cat "$KEYFILE")"
  [ -r "$KEYFILE.old" ] && printf '\t\theader X-Origin-Key %s\n' "$(cat "$KEYFILE.old")"
  printf '\t}\n'
  printf '\thandle @worker {\n\t\treverse_proxy 127.0.0.1:4848 {\n\t\t\theader_up -X-Origin-Key\n\t\t}\n\t}\n'
  printf '\thandle {\n\t\trespond "this is not the address of the site." 403\n\t}\n'
else
  printf '\treverse_proxy 127.0.0.1:4848\n'
fi
printf '\tlog {\n\t\toutput file /var/log/caddy/access.log {\n\t\t\troll_size 50MiB\n\t\t\troll_keep 10\n\t\t\troll_keep_for 720h\n\t\t}\n\t\tformat filter {\n\t\t\twrap json\n\t\t\trequest>headers>X-Origin-Key delete\n'
printf '\t\t\trequest>uri query {\n'; for q in code state google orcid_code token; do printf '\t\t\t\tdelete %s\n' "$q"; done; printf '\t\t\t}\n\t\t}\n\t}\n}\n'
