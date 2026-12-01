#!/bin/bash
# ship this folder: the server to the origin machine, then the Worker and the files in public/ to Cloudflare. run it from your own computer.
#   deploy/push.sh            both halves, the server first
#   deploy/push.sh edge       only Cloudflare: the Worker and the files in public/
#   deploy/push.sh secrets    send the secret settings in ./.env (Google sign-in) to the machine, showing only their names, and restart
#   deploy/push.sh rotate     replace the key the two halves share, without the site going away: do it whenever the key may have got out
#   deploy/push.sh caddy      write the web server's configuration on the machine again (deploy/caddyfile.sh) and switch to it
#   deploy/push.sh ssh        just open a shell on the machine
#   deploy/push.sh logs       the server's last lines
#   deploy/push.sh smoke      check on the machine that every kind of page answers
# ssh to the machine is open only to the address this was last run from; each run moves it to where you are now.
set -euo pipefail
cd "$(dirname "$0")/.."
. deploy/common.sh
IP=$(address)
open_ports
case "${1:-}" in
  ssh) exec ssh -i "$KEY" -o StrictHostKeyChecking=accept-new "ubuntu@$IP" ;;
  logs) on_machine "sudo journalctl -u openproblems -n ${2:-60} --no-pager"; exit 0 ;;
  edge) edge; exit 0 ;;
  caddy) upload; on_machine "cd openproblems && sudo deploy/caddy.sh ${IP//./-}.sslip.io"; echo "the web server on the machine has its configuration again."; exit 0 ;;
  rotate)
    # the machine first accepts the old key and a new one, then Cloudflare is given the new one, then the machine forgets the old one.
    # at no point do the two halves disagree, and neither key is ever shown
    upload
    # if the machine will not take the new configuration, its key file is put back as it was, so that the file never names a key the machine does not accept
    on_machine "set -e; cd openproblems; K=/etc/openproblems-origin.key; sudo test -s \$K; sudo cp -p \$K \$K.old; openssl rand -hex 32 | sudo install -m 600 /dev/stdin \$K; sudo deploy/caddy.sh ${IP//./-}.sslip.io || { sudo mv -f \$K.old \$K; echo 'the key was left as it was.'; exit 1; }"
    edge
    sleep 20                                            # requests already on their way with the old key finish
    on_machine "set -e; cd openproblems; sudo rm -f /etc/openproblems-origin.key.old; sudo deploy/caddy.sh ${IP//./-}.sslip.io"
    echo "the key is replaced: the machine and Cloudflare share a new one, and the old one opens nothing."; exit 0 ;;
  secrets) upload; secrets; echo "the server is restarting with them."; exit 0 ;;
  # the check that every kind of page answers, made on the machine itself: there it is not a visitor, so a wall (FREE_PROBLEMS) does not cut its lists
  smoke) on_machine "cd openproblems && node scripts/smoke.mjs http://127.0.0.1:\$(sudo grep -E '^PORT=' /etc/openproblems.env | cut -d= -f2 || echo 4848)"; exit 0 ;;
esac
upload
on_machine "cd openproblems && sudo deploy/update.sh"
edge
echo "shipped: the server on $IP, and the Worker on Cloudflare."
