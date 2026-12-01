#!/bin/bash
# make or remove a platform table.     scripts/table.sh create <name>     scripts/table.sh delete <name>
# every platform table has the same layout: keys pk + sk, one index gsi1 on g1pk + g1sk, and items that expire by `ttl`.
# billing is per request, so an idle table costs nothing. a table that is not a test table also gets point-in-time recovery and deletion protection.
# "delete" only removes tables with "test" in the name: the tests run against a throwaway table, e.g. openproblems_test.
set -euo pipefail
REGION=${COMMUNITY_REGION:-us-east-2}; CMD=${1:?usage: table.sh create|delete <name>}; NAME=${2:?table name}
case "$CMD" in
  create)
    aws dynamodb create-table --region "$REGION" --table-name "$NAME" --billing-mode PAY_PER_REQUEST \
      --attribute-definitions AttributeName=pk,AttributeType=S AttributeName=sk,AttributeType=S AttributeName=g1pk,AttributeType=S AttributeName=g1sk,AttributeType=S \
      --key-schema AttributeName=pk,KeyType=HASH AttributeName=sk,KeyType=RANGE \
      --global-secondary-indexes 'IndexName=gsi1,KeySchema=[{AttributeName=g1pk,KeyType=HASH},{AttributeName=g1sk,KeyType=RANGE}],Projection={ProjectionType=ALL}' >/dev/null
    aws dynamodb wait table-exists --region "$REGION" --table-name "$NAME"
    aws dynamodb update-time-to-live --region "$REGION" --table-name "$NAME" --time-to-live-specification Enabled=true,AttributeName=ttl >/dev/null
    case "$NAME" in *test*) ;; *)
      aws dynamodb update-continuous-backups --region "$REGION" --table-name "$NAME" --point-in-time-recovery-specification PointInTimeRecoveryEnabled=true >/dev/null
      aws dynamodb update-table --region "$REGION" --table-name "$NAME" --deletion-protection-enabled >/dev/null ;;
    esac
    echo "created $NAME in $REGION" ;;
  delete)
    case "$NAME" in *test*) ;; *) echo "refusing: only tables with 'test' in the name are deleted here"; exit 1 ;; esac
    aws dynamodb delete-table --region "$REGION" --table-name "$NAME" >/dev/null && echo "deleted $NAME" ;;
  *) echo "usage: table.sh create|delete <name>"; exit 1 ;;
esac
