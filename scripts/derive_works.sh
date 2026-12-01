#!/bin/bash
# build the ranked tables from the slim works / gaps / awards tables. usage: derive_works.sh [name ...]   (default: all in scripts/sql/d)
cd "$(dirname "$0")"; W=s3://${ACADEMIA_WORKS:?set ACADEMIA_WORKS to the S3 bucket the build works in}/w1/d
for f in ${@:-$(ls sql/d/*.sql | xargs -n1 basename | sed 's/\.sql$//')}; do
  ./athena.sh "drop table if exists academia.d_$f" 2>/dev/null; aws s3 rm $W/$f/ --recursive --only-show-errors --region us-east-1
  printf '%-16s ' $f; ./athena.sh "create table academia.d_$f with (format='parquet', write_compression='zstd', external_location='$W/$f/') as $(grep -v '^--' sql/d/$f.sql)" 2>&1 | tail -1
done
