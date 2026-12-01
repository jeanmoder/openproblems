#!/bin/bash
# run one Athena statement in us-east-1 (same region as the OpenAlex bucket) and wait for it. usage: athena.sh "<sql>" [print]
export AWS_DEFAULT_REGION=us-east-1
OUT=s3://${ACADEMIA_WORKS:?set ACADEMIA_WORKS to the S3 bucket the build works in}/athena-results/
SQL=${1//\$\{ACADEMIA_WORKS\}/$ACADEMIA_WORKS}; SQL=${SQL//\$\{ACADEMIA_BUCKET\}/${ACADEMIA_BUCKET:-}}       # a statement may name the buckets as ${ACADEMIA_WORKS} and ${ACADEMIA_BUCKET}
ID=$(aws athena start-query-execution --query-string "$SQL" --result-configuration OutputLocation=$OUT --query QueryExecutionId --output text) || exit 1
while :; do
  S=$(aws athena get-query-execution --query-execution-id $ID --query 'QueryExecution.[Status.State,Statistics.DataScannedInBytes,Statistics.TotalExecutionTimeInMillis,Status.StateChangeReason]' --output text)
  case "$S" in SUCCEEDED*|FAILED*|CANCELLED*) break;; esac; sleep 3
done
echo "$S" | awk -F'\t' '{printf "%s  scanned %.2f GB  %.0fs  %s\n",$1,$2/1e9,$3/1000,($4=="None"?"":$4)}' >&2
case "$S" in SUCCEEDED*) [ -n "$2" ] && aws athena get-query-results --query-execution-id $ID --max-items 60 --query 'ResultSet.Rows[].Data[].VarCharValue' --output text | tr '\t' ' ' | fold -w 600; exit 0;; esac; exit 1
