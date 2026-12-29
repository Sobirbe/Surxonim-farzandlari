"""Shared rendering and checks for collections of short regional readings."""
from html import escape
import re


class Readings:
    show_sources = False

    def __init__(self, site, data, locales):
        self.site = site
        self.stories = data['stories']
        self.sources = {**site.history.sources, **data['sources']}
        self.chapters = {c['slug']: c for c in site.history.chapters}
        seen = set()
        for s in self.stories:
            slug = s['slug']
            if not re.fullmatch('[a-z][a-z0-9-]*', slug) or slug in seen:
                raise ValueError(f'Invalid reading: {slug}')
            seen.add(slug)
            linked = s['chapters'] or s.get('people') or s.get('statistics_links')
            if not s['parts'] or not s['refs'] or not linked or not s['areas']:
                raise ValueError(f'Incomplete reading: {slug}')
            if set(s['chapters']) - self.chapters.keys() or set(s['areas']) - site.tmap.keys():
                raise ValueError(f'Unknown history link: {slug}')
            for key in s.get('sites', []):
                if site.history.sites[key]['district_id'] not in s['areas']:
                    raise ValueError(f'Misplaced site: {key}')
            for ref in s['refs']:
                source = self.sources[ref]
                if not source['title'] or not source['url'].startswith('https://'):
                    raise ValueError(f'Invalid reading source: {ref}')
            fields = [s['title']] + [p[k] for p in s['parts'] for k in ('label', 'text')]
            fields.extend(s[k] for k in ('note', 'source_note', 'answer') if s.get(k) is not None)
            if any(not field.get(lang, '').strip() for field in fields for lang in locales):
                raise ValueError(f'Missing reading translation: {slug}')

    def related(self, lang, field, key):
        url = self.site.url(lang, self.path)
        links = [f'<a href="{url}#{s["slug"]}">{escape(s["title"][lang])}</a>'
                 for s in self.stories if key in s.get(field, [])]
        if not links:
            return ''
        return f'<p class="chron-links"><strong>{self.title(lang)}</strong><br>' + ' · '.join(links) + '</p>'

    def build(self, lang):
        site = self.site
        title, lead = self.intro(lang)
        label = site.L(lang, 'Manbalar', 'Манбалар', 'Источники', 'Sources')
        expanded = ' open' if self.show_sources else ''
        reveal = site.L(lang, 'Javobni köriş', 'Жавобни кўриш', 'Показать ответ', 'Show answer')
        articles = []
        for s in self.stories:
            slug, heading = s['slug'], escape(s['title'][lang])
            if 'section' in s:
                section = s['section']
                articles.append(f'<h2 class="trade-heading" id="{escape(section["id"])}">{escape(section["title"][lang])}</h2>')
            parts = []
            for part in s['parts']:
                body = ''.join(f'<p>{escape(line)}</p>' for line in part['text'][lang].splitlines())
                parts.append(f'<div><h3 class="chron-date">{escape(part["label"][lang])}</h3>{body}</div>')
            note = f'<p class="chron-note">{escape(s["note"][lang])}</p>' if s['note'] else ''
            answer = (f'<details class="life-answer"><summary>{reveal}</summary><p>{escape(s["answer"][lang])}</p></details>'
                      if 'answer' in s else '')
            source_note = f'<p>{escape(s["source_note"][lang])}</p>' if s.get('source_note') else ''
            links = ' · '.join(self.links(lang, s))
            refs = ''.join(f'<li><a href="{escape(self.sources[k]["url"])}"><bdi>{escape(self.sources[k]["title"])}</bdi> ↗</a></li>'
                           for k in s['refs'])
            articles.append(f"""<article id="{slug}" tabindex="-1">
<h2><a href="#{slug}">{heading}</a></h2>
<div class="travel-parts">{''.join(parts)}</div>{note}{answer}
<div class="travel-links">{links}</div>
<details class="reading-sources"{expanded}><summary>{label} ({len(s["refs"])})</summary><ul>{refs}</ul>{source_note}</details></article>""")
        body = self.layout(lang, title, lead, ''.join(articles))
        site.page(lang, self.path, title, body, description=lead)

    def links(self, lang, story):
        site = self.site
        links = []
        for key in story.get('sites', []):
            name = escape(site.history.monument_name(site.history.sites[key], lang))
            links.append(f'<a href="{site.url(lang, "yodgorliklar/"+key+"/")}">{name} →</a>')
        if 'sites' in story and not links:
            links.append(site.history.local_link(lang, story['areas'][0]))
        return links + [site.history.link(lang, self.chapters[key], after=' →') for key in story['chapters']]

    def layout(self, lang, title, lead, articles):
        site = self.site
        choices = [s["section"] for s in self.stories if "section" in s] + self.stories
        nav = ''.join(f'<a href="#{s.get("id") or s["slug"]}">{escape(s["title"][lang])}</a>' for s in choices)
        return f"""<div class="chronicle travel">
<a href="{site.url(lang,'tarix/')}">← {site.history.title(lang)}</a>
<h1>{title}</h1><p class="chron-lead">{lead}</p>
<nav aria-label="{self.title(lang)}">{nav}</nav>
{articles}</div>"""
