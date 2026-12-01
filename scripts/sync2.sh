#!/bin/bash
# copy finished v2 tables from the build bucket (us-east-1, beside OpenAlex) to the serving bucket (us-east-2). server-side copy; nothing passes through this machine.
for f in "$@"; do aws s3 sync "s3://${ACADEMIA_WORKS:?set ACADEMIA_WORKS to the S3 bucket the build works in}/w2/$f/" "s3://${ACADEMIA_BUCKET:?set ACADEMIA_BUCKET to the S3 bucket the map is served from}/v2/$f/" --source-region us-east-1 --region us-east-2 --only-show-errors --delete && echo "synced $f"; done
