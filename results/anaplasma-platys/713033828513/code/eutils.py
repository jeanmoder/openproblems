"""Minimal NCBI E-utilities client: no API key, <=3 requests/second, generic tool name, no email.

Used by harvest.py and verify.py.
"""
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "research-script"          # generic tool name, no email, no API key
UA = "research-script/1.0"
MIN_INTERVAL = 0.4                # <= 2.5 req/s, under the 3 req/s cap
_last = [0.0]


def _throttle():
    dt = time.time() - _last[0]
    if dt < MIN_INTERVAL:
        time.sleep(MIN_INTERVAL - dt)
    _last[0] = time.time()


def _get(endpoint, params, tries=4):
    params = dict(params)
    params["tool"] = TOOL
    url = BASE + endpoint + "?" + urllib.parse.urlencode(params)
    last_err = None
    for attempt in range(tries):
        _throttle()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=120) as fh:
                return fh.read()
        except Exception as exc:                 # transient 429/500s
            last_err = exc
            time.sleep(2.0 * (attempt + 1))
    raise RuntimeError("E-utilities failed for %s: %s" % (url, last_err))


def esearch_count(db, term):
    """Return (count, webenv, query_key) for a search, retmax=0."""
    raw = _get("esearch.fcgi", {"db": db, "term": term, "retmax": 0, "usehistory": "y"})
    root = ET.fromstring(raw)
    cnt = int(root.findtext("Count"))
    return cnt, root.findtext("WebEnv"), root.findtext("QueryKey")


def esearch_ids(db, term, retmax_total=100000, chunk=500):
    """Return the full UID list for a search."""
    ids = []
    cnt, _, _ = esearch_count(db, term)
    cnt = min(cnt, retmax_total)
    start = 0
    while start < cnt:
        raw = _get("esearch.fcgi", {"db": db, "term": term,
                                    "retstart": start, "retmax": chunk})
        root = ET.fromstring(raw)
        got = [e.text for e in root.findall("./IdList/Id")]
        if not got:
            break
        ids.extend(got)
        start += len(got)
    return ids, cnt


def efetch(db, ids, rettype, retmode, chunk=200):
    """Yield raw payload blocks for batches of UIDs (POST-free; ids via GET)."""
    for i in range(0, len(ids), chunk):
        batch = ids[i:i + chunk]
        yield _get("efetch.fcgi", {"db": db, "id": ",".join(batch),
                                   "rettype": rettype, "retmode": retmode})
