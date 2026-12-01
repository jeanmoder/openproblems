#!/bin/bash
# build v2 tables in Athena from scripts/sql/v2/<name>.sql.   usage: build2.sh name [name ...]
# a file may carry one directive line:   -- bucket: <integer expression over the query's columns> <count>
# which writes exactly <count> files, one per bucket, named by bucket number, so the server can open the one file a key lives in.
# string keys use mod(crc32(to_utf8(key)), N), which Node computes identically with zlib.crc32.
cd "$(dirname "$0")"; export AWS_DEFAULT_REGION=us-east-1
W=s3://${ACADEMIA_WORKS:?set ACADEMIA_WORKS to the S3 bucket the build works in}/w2
for f in "$@"; do
  [ -f sql/v2/$f.sql ] || { echo "no sql/v2/$f.sql"; continue; }
  SQL=$(grep -v '^--' sql/v2/$f.sql); B=$(grep -m1 '^-- bucket:' sql/v2/$f.sql | sed 's/^-- bucket: *//')
  ./athena.sh "drop table if exists academia.v2_$f" 2>/dev/null; aws s3 rm "$W/$f/" --recursive --only-show-errors
  WITH="format='parquet', write_compression='zstd', external_location='$W/$f/'"
  if [ -n "$B" ]; then N=${B##* }; EXPR=${B% *}; WITH="$WITH, bucketed_by=ARRAY['b'], bucket_count=$N"; SQL="select cast($EXPR as integer) b, q.* from ($SQL) q"; fi
  printf '%-20s ' $f; ./athena.sh "create table academia.v2_$f with ($WITH) as $SQL" 2>&1 | tail -1
done
