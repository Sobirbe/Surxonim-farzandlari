"""A short collection of travel accounts linked to the regional history."""
from html import escape
import re


class Travellers:
    path = 'tarix/sayyohlar/'

    def __init__(self, site, data, locales):
        self.site = site
        self.stories = data['stories']
        self.sources = data['sources']
        self.chapters = {c['slug']: c for c in site.history.chapters}
        seen = set()
        for s in self.stories:
            slug = s['slug']
            if not re.fullmatch('[a-z][a-z0-9-]*', slug) or slug in seen:
                raise ValueError(f'Invalid travel account: {slug}')
            seen.add(slug)
            if not s['parts'] or not s['refs'] or not s['chapters'] or not s['areas']:
                raise ValueError(f'Incomplete travel account: {slug}')
            if set(s['chapters']) - self.chapters.keys() or set(s['areas']) - site.tmap.keys():
                raise ValueError(f'Unknown history link: {slug}')
            for ref in s['refs']:
                source = self.sources[ref]
                if not source['title'] or not source['url'].startswith('https://'):
                    raise ValueError(f'Invalid travel source: {ref}')
            fields = [s['title']] + [p[k] for p in s['parts'] for k in ('label', 'text')]
            fields.extend(s[k] for k in ('note', 'source_note') if s.get(k))
            if any(not field.get(lang, '').strip() for field in fields for lang in locales):
                raise ValueError(f'Missing travel translation: {slug}')

    def title(self, lang):
        return self.site.L(lang, 'Sayyohlar nigohida', 'Сайёҳлар нигоҳида',
                           'Глазами путешественников', 'Through travellers’ eyes')

    def related(self, lang, field, key):
        url = self.site.url(lang, self.path)
        links = [f'<a href="{url}#{s["slug"]}">{escape(s["title"][lang])}</a>'
                 for s in self.stories if key in s[field]]
        if not links:
            return ''
        return f'<p class="chron-links"><strong>{self.title(lang)}</strong><br>' + ' · '.join(links) + '</p>'

    def build(self, lang):
        site = self.site
        L = lambda *args: site.L(lang, *args)
        title = L('Surxon vohasi sayyohlar nigohida', 'Сурхон воҳаси сайёҳлар нигоҳида',
                  'Сурхан глазами путешественников', 'Surkhandarya through travellers’ eyes')
        lead = L('Darbandda qönğiroqlar, Termizda bir römol. Tört sayyohning yöl xotiralaridan beş lavha.',
                 'Дарбандда қўнғироқлар, Термизда бир рўмол. Тўрт сайёҳнинг йўл хотираларидан беш лавҳа.',
                 'Колокольчики в Дарбанде, платок в Термезе. Пять историй из путевых записей четырёх путешественников.',
                 'Bells at Darband, a scarf in Termez. Five stories retold from the accounts of four travellers.')
        label = L('Manbalar', 'Манбалар', 'Источники', 'Sources')
        nav, articles = [], []
        for s in self.stories:
            slug, heading = s['slug'], escape(s['title'][lang])
            nav.append(f'<a href="#{slug}">{heading}</a>')
            parts = []
            for part in s['parts']:
                body = ''.join(f'<p>{escape(line)}</p>' for line in part['text'][lang].splitlines())
                parts.append(f'<div><h3 class="chron-date">{escape(part["label"][lang])}</h3>{body}</div>')
            note = f'<p class="chron-note">{escape(s["note"][lang])}</p>' if s['note'] else ''
            source_note = f'<p>{escape(s["source_note"][lang])}</p>' if s.get('source_note') else ''
            links = ' · '.join(site.history.link(lang, self.chapters[key], after=' →') for key in s['chapters'])
            refs = ''.join(f'<li><a href="{escape(self.sources[k]["url"])}"><bdi>{escape(self.sources[k]["title"])}</bdi> ↗</a></li>'
                           for k in s['refs'])
            articles.append(f"""<article id="{slug}" tabindex="-1">
<h2><a href="#{slug}">{heading}</a></h2>
<div class="travel-parts">{''.join(parts)}</div>{note}
<div class="travel-links">{links}</div>
<details><summary>{label} ({len(s["refs"])})</summary><ul>{refs}</ul>{source_note}</details></article>""")
        body = f"""<div class="chronicle travel">
<a href="{site.url(lang,'tarix/')}">← {site.history.title(lang)}</a>
<h1>{title}</h1><p class="chron-lead">{lead}</p>
<nav aria-label="{self.title(lang)}">{''.join(nav)}</nav>
{''.join(articles)}</div>"""
        site.page(lang, self.path, title, body, description=lead)
