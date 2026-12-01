"""Local, resumable public-contact audit of the complete openproblems catalogue.

Reads the exported source tables; never sends email or changes the live site.
Network dependencies: aiohttp, certifi. Results and evidence stay in docs/outreach.
"""
import argparse
import asyncio
import collections
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import html
from html.parser import HTMLParser
import ipaddress
import json
from pathlib import Path
import re
import socket
import ssl
import time
from urllib.parse import unquote, urljoin, urlsplit, urlunsplit

import aiohttp
import certifi

BASE = Path(__file__).resolve().parents[1] / 'docs/outreach/journals-conferences-2026-11-30'
DATA = BASE / 'source-data'
DATE = '2026-11-30'
EMAIL = re.compile(r"[a-zA-Z0-9.!#$%&'*+/=?^_`{|}~-]+@[a-zA-Z0-9](?:[a-zA-Z0-9.-]*[a-zA-Z0-9])?\.[a-zA-Z]{2,24}")
ROLE = re.compile(r'editor|journal|secretar|conference|^info(?:[._-]|$)|^contact(?:[._-]|$)|^office(?:[._-]|$)|^admin(?:[._-]|$)|^enquir|^inquir|^general(?:[._-]|$)', re.I)
BAD = re.compile(r'noreply|no-reply|privacy|copyright|permission|reprint|advert|marketing|sales|subscribe|subscription|webmaster|abuse|support|example|sentry|wixpress|email\.com$|domain\.com$', re.I)
CONTACT = re.compile(r'contact|editorial.?office|secretariat|kontakt|contato|contacto|ileti[sş]im', re.I)
GENERIC = set('the a an of and for in on at to international journal review research science sciences proceedings conference annual society association transactions letters european american british advances studies de la le der und des'.split())
ARCHIVE = ('jstor.org', 'books.google.', 'ci.nii.ac.jp', 'search.proquest.', 'worldcat.org', 'issn.org', 'catalog.', 'catalogue.', 'dblp.org', 'archive.org', 'archive-it.org')


def norm(value):
    return ' '.join(re.findall(r'\w+', html.unescape(value).casefold()))


def urlnorm(value):
    value = (value or '').strip()
    if not value:
        return ''
    if value.startswith('//'):
        value = 'https:' + value
    if not re.match(r'^https?://', value, re.I):
        value = 'https://' + value
    try:
        p = urlsplit(value)
        if not p.hostname or p.username or p.password or p.port not in (None, 80, 443):
            return ''
        if p.hostname in ('localhost',) or p.hostname.endswith(('.local', '.internal')):
            return ''
        try:
            if not ipaddress.ip_address(p.hostname).is_global:
                return ''
        except ValueError:
            pass
        return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path or '/', p.query, ''))
    except ValueError:
        return ''


def inventory():
    sources = list(csv.DictReader((DATA / 'sources.csv').open()))
    conf_ids = {r['id'] for r in csv.DictReader((DATA / 'conference-sources.csv').open())}
    venues = []
    for r in sources:
        if r['type'] not in ('journal', 'conference') and (r['id'] not in conf_ids or r['type'] == 'repository'):
            continue
        venues.append(dict(key='source:' + r['id'], name=r['name'], kind=r['type'],
                           publisher=r['publisher'], homepage=r['homepage'], url=urlnorm(r['homepage']),
                           catalogue_url='https://openproblems.space/journal/' + r['id'],
                           source_ref='https://openalex.org/S' + r['id'], last_year=r['last_year'],
                           rank=int(r['h'] or 0), conference_view=r['id'] in conf_ids))
    for i, r in enumerate(csv.DictReader((DATA / 'conf_site.csv').open())):
        venues.append(dict(key=f"directory:{i}", name=r['name'], kind='conference directory', publisher='',
                           homepage=r['url'], url=urlnorm(r['url']), catalogue_url='https://openproblems.space/confsites',
                           source_ref=r['ref'], last_year='', rank=0, conference_view=True))
    return venues


class Page(HTMLParser):
    def __init__(self, raw):
        super().__init__(convert_charrefs=True)
        self.parts, self.links, self.title, self.mailtos = [], [], [], []
        self.ignore = 0
        self.in_title = False
        self.anchor = None
        self.feed(raw)
        self.text = re.sub(r'\s+', ' ', ' '.join(self.parts)).strip()
        self.title = ' '.join(self.title)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag in ('script', 'style', 'svg'):
            self.ignore += 1
        if tag == 'title':
            self.in_title = True
        if tag == 'a':
            self.anchor = [attrs.get('href', ''), []]
            if self.anchor[0].lower().startswith('mailto:'):
                self.mailtos.extend(EMAIL.findall(unquote(html.unescape(self.anchor[0][7:].split('?')[0]))))
        if attrs.get('data-cfemail'):
            try:
                b = bytes.fromhex(attrs['data-cfemail'])
                decoded = ''.join(chr(v ^ b[0]) for v in b[1:])
                self.parts.append(decoded)
                self.mailtos.extend(EMAIL.findall(decoded))
            except (ValueError, IndexError):
                pass

    def handle_endtag(self, tag):
        if tag in ('script', 'style', 'svg'):
            self.ignore = max(0, self.ignore - 1)
        if tag == 'title':
            self.in_title = False
        if tag == 'a' and self.anchor:
            self.links.append((self.anchor[0], ' '.join(self.anchor[1])))
            self.anchor = None

    def handle_data(self, data):
        if not self.ignore:
            self.parts.append(data)
            if self.anchor:
                self.anchor[1].append(data)
            if self.in_title:
                self.title.append(data)


class SafeResolver(aiohttp.resolver.ThreadedResolver):
    async def resolve(self, host, port=0, family=socket.AF_INET):
        answers = await super().resolve(host, port, family)
        if any(not ipaddress.ip_address(a['host']).is_global for a in answers):
            raise OSError('non-public destination')
        return answers


def extract(page, url):
    visible = page.text
    # Decode common published obfuscations without constructing guessed addresses.
    decoded = re.sub(r'\s*[\[(]\s*at\s*[\])]\s*', '@', visible, flags=re.I)
    decoded = re.sub(r'\s*[\[(]\s*dot\s*[\])]\s*', '.', decoded, flags=re.I)
    emails = sorted(set(x.lower().strip('.').lstrip('/') for x in EMAIL.findall(decoded) + page.mailtos))
    out = []
    for email in emails:
        local, domain = email.split('@', 1)
        if BAD.search(email) or len(local) > 64 or domain.endswith(('.png', '.jpg', '.gif', '.webp', '.svg', '.css', '.js')):
            continue
        pos = decoded.lower().find(email)
        context = decoded[max(0, pos - 130):pos + len(email) + 160] if pos >= 0 else 'Published mailto link'
        out.append(dict(email=email, source_url=url, title=page.title, context=context,
                        role_like=bool(ROLE.search(local)), mailto=email in [x.lower() for x in page.mailtos]))
    return out


class Crawl:
    def __init__(self, workers):
        self.workers = workers
        self.locks = collections.defaultdict(asyncio.Lock)
        self.last = collections.defaultdict(float)
        self.failures = collections.Counter()
        self.host_block = {}
        for previous in results().values():
            h = urlsplit(previous.get('final_url') or previous['homepage']).hostname
            if previous['status'] in ('dns_or_certificate_error', 'browser_challenge', 'http_429'):
                self.host_block[h] = previous['status']
            elif previous['status'] in ('http_401', 'http_403'):
                self.failures[h] += 1
                if self.failures[h] >= 2:
                    self.host_block[h] = previous['status']
        self.count = 0
        self.requests = 0
        self.started = time.monotonic()
        self.out = (BASE / 'crawl.jsonl').open('a', buffering=1)

    async def fetch(self, session, url):
        original = url
        for _ in range(6):
            url = urlnorm(url)
            if not url:
                return {'status': 'invalid_or_nonpublic_url', 'url': original}
            host = urlsplit(url).hostname
            if host in self.host_block:
                return {'status': 'host_unavailable', 'detail': self.host_block[host], 'url': url}
            async with self.locks[host]:
                pause = .7 - (time.monotonic() - self.last[host])
                if pause > 0:
                    await asyncio.sleep(pause)
                self.last[host] = time.monotonic()
                try:
                    self.requests += 1
                    async with session.get(url, allow_redirects=False) as response:
                        if response.status in (301, 302, 303, 307, 308):
                            url = urljoin(url, response.headers.get('location', ''))
                            continue
                        if response.status != 200:
                            if response.status in (401, 403, 429):
                                self.failures[host] += 1
                                if self.failures[host] >= 2 or response.status == 429:
                                    self.host_block[host] = f'HTTP {response.status}; no further requests to this host'
                            return {'status': f'http_{response.status}', 'url': url}
                        mime = response.headers.get('content-type', '')
                        if mime and not any(t in mime for t in ('html', 'text/plain', 'xml')):
                            return {'status': 'non_html', 'url': url}
                        raw = bytearray()
                        async for chunk in response.content.iter_chunked(32768):
                            raw.extend(chunk)
                            if len(raw) >= 1000000:
                                break
                        body = raw.decode(response.charset or 'utf-8', errors='replace')
                        if re.search(r'<title[^>]*>[^<]*(just a moment|access denied|security check|attention required|robot)', body, re.I):
                            self.host_block[host] = 'Browser challenge; not bypassed'
                            return {'status': 'browser_challenge', 'url': url}
                        page = Page(body)
                        return {'status': 'ok', 'url': url, 'page': page,
                                'sha256': hashlib.sha256(raw).hexdigest()}
                except (aiohttp.ClientConnectorDNSError, aiohttp.ClientConnectorCertificateError) as e:
                    self.host_block[host] = type(e).__name__
                    return {'status': 'dns_or_certificate_error', 'url': url, 'detail': type(e).__name__}
                except Exception as e:
                    self.failures[host] += 1
                    if self.failures[host] >= 3:
                        self.host_block[host] = type(e).__name__
                    return {'status': 'fetch_error', 'url': url, 'detail': type(e).__name__}
        return {'status': 'redirect_limit', 'url': url}

    async def one(self, session, start):
        first = await self.fetch(session, start)
        record = dict(homepage=start, checked=DATE, status=first['status'], pages=[], candidates=[])
        if first['status'] != 'ok':
            record['detail'] = first.get('detail', '')
            record['final_url'] = first['url']
            return record
        to_visit = []
        p = first['page']
        record['identity_text'] = (p.title + ' ' + p.text)[:14000]
        # Only follow contact links actually present on the linked site.
        for href, label in p.links:
            target = urlnorm(urljoin(first['url'], href))
            if not target or target == first['url'] or not CONTACT.search(label + ' ' + urlsplit(target).path):
                continue
            if re.search(r'login|sign.?in|privacy|permission|advert|subscribe|\.pdf|/article/|/doi/', target, re.I):
                continue
            # Publisher redirects are allowed; unrelated external contact links are not.
            if urlsplit(target).hostname != urlsplit(first['url']).hostname:
                continue
            score = 5 * bool(CONTACT.search(label)) + 3 * ('/about/contact' in target)
            score += int(urlsplit(first['url']).path.rstrip('/') in urlsplit(target).path)
            to_visit.append((score, target))
        pages = [first]
        for target in list(dict.fromkeys(t for _, t in sorted(to_visit, reverse=True)))[:2]:
            result = await self.fetch(session, target)
            if result['status'] == 'ok':
                pages.append(result)
            else:
                record.setdefault('contact_failures', []).append({'url': target, 'status': result['status']})
        for result in pages:
            page = result['page']
            record['pages'].append({'url': result['url'], 'title': page.title, 'sha256': result['sha256']})
            record['candidates'].extend(extract(page, result['url']))
            if result is not first:
                record['identity_text'] += ' ' + (page.title + ' ' + page.text)[:8000]
        record['status'] = 'public_email_candidates' if record['candidates'] else 'no_public_email_found'
        if not record['candidates']:
            record['identity_text'] = record['identity_text'][:1000]
        # Retain just the text needed to check title identity and the published addresses.
        return record

    async def run(self, jobs):
        loop = asyncio.get_running_loop()
        loop.set_default_executor(ThreadPoolExecutor(max_workers=self.workers))
        # aiohttp may report a DNS task after its request has already timed out;
        # the request outcome is retained in the ledger, without a second traceback.
        loop.set_exception_handler(lambda loop, context: None if isinstance(context.get('exception'), socket.gaierror)
                                   else loop.default_exception_handler(context))
        queue = asyncio.Queue()
        for job in jobs:
            queue.put_nowait(job)
        connector = aiohttp.TCPConnector(limit=self.workers, resolver=SafeResolver(), ssl=ssl.create_default_context(cafile=certifi.where()))
        timeout = aiohttp.ClientTimeout(total=9, connect=4, sock_read=5)
        async with aiohttp.ClientSession(connector=connector, timeout=timeout,
                                        headers={'User-Agent': 'OpenProblems-contact-audit/1.0 (public journal and conference contact pages)', 'Accept': 'text/html'}) as session:
            async def worker():
                while not queue.empty():
                    try:
                        job = queue.get_nowait()
                    except asyncio.QueueEmpty:
                        break
                    record = await self.one(session, job)
                    self.out.write(json.dumps(record, ensure_ascii=False) + '\n')
                    self.count += 1
                    if self.count % 500 == 0:
                        print(json.dumps({'completed': self.count, 'remaining': queue.qsize(), 'requests': self.requests,
                                          'elapsed_seconds': round(time.monotonic() - self.started)}), flush=True)
            await asyncio.gather(*(worker() for _ in range(self.workers)))
        self.out.close()


def results():
    found = {}
    p = BASE / 'crawl.jsonl'
    if p.exists():
        for line in p.open():
            try:
                r = json.loads(line)
                found[r['homepage']] = r
            except json.JSONDecodeError:
                continue
    return found


def title_match(name, text):
    name, text = norm(name), norm(text)
    if len(name) > 8 and name in text:
        return True
    tokens = [x for x in name.split() if len(x) > 3 and x not in GENERIC]
    words = set(text.split())
    return len(tokens) >= 3 and sum(t in words for t in tokens) / len(tokens) >= .85


def export():
    rows, crawled = inventory(), results()
    manual_path = BASE / 'verified-manual.json'
    manual = json.loads(manual_path.read_text()) if manual_path.exists() else []
    by_name = collections.defaultdict(list)
    for item in manual:
        for name in item['names']:
            by_name[norm(name)].append(item)
    host_venues = collections.Counter(urlsplit(r['url']).hostname for r in rows if r['url'])
    counts = collections.Counter()
    contacts = {}
    fields = ['key', 'name', 'kind', 'publisher', 'homepage', 'source_ref', 'last_year', 'conference_view', 'status', 'email', 'email_source', 'contact_type', 'checked', 'notes']
    with (BASE / 'catalogue-contact-ledger.csv').open('w') as f, (BASE / 'email-candidates-review.csv').open('w') as cf:
        writer = csv.DictWriter(f, fields)
        writer.writeheader()
        candidates_writer = csv.DictWriter(cf, ['key', 'name', 'email', 'source_url', 'title', 'context', 'reason'])
        candidates_writer.writeheader()
        for row in rows:
            found = crawled.get(row['url'], {})
            entries = []
            identity = title_match(row['name'], found.get('identity_text', ''))
            name = norm(row['name'])
            identity_strong = (len(name) >= 16 and len(name.split()) >= 3
                               and name in norm(found.get('identity_text', '')[:4000]))
            acronym = ''.join(w[0] for w in name.split() if w not in {'the', 'of', 'and', 'for', 'in', 'on', 'a', 'an'})
            automatic = []
            per_page = collections.Counter(c['source_url'] for c in found.get('candidates', []))
            # Automated extraction is a review queue, never silently upgraded to verification.
            for candidate in found.get('candidates', []):
                if candidate['role_like']:
                    candidates_writer.writerow({**{k: row[k] for k in ['key', 'name']},
                                                **{k: candidate[k] for k in ['email', 'source_url', 'title', 'context']},
                                                'reason': 'title_match_role_address' if identity else 'identity_needs_review'})
                candidate['email'] = candidate['email'].lstrip('/')
                local = candidate['email'].split('@')[0]
                specific = bool(re.search(r'editor|journal|secretar', local)) or (len(acronym) >= 3 and local == acronym)
                host = urlsplit(candidate['source_url']).hostname or ''
                own_site = not any(a in host for a in ARCHIVE)
                directory_safe = (name in norm(candidate['title']) or
                                  (host_venues[urlsplit(row['url']).hostname] <= 2 and per_page[candidate['source_url']] <= 12) or
                                  (len(acronym) >= 3 and local == acronym))
                # A visible title match and a role mailbox are needed. Generic info/contact
                # on university/publisher sites stays in the review queue.
                if identity_strong and own_site and specific and directory_safe and (candidate['mailto'] or CONTACT.search(candidate['source_url'])):
                    automatic.append(dict(email=candidate['email'], names=[row['name']],
                                          source_url=candidate['source_url'], role='Published editorial/secretariat address (automated match)',
                                          notes='Address observed on linked website; title and role matched automatically; delivery not tested.'))
            for item in by_name[norm(row['name'])]:
                entries.append(item)
            if not entries:
                entries = list({e['email']: e for e in automatic}.values())[:2]
            for item in entries:
                key = item['email'].lower()
                if key in contacts:
                    contacts[key]['names'] = sorted(set(contacts[key]['names'] + item['names']))
                else:
                    contacts[key] = dict(item)
            if entries:
                status = 'verified_public_contact' if by_name[norm(row['name'])] else 'public_contact_automated_match'
            elif not row['url']:
                status = 'no_website_in_dataset'
            else:
                status = found.get('status', 'not_checked')
            counts[status] += 1
            writer.writerow({**{k: row[k] for k in fields if k in row}, 'status': status,
                             'email': '; '.join(dict.fromkeys(e['email'] for e in entries)),
                             'email_source': '; '.join(dict.fromkeys(e['source_url'] for e in entries)),
                             'contact_type': '; '.join(dict.fromkeys(e['role'] for e in entries)),
                             'checked': DATE if found or entries else '',
                             'notes': '; '.join(dict.fromkeys(e.get('notes', '') for e in entries)) or found.get('detail', '')})
    (BASE / 'emails-comma-separated.txt').write_text(', '.join(sorted(contacts)) + '\n')
    with (BASE / 'public-contacts-with-sources.csv').open('w') as f:
        writer = csv.DictWriter(f, ['email', 'venues', 'role', 'source_url', 'checked', 'notes'])
        writer.writeheader()
        for email, item in sorted(contacts.items()):
            writer.writerow(dict(email=email, venues='; '.join(item['names']), role=item['role'], source_url=item['source_url'], checked=DATE, notes=item.get('notes', '')))
    summary = dict(date=DATE, catalogue_records=len(rows), source_types=dict(collections.Counter(r['kind'] for r in rows)),
                   unique_homepages=len({r['url'] for r in rows if r['url']}), checked_homepages=len(crawled),
                   unique_public_contact_emails=len(contacts), statuses=dict(counts))
    (BASE / 'coverage.json').write_text(json.dumps(summary, indent=2) + '\n')
    print(json.dumps(summary, indent=2), flush=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--export', action='store_true')
    parser.add_argument('--workers', type=int, default=64)
    parser.add_argument('--limit', type=int, default=0)
    args = parser.parse_args()
    if args.export:
        export()
        return
    done = results()
    hosts = collections.defaultdict(list)
    seen = set(done)
    for row in sorted(inventory(), key=lambda x: x['rank'], reverse=True):
        u = row['url']
        if not u or u in seen:
            continue
        seen.add(u)
        hosts[urlsplit(u).hostname].append(u)
    # Round-robin hosts prevents a large publisher monopolising the workers.
    jobs = []
    while hosts:
        for host in list(hosts):
            jobs.append(hosts[host].pop(0))
            if not hosts[host]:
                del hosts[host]
    if args.limit:
        jobs = jobs[:args.limit]
    print(json.dumps({'pending_homepages': len(jobs), 'previously_checked': len(done)}), flush=True)
    asyncio.run(Crawl(args.workers).run(jobs))
    export()


if __name__ == '__main__':
    main()
