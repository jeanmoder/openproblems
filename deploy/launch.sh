#!/bin/bash
# put openproblems on the public internet. it has two halves:
#   the edge, on Cloudflare   a Worker (wrangler.jsonc, cloudflare/worker.mjs). Cloudflare serves the files in public/ and holds the domain;
#                             the Worker passes every other request on
#   the origin, on AWS        one small machine that holds the query engine, beside the data it reads, and answers only that Worker
# this script makes the origin, gives both halves the same key, and deploys the Worker. it creates things that cost money and are public.
#   deploy/launch.sh [--yes] <admin email> <public hostname>
# it needs the AWS CLI signed in, and Wrangler signed in to the Cloudflare account that will hold the domain (npx wrangler login).
#
# what it creates in us-east-2, beside the data bucket and the platform table:
#   - a Lightsail machine "openproblems-1" (Ubuntu 24.04, 2 GB, $12 a month) with a fixed address "openproblems-ip"
#   - an IAM user "openproblems-server" that can only read the map and use the platform table (deploy/iam-policy.json), and one access key for it
# and on Cloudflare: a Worker "openproblems" with the files in public/.
# nothing is served from the computer you run this on, and nobody reaches the machine except through Cloudflare.
#
# the domain: add <public hostname> to the Cloudflare account and point its name servers there. then put the two custom domains into
# wrangler.jsonc (they are there, commented out) and run deploy/push.sh. until then the site answers at the Worker's workers.dev address.
#
# safe to run again: what exists is kept, including the settings on the machine (/etc/openproblems.env), the access key in them and the
# origin's key. later versions go up with deploy/push.sh. to remove everything: deploy/launch.sh --teardown
set -euo pipefail
cd "$(dirname "$0")/.."
. deploy/common.sh

if [ "${1:-}" = "--teardown" ]; then
  read -r -p "delete the Worker $WORKER, the machine $NAME, its address and the IAM user $IAMUSER? type yes: " ok; [ "$ok" = yes ] || exit 1
  wrangler delete --name $WORKER || true
  sail delete-instance --instance-name $NAME || true
  sail release-static-ip --static-ip-name $IPNAME || true
  for k in $(aws iam list-access-keys --user-name $IAMUSER --query 'AccessKeyMetadata[].AccessKeyId' --output text 2>/dev/null); do aws iam delete-access-key --user-name $IAMUSER --access-key-id "$k"; done
  aws iam delete-user-policy --user-name $IAMUSER --policy-name openproblems 2>/dev/null || true
  aws iam delete-user --user-name $IAMUSER 2>/dev/null || true
  echo "removed. the data bucket, the platform table and the domain's place on Cloudflare are untouched."; exit 0
fi

YES=0; if [ "${1:-}" = "--yes" ]; then YES=1; shift; fi
ADMIN="${1:?usage: deploy/launch.sh [--yes] <admin email> <public hostname>}"; HOST_="${2:?usage: deploy/launch.sh [--yes] <admin email> <public hostname>}"
BUCKET="${ACADEMIA_BUCKET:?set ACADEMIA_BUCKET to the name of the S3 bucket that holds the map}"
echo "this creates a machine at \$12 a month in $REGION, an IAM user with one access key, and a Worker on Cloudflare."
if [ $YES = 0 ]; then read -r -p "go ahead? type yes: " ok; [ "$ok" = yes ] || exit 1; fi

# 1. the machine and its address
sail get-instance --instance-name $NAME >/dev/null 2>&1 || sail create-instances --instance-names $NAME --availability-zone ${REGION}a --blueprint-id ubuntu_24_04 --bundle-id small_3_0 >/dev/null
sail get-static-ip --static-ip-name $IPNAME >/dev/null 2>&1 || sail allocate-static-ip --static-ip-name $IPNAME >/dev/null
until [ "$(sail get-instance --instance-name $NAME --query instance.state.name --output text)" = running ]; do sleep 5; done
sail attach-static-ip --static-ip-name $IPNAME --instance-name $NAME >/dev/null 2>&1 || true
IP=$(address)
ORIGIN="${IP//./-}.sslip.io"          # a public name that resolves to the machine, so that it can hold a real certificate
open_ports
[ -f "$KEY" ] || { mkdir -p "$HOME/.ssh"; sail download-default-key-pair --query privateKeyBase64 --output text > "$KEY"; chmod 600 "$KEY"; }
echo "machine $NAME is running at $IP; waiting for ssh"
until on_machine true 2>/dev/null; do sleep 5; done

# 2. the settings, with the server's own narrow credentials. made once: a second run keeps what is there
if on_machine "sudo test -f /etc/openproblems.env"; then
  echo "the machine already has its settings (/etc/openproblems.env); keeping them"
else
  aws iam get-user --user-name $IAMUSER >/dev/null 2>&1 || aws iam create-user --user-name $IAMUSER >/dev/null
  # the policy file is a pattern: the account it is for and the bucket the map is in are filled in here
  POLICY=$(sed -e "s/\${BUCKET}/$BUCKET/g" -e "s/\${ACCOUNT}/$(aws sts get-caller-identity --query Account --output text)/g" deploy/iam-policy.json)
  aws iam put-user-policy --user-name $IAMUSER --policy-name openproblems --policy-document "$POLICY"
  read -r AKID SECRET < <(aws iam create-access-key --user-name $IAMUSER --query 'AccessKey.[AccessKeyId,SecretAccessKey]' --output text)
  on_machine "sudo install -m 600 /dev/stdin /etc/openproblems.env" <<ENV
NODE_ENV=production
HOST=127.0.0.1
PORT=4848
TRUST_PROXY=1
ADMIN_EMAILS=$ADMIN
ACADEMIA_BUCKET=$BUCKET
ACADEMIA_REGION=us-east-2
COMMUNITY_TABLE=openproblems
PUBLIC_URL=https://$HOST_
MONEY_MODE=promise
SIGNIN=google
MAIL_MODE=log
DUCKDB_MEMORY=1200MB
HOME=/opt/openproblems
AWS_ACCESS_KEY_ID=$AKID
AWS_SECRET_ACCESS_KEY=$SECRET
AWS_REGION=us-east-2
ENV
  unset SECRET
fi
# the Worker names each visitor's address in this header, and the origin believes it because it answers nobody else
on_machine "sudo grep -q '^CLIENT_IP_HEADER=' /etc/openproblems.env || echo 'CLIENT_IP_HEADER=x-client-ip' | sudo tee -a /etc/openproblems.env >/dev/null"
# the origin's key is made on the machine and never shown
on_machine "sudo test -s /etc/openproblems-origin.key || openssl rand -hex 32 | sudo install -m 600 /dev/stdin /etc/openproblems-origin.key"

# 3. the origin: copy the code and set it up
upload
on_machine "cd openproblems && sudo deploy/setup.sh $ORIGIN"

# 4. the edge: the Worker and the site's files, on Cloudflare
edge
echo
echo "the origin is $NAME at $IP and answers only the Worker. the site is at the address Wrangler printed above."
echo "the admin: make an account on the site with $ADMIN, then run scripts/confirm.sh $ADMIN here. later versions: deploy/push.sh"
