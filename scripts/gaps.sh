#!/bin/bash
# open-problem sentences from abstracts. One pass over all works exceeds Athena's 30-minute limit,
# so the snapshot is cut into date ranges of equal size, run side by side, each writing its own folder.
cd "$(dirname "$0")"; export AWS_DEFAULT_REGION=us-east-1
W=s3://${ACADEMIA_WORKS:?set ACADEMIA_WORKS to the S3 bucket the build works in}/w1/gaps; N=${1:-20}
RANGES=$(curl -s https://openalex.s3.amazonaws.com/data/parquet/works/manifest.json | python3 -c "
import sys, json, collections
d = collections.Counter()
for f in json.load(sys.stdin)['files']: d[f['url'].split('updated_date=')[1][:10]] += f['meta']['content_length']
days = sorted(d); target = sum(d.values()) / $N; acc = 0; lo = days[0]
for i, x in enumerate(days):
    acc += d[x]
    if acc >= target or i == len(days) - 1:
        print(lo, x); acc = 0
        if i + 1 < len(days): lo = days[i + 1]
")
BODY=$(grep -v '^--' sql/02_gaps.sql | sed '1d')
i=0
while read LO HI; do
  i=$((i+1)); T=gaps_c$(printf %02d $i)
  if aws s3 ls $W/$T/ >/dev/null 2>&1; then echo "$T exists, skipped"; continue; fi
  ( ./athena.sh "drop table if exists academia.$T" 2>/dev/null
    SQL="create table academia.$T with (format='parquet', write_compression='zstd', external_location='$W/$T/') as ${BODY/where publication_year between 2022/where updated_date between '$LO' and '$HI' and publication_year between 2022}"
    echo "$T $LO..$HI $(./athena.sh "$SQL" 2>&1 | tail -1)" ) &
done <<< "$RANGES"
wait
./athena.sh "drop table if exists academia.gaps" 2>/dev/null
./athena.sh "create external table academia.gaps (wid bigint, year int, cites int, fwci double, topic int, sentence string) stored as parquet location '$W/'"
