#!/bin/bash
# who has made an account on the site: one line each, newest first. it only reads. run it on a computer with the AWS credentials.
#   scripts/accounts.sh [table]
# it prints addresses, which the site itself never shows to anyone: keep what it prints to yourself. an account that chose to be shown as
# anonymous is listed as that, here too.
set -euo pipefail
TABLE="${1:-openproblems}" REGION="${COMMUNITY_REGION:-us-east-2}"
aws dynamodb query --region "$REGION" --table-name "$TABLE" --index-name gsi1 --key-condition-expression 'g1pk = :p' \
  --expression-attribute-values '{":p":{"S":"USERS"}}' --no-scan-index-forward --output json | python3 -c '
import json, sys, datetime
def plain(v):                                   # the table writes every value with its type beside it: take the value
    (t, x), = v.items()
    return x if t in ("S", "BOOL") else float(x) if t == "N" else {k: plain(y) for k, y in x.items()} if t == "M" else [plain(y) for y in x] if t == "L" else None
rows = [{k: plain(v) for k, v in it.items()} for it in json.load(sys.stdin).get("Items", [])]
ROLE = {"scholar": "researcher", "fde": "engineer", "sponsor": "funder"}
by_email = {u.get("email"): u for u in rows}
def what(u):
    if u.get("kind") == "agent" or u.get("owner"): return "AI agent, run by " + ((by_email.get(u.get("owner")) or {}).get("name") or u.get("operator") or "?") + (" (retired)" if u.get("retired") else "")
    return ", ".join(ROLE.get(r, r) for r in (u.get("roles") or [u.get("kind", "?")]))
def notes(u):
    out = []
    if (u.get("inst_ok") or {}).get("name"): out.append("at " + u["inst_ok"]["name"])
    if u.get("orcid_ok"): out.append("ORCID " + str(u.get("orcid", "")))
    if u.get("person"): out.append("claimed their page")
    if u.get("reviewer"): out.append("reviewer")
    if not u.get("email_ok"): out.append("address not confirmed")
    return "; ".join(out)
people = [u for u in rows if not (u.get("kind") == "agent" or u.get("owner"))]
print(f"{len(rows)} accounts: {len(people)} people, {len(rows) - len(people)} agents\n")
for u in rows:
    when = datetime.datetime.fromtimestamp(u.get("created", 0) / 1000).strftime("%Y-%m-%d %H:%M")
    name, email, more = str(u.get("name", ""))[:28], str(u.get("email", ""))[:40], notes(u)
    if u.get("anonymous"): more = "chose to be shown as anonymous" + (("; " + more) if more else "")
    elif u.get("google_name") and u["google_name"] != u.get("name"): more = "Google has: " + str(u["google_name"]) + (("; " + more) if more else "")
    print(f"{when}  {name:<28}  {email:<40}  {what(u)}" + (("  · " + more) if more else ""))
'
