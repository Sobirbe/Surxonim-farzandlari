"""Run python src/content_audit.py to refresh the editorial review queue."""
import csv
from pathlib import Path
from urllib.parse import urlsplit

from build import Site, story_text, SITE_ORIGIN


def inventory(site):
    """Yield each editorial unit once, with its main passage and own citations."""
    history = site.history
    for p in site.people:
        kind = 'historical' if p.get('collection') == 'historical' else 'atlas'
        yield kind, site.person_url('uz_cyrl', p), p['summary']['en'], p['sources']
    for m in site.monuments:
        path = site.url('uz_cyrl', 'yodgorliklar/' + m['slug'] + '/')
        yield 'monument', path, m['description_en'], m['sources']
    people = {p['slug'] for p in site.atlas}
    for st in site.stories:
        if st['slug'] in people:
            continue
        path = site.url('uz_cyrl', 'hikoyalar/' + st['slug'] + '/')
        yield 'story', path, story_text(st, 'narrative', 'en'), st.get('sources', [])
    for chapter in history.chapters:
        yield 'chapter', history.url('uz_cyrl', chapter), chapter['body']['en'], [history.sources[k] for k in chapter['sources']]
    for key, item in history.places.items():
        yield 'local', history.local_url('uz_cyrl', key), item['body']['en'], [history.sources[k] for k in item['sources']]
    for event in history.events:
        yield 'event', site.url('uz_cyrl', 'tarix/#voqealar'), event['change']['en'], [history.sources[k] for k in event['sources']]
    for group in site.readings:
        for item in group.stories:
            path = site.url('uz_cyrl', group.path) + '#' + item['slug']
            body = ' '.join(part['text']['en'] for part in item['parts'])
            yield group.path.split('/')[1], path, body, [group.sources[k] for k in item['refs']]
    for item in site.toponyms.entries:
        path = site.url('uz_cyrl', site.toponyms.path) + '#' + item['id']
        yield 'name', path, item['text']['en'], [site.toponyms.sources[r['source']] for r in item['refs']]
    for item in site.legends.questions:
        yield 'legend', site.legends.url('uz_cyrl', item), item['finding']['en'], [site.legends.sources[k] for k in item['refs']]
    for record in site.stats.data['records']:
        yield 'statistic', site.url('uz_cyrl', site.stats.path) + '#hisob', record['body']['en'], [record['source']]


def review(site):
    repeated = {site.url('uz_cyrl', 'yodgorliklar/' + m['slug'] + '/') for m in site.monuments
                if m.get('fact_en') and m['fact_en'].strip() == m['description_en'].strip()}
    for kind, path, text, refs in inventory(site):
        urls = {r['url'] for r in refs if r.get('url') and not r.get('unavailable_on')}
        hosts = {urlsplit(url).hostname or '' for url in urls}
        flags = []
        words = len(text.split())
        if not words:
            flags.append('missing body')
        if not urls:
            flags.append('missing source')
        if path in repeated:
            flags.append('repeated fact')
        if hosts and all(d == 'wikipedia.org' or d.endswith('.wikipedia.org') for d in hosts):
            flags.append('Wikipedia only')
        if len(urls) == 1:
            flags.append('one URL')
        if kind in ('atlas', 'historical') and words < 10:
            flags.append('short summary')
        if kind in ('monument','story') and 0 < words < 40:
            flags.append('short passage')
        yield [kind, SITE_ORIGIN + path, ' '.join(text.split()[:8]), words, len(urls), len(hosts), ' / '.join(flags)]


if __name__ == '__main__':
    path = Path(__file__).resolve().parents[1] / 'reports' / 'content_inventory.csv'
    with path.open('w', encoding='utf-8', newline='') as stream:
        writer = csv.writer(stream, lineterminator='\n')
        writer.writerow(['section','reading_url','opening_words_en','words_en','source_urls','source_hosts','review_flags'])
        writer.writerows(review(Site()))
