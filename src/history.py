"""Short, linked readings in the regional atlas. All paths use Site.url."""
from html import escape
from urllib.parse import quote


class History:
    def __init__(self, site, data, locales, person_name, monument_name):
        self.site = site
        self.sources = data['sources']
        self.chapters = data['chapters']
        self.person_name = person_name
        self.monument_name = monument_name
        self.people = {p['slug']: p for p in site.historical}
        self.sites = {m['slug']: m for m in site.monuments}
        indexes = dict(people=self.people, sites=self.sites, districts=site.tmap, sources=self.sources)
        seen = set()
        for c in self.chapters:
            if c['slug'] in seen or not c['sources'] or not c['districts']:
                raise ValueError(f"Invalid history chapter {c['slug']}")
            seen.add(c['slug'])
            for key, index in indexes.items():
                missing = set(c[key]).difference(index)
                if missing:
                    raise ValueError(f"{c['slug']}: unknown {key} {missing}")
            fields = ['period', 'title', 'lead', 'body']
            if 'note' in c:
                fields.append('note')
            for field in fields:
                for lang in locales:
                    if not c[field].get(lang, '').strip():
                        raise ValueError(f"{c['slug']}: missing {field}.{lang}")

    def title(self, lang):
        return self.site.L(lang, 'Surxon tarixi', 'Сурхон тарихи', 'История Сурхана', 'History of Surkhandarya')

    def url(self, lang, c):
        return self.site.url(lang, 'tarix/' + c['slug'] + '/')

    def link(self, lang, c, before='', after=''):
        return f'<a href="{self.url(lang,c)}">{before}{escape(c["title"][lang])}{after}</a>'

    def related(self, lang, key, value):
        links = [self.link(lang, c) for c in self.chapters if value in c[key]]
        if not links:
            return ''
        return f'<p class="centre"><strong>{self.title(lang)}</strong><br>' + ' · '.join(links) + '</p>'

    def evidence(self, lang, chapter):
        """Show historical labels as recorded, separately from the modern locator."""
        html = ''
        if 'table' in chapter:
            table = chapter['table']
            labels = ''.join(f'<th scope="col">{escape(col[lang])}</th>' for col in table['columns'])
            rows = []
            totals = [0] * (len(table['columns']) - 1)
            for place, *counts in table['rows']:
                if len(counts) != len(totals) or any(type(n) is not int or n < 0 for n in counts):
                    raise ValueError(f"Invalid counts in {chapter['slug']}")
                totals = [a+b for a,b in zip(totals, counts)]
                cells = ''.join(f'<td>{n}</td>' for n in counts)
                rows.append(f'<tr><th scope="row">{escape(place[lang])}</th>{cells}</tr>')
            total = self.site.L(lang, 'Jami', 'Жами', 'Итого', 'Total')
            sums = ''.join(f'<td>{n}</td>' for n in totals)
            html += (f'<table><caption>{escape(table["caption"][lang])}</caption>'
                     f'<thead><tr>{labels}</tr></thead><tbody>{"".join(rows)}</tbody>'
                     f'<tfoot><tr><th scope="row">{total}</th>{sums}</tr></tfoot></table>')
        if 'note' in chapter:
            html += f'<p class="chron-note">{escape(chapter["note"][lang])}</p>'
        return html

    def build(self, lang, origin):
        site = self.site
        L = lambda *words: site.L(lang, *words)
        title = self.title(lang)
        intro = L('Amudaryodan bir paytlar qayiqlarni yonma-yon boğlab ötişgan. Bugun bu daryodan poyezd ötadi. Şu vaqt içida Surxon vohasida nimalar özgardi?',
                  'Амударёдан бир пайтлар қайиқларни ёнма-ён боғлаб ўтишган. Бугун бу дарёдан поезд ўтади. Шу вақт ичида Сурхон воҳасида нималар ўзгарди?',
                  'Когда-то Амударью переходили по мосту из связанных лодок. Сегодня через реку идут поезда. Как изменилась Сурханская долина за время, разделяющее эти два моста?',
                  'Once, people crossed the Amu Darya on a bridge of boats. Today, trains cross the river. How did the Surkhan Valley change in the centuries between those two crossings?')
        today = L('Bugungi xaritada', 'Бугунги харитада', 'На современной карте', 'On today’s map')
        all_places = L('Barça hududlar', 'Барча ҳудудлар', 'Все территории', 'All places')
        places = {k: escape(t['name'][lang]) for k,t in site.tmap.items()}
        options = ''.join(f'<option value="{k}">{name}</option>' for k,name in places.items()
                          if any(k in c['districts'] for c in self.chapters))
        paths = ''.join(f'<path data-place="{k}" d="{escape(d)}"><title>{places[k]}</title></path>'
                        for k,d in site.geometry['paths'].items())
        def locator(active):
            shapes = paths
            for key in active:
                shapes = shapes.replace(f'data-place="{key}"', f'data-place="{key}" class="lit"')
            return f'<svg aria-hidden="true" viewBox="{site.geometry["viewBox"]}">{shapes}</svg>'
        home = site.url(lang, 'tarix/')
        directory = L('Asrlar böyiça şaxslar','Асрлар бўйича шахслар','Люди по векам','People by century')
        entries = []
        total = len(self.chapters)
        for i,c in enumerate(self.chapters):
            period, heading, lead, body = [escape(c[f][lang]) for f in ('period','title','lead','body')]
            number = f'{i+1:02d}'
            entries.append(f"""<li data-places="{' '.join(c['districts'])}">
<a href="{self.url(lang,c)}"><span>{number}</span><div><small>{period}</small>
<h2>{heading}</h2><p>{lead}</p></div></a></li>""")
            nearby = ' · '.join(f'<a href="{site.url(lang,"hudud/"+k+"/")}">{places[k]}</a>' for k in c['districts'])
            links = []
            for k in c['sites']:
                name = escape(self.monument_name(self.sites[k],lang))
                links.append(f'<a href="{site.url(lang,"yodgorliklar/"+k+"/")}">{name}</a>')
            for k in c['people']:
                p = self.people[k]
                links.append(f'<a href="{site.person_url(lang,p)}">{escape(self.person_name(p,lang))}</a>')
            refs = ''.join(f'<li><a href="{escape(self.sources[k]["url"])}">{escape(self.sources[k]["title"])}</a></li>'
                           for k in c['sources'])
            prev = self.link(lang, self.chapters[i-1], before='← ') if i else ''
            nxt = self.link(lang, self.chapters[i+1], after=' →') if i+1 < total else f'<a href="{home}">{title} ↑</a>'
            paras = ''.join(f'<p>{p}</p>' for p in body.splitlines())
            share = 'https://t.me/share/url?url=' + quote(origin + self.url(lang,c), safe='')
            page = f"""<div class="chronicle">
<article><a href="{home}">← {title}</a>
<p class="chron-date">{number} / {total}　·　{period}</p>
<h1>{heading}</h1><p class="chron-lead">{lead}</p>{paras}{self.evidence(lang,c)}
<p class="chron-links">{' · '.join(links)}</p>
<details><summary>{L('Manbalar','Манбалар','Источники','Sources')} ({len(c['sources'])})</summary><ul>{refs}</ul></details>
<nav class="chron-next">{prev}{nxt}</nav></article>
<aside>{locator(c['districts'])}<strong>{today}</strong><p>{nearby}</p>
<a href="{share}">Telegram ↗</a></aside></div>"""
            site.page(lang, 'tarix/'+c['slug']+'/', heading, page, description=c['lead'][lang])
        html = f"""<div class="chronicle chron-index">
<header><h1>{title}</h1><p class="chron-lead">{intro}</p>
<a href="{site.url(lang,'davrlar/')}">{directory} →</a></header>
<aside>{locator([])}<label hidden>{today}
<select><option value="">{all_places}</option>{options}</select>
<output aria-live="polite"></output></label></aside>
<ol>{''.join(entries)}</ol></div>"""
        site.page(lang, 'tarix/', title, html, description=intro)
