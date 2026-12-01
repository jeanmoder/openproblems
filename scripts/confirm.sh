#!/bin/bash
# confirm an account's address by hand, as whoever runs the server. this is how the first admin comes to be: an address in ADMIN_EMAILS is
# an admin only once it is confirmed, and before mail is set up nobody can confirm theirs with a link.
#   scripts/confirm.sh you@example.org [--yes] [table]
# it shows the account first (name, kind, when it was made) and asks, so that you confirm the account you made and not someone else's.
set -euo pipefail
EMAIL=$(printf '%s' "${1:?usage: scripts/confirm.sh <email> [--yes] [table]}" | tr 'A-Z' 'a-z'); shift
YES=0; if [ "${1:-}" = "--yes" ]; then YES=1; shift; fi
TABLE="${1:-openproblems}" REGION="${COMMUNITY_REGION:-us-east-2}"
[[ "$EMAIL" =~ ^[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}$ ]] || { echo "that does not look like an address"; exit 1; }
KEY="{\"pk\":{\"S\":\"U#$EMAIL\"},\"sk\":{\"S\":\"P\"}}"
ROW=$(aws dynamodb get-item --region "$REGION" --table-name "$TABLE" --key "$KEY" --consistent-read --projection-expression '#n, kind, created, email_ok' --expression-attribute-names '{"#n":"name"}' --query 'Item.[name.S, kind.S, created.N, email_ok.N]' --output text)
[ -n "$ROW" ] && [ "$ROW" != None ] || { echo "no account with that address in the table $TABLE. make it on the site first."; exit 1; }
IFS=$'\t' read -r NAME KIND CREATED OK <<<"$ROW"
echo "account:  $NAME ($KIND), made $(python3 -c "import sys,datetime; print(datetime.datetime.fromtimestamp(int(sys.argv[1])/1000).strftime('%Y-%m-%d %H:%M:%S'))" "$CREATED") local time"
if [ "$OK" != None ] && [ -n "$OK" ]; then echo "its address is already confirmed."; exit 0; fi
if [ $YES = 0 ]; then read -r -p "is this the account you made? type yes to confirm its address: " ok; [ "$ok" = yes ] || exit 1; fi
aws dynamodb update-item --region "$REGION" --table-name "$TABLE" --key "$KEY" --condition-expression 'attribute_exists(pk)' \
  --update-expression 'SET email_ok = if_not_exists(email_ok, :t), email_ok_by = :by' \
  --expression-attribute-values "{\":t\":{\"N\":\"$(python3 -c 'import time; print(int(time.time()*1000))')\"},\":by\":{\"S\":\"whoever runs the server\"}}" >/dev/null
echo "confirmed. reload the account page: if the address is in ADMIN_EMAILS, the account is now an admin."
