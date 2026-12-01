#!/bin/bash
# every English abstract since 2021, rebuilt once from OpenAlex's word->positions form into plain text in our own bucket,
# so that problems, aims and anything else can be re-extracted cheaply. One pass over all works exceeds Athena's 30-minute
# limit, so the snapshot is cut into date ranges; days too large for one query are further split by the last digit of the id.
cd "$(dirname "$0")"; export AWS_DEFAULT_REGION=us-east-1
W=s3://${ACADEMIA_WORKS:?set ACADEMIA_WORKS to the S3 bucket the build works in}/w1/abs; N=${1:-44}; PAR=${2:-22}
PLAN=$(curl -s https://openalex.s3.amazonaws.com/data/parquet/works/manifest.json | python3 -c "
import sys, json, collections, math
d = collections.Counter()
for f in json.load(sys.stdin)['files']: d[f['url'].split('updated_date=')[1][:10]] += f['meta']['content_length']
days = sorted(d); target = sum(d.values()) / $N; acc = 0; lo = days[0]; out = []
for i, x in enumerate(days):
    if d[x] > 1.4 * target:                      # a day too big for one query: flush what is pending, then split the day
        if acc: out.append((lo, days[i-1], 1, 0)); acc = 0
        k = min(5, math.ceil(d[x] / target))
        out += [(x, x, k, j) for j in range(k)]
        lo = days[i+1] if i + 1 < len(days) else None
        continue
    acc += d[x]
    if acc >= target or i == len(days) - 1:
        out.append((lo, x, 1, 0)); acc = 0; lo = days[i+1] if i + 1 < len(days) else None
for o in out: print(*o)
")
echo "$PLAN" | wc -l | xargs echo chunks:
run() {
  i=$1; LO=$2; HI=$3; K=$4; J=$5; T=abs_c$(printf %03d $i)
  if aws s3 ls $W/$T/ >/dev/null 2>&1; then echo "$T exists, skipped"; return; fi
  ./athena.sh "drop table if exists academia.$T" 2>/dev/null
  SPLIT=""; [ "$K" != "1" ] && SPLIT="and mod(cast(substr(id, length(id)) as integer), $K) = $J"
  SQL="create table academia.$T with (format='parquet', write_compression='zstd', external_location='$W/$T/') as
select cast(replace(id,'https://openalex.org/W','') as bigint) wid, publication_year year, type, cited_by_count cites, fwci,
       try_cast(replace(primary_topic.id,'https://openalex.org/T','') as integer) topic,
       try(array_join(transform(array_sort(flatten(transform(map_entries(cast(json_parse(abstract_inverted_index) as map(varchar, array(integer)))),
            e -> transform(e[2], p -> cast(row(p, e[1]) as row(p integer, w varchar)))))), x -> x.w), ' ')) txt
from academia.oa_works
where updated_date between '$LO' and '$HI' $SPLIT and publication_year between 2021 and 2026 and language = 'en'
  and not coalesce(is_xpac,false) and not coalesce(is_retracted,false) and not coalesce(is_paratext,false) and primary_topic.id is not null
  and type in ('article','review','preprint','conference-paper','book-chapter','dissertation','report')
  and length(abstract_inverted_index) between 500 and 60000"
  echo "$T $LO..$HI $J/$K $(./athena.sh "$SQL" 2>&1 | tail -1)"
}
export -f run; export W
i=0; echo "$PLAN" | while read LO HI K J; do i=$((i+1)); echo "$i $LO $HI $K $J"; done | xargs -P $PAR -L 1 bash -c 'run "$@"' _
./athena.sh "drop table if exists academia.abs" 2>/dev/null
./athena.sh "create external table academia.abs (wid bigint, year int, type string, cites int, fwci double, topic int, txt string) stored as parquet location '$W/'"
