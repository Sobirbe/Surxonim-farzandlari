"""Short, linked readings in the regional atlas. All paths use Site.url."""
from html import escape
from urllib.parse import quote


class History:
    def __init__(self, site, data, events, locales, person_name, monument_name):
        self.site = site
        self.sources = data['sources']
        self.chapters = data['chapters']
        self.person_name = person_name
        self.monument_name = monument_name
        self.people = {p['slug']: p for p in site.historical}
        self.sites = {m['slug']: m for m in site.monuments}
        indexes = dict(people=self.people, sites=self.sites, districts=site.tmap, sources=self.sources)
        self.places = data["places"]
        if set(self.places) != set(site.tmap):
            raise ValueError("Local history must cover exactly the present-day territories")
        for key, story in self.places.items():
            if not story['sources'] or not story['sites']:
                raise ValueError(f"Missing local evidence: {key}")
            for source in story['sources']:
                if source not in self.sources:
                    raise ValueError(f"Unknown source {source} in {key}")
            for slug in story['sites']:
                if slug not in self.sites or self.sites[slug]['district_id'] != key:
                    raise ValueError(f"Misplaced monument {slug} in {key}")
            for field in ('title', 'lead', 'body'):
                for lang in locales:
                    if not story[field].get(lang, '').strip():
                        raise ValueError(f"Missing {key}.{field}.{lang}")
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

        self.events = events
        self.by_slug = {c['slug']: c for c in self.chapters}
        for event in events:
            chapter = self.by_slug[event['chapter']]
            for key in ('districts', 'sources'):
                if not event[key] or not set(event[key]).issubset(chapter[key]):
                    raise ValueError(f"Invalid {key} for event {event['year']}")
            fields = [event['title'], event['change']]
            if isinstance(event['year'], dict):
                fields.append(event['year'])
            if not event['year'] or any(not field.get(l, '').strip() for l in locales for field in fields):
                raise ValueError(f"Incomplete event for {event['chapter']}")

    def event_title(self, lang):
        return self.site.L(lang, 'Surxon tarixini özgartirgan voqealar', 'Сурхон тарихини ўзгартирган воқеалар',
                           'События, изменившие историю Сурхана', 'Events that changed Surkhandarya’s history')

    def event_list(self, lang):
        rows = []
        label = self.site.L(lang, 'Manbalar', 'Манбалар', 'Источники', 'Sources')
        for event in self.events:
            year = event['year']
            date = escape(year[lang] if isinstance(year, dict) else year)
            chapter = self.by_slug[event['chapter']]
            refs = ' · '.join(f'<a href="{escape(self.sources[k]["url"])}">{escape(self.sources[k]["title"])}</a>'
                              for k in event['sources'])
            rows.append(f"""<li data-places="{' '.join(event['districts'])}">
<small>{date}</small><h2>{escape(event['title'][lang])}</h2><p>{escape(event['change'][lang])}</p>
{self.link(lang, chapter, after=' →')}
<details><summary>{label} ({len(event['sources'])})</summary>{refs}</details></li>""")
        return ''.join(rows)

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

    def local_title(self, lang):
        return self.site.L(lang, "Hududlar tarixi", "Ҳудудлар тарихи", "История районов и города", "Local histories")

    def local_url(self, lang, key):
        return self.site.url(lang, f'tarix/hudud/{key}/')

    def local_link(self, lang, key):
        return f'<a href="{self.local_url(lang,key)}">{escape(self.places[key]["title"][lang])} →</a>'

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

    def locator(self, lang, active, destinations=None, label=None):
        site = self.site
        shapes = []
        for key, d in site.geometry["paths"].items():
            place = escape(site.tmap[key]['name'][lang])
            mark = ' class="lit"' if key in active else ''
            path = f'<path data-place="{key}"{mark} d="{escape(d)}"><title>{place}</title></path>'
            if destinations and key in destinations:
                path = f'<a href="{destinations[key]}" aria-label="{place}">{path}</a>'
            shapes.append(path)
        attr = f'role="group" aria-label="{label}"' if destinations else 'aria-hidden="true"'
        return f'<svg {attr} viewBox="{site.geometry["viewBox"]}">{"".join(shapes)}</svg>'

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
        local_links = {k: self.local_url(lang,k) for k in places}
        home = site.url(lang, 'tarix/')
        directory = L('Asrlar böyiça şaxslar','Асрлар бўйича шахслар','Люди по векам','People by century')
        local_home = site.url(lang,'tarix/hudud/')
        local_title = self.local_title(lang)
        local_index = []
        entries = []
        total = len(self.chapters)
        readings = [(None,c) for c in self.chapters] + list(self.places.items())
        for i,(key,c) in enumerate(readings):
            heading, lead, body = [escape(c[f][lang]) for f in ('title','lead','body')]
            if key:
                path = 'tarix/hudud/'+key+'/'
                local_index.append(f"""<li><a href="{self.local_url(lang,key)}"><span>{i-total+1:02d}</span>
<div><small>{places[key]}</small><h2>{heading}</h2><p>{lead}</p></div></a></li>""")
                crumb, parent, kicker = local_title, local_home, places[key]
                active = [key]
                footer = site.photos.link(lang,key) + site.toponyms.link(lang,key) + self.related(lang,"districts",key)
            else:
                path = 'tarix/'+c['slug']+'/'
                period = escape(c['period'][lang])
                number = f'{i+1:02d}'
                entries.append(f"""<li data-places="{' '.join(c['districts'])}">
<a href="{self.url(lang,c)}"><span>{number}</span><div><small>{period}</small>
<h2>{heading}</h2><p>{lead}</p></div></a></li>""")
                crumb, parent, kicker = title, home, f'{number} / {total} · {period}'
                active = c['districts']
                prev = self.link(lang, self.chapters[i-1], before='← ') if i else ''
                nxt = self.link(lang, self.chapters[i+1], after=' →') if i+1 < total else f'<a href="{home}">{title} ↑</a>'
                footer = f'<nav class="chron-next">{prev}{nxt}</nav>'
                if any(event['chapter'] == c['slug'] for event in self.events):
                    footer += f'<a href="{home}#voqealar">← {self.event_title(lang)}</a>'
            field, value = ('areas', key) if key else ('chapters', c['slug'])
            related_readings = ''.join(group.related(lang,field,value) for group in site.readings)
            nearby = ' · '.join(f'<a href="{site.url(lang,"hudud/"+k+"/")}">{places[k]}</a>' for k in active)
            links = []
            for k in c['sites']:
                name = escape(self.monument_name(self.sites[k],lang))
                links.append(f'<a href="{site.url(lang,"yodgorliklar/"+k+"/")}">{name}</a>')
            for k in c.get('people', []):
                p = self.people[k]
                links.append(f'<a href="{site.person_url(lang,p)}">{escape(self.person_name(p,lang))}</a>')
            refs = ''.join(f'<li><a href="{escape(self.sources[k]["url"])}">{escape(self.sources[k]["title"])}</a></li>'
                           for k in c['sources'])
            paras = ''.join(f'<p>{p}</p>' for p in body.splitlines())
            share = 'https://t.me/share/url?url=' + quote(origin + site.url(lang,path), safe='')
            page = f"""<div class="chronicle">
<article><a href="{parent}">← {crumb}</a>
<p class="chron-date">{kicker}</p>
<h1>{heading}</h1><p class="chron-lead">{lead}</p>{paras}{self.evidence(lang,c)}
<p class="chron-links">{' · '.join(links)}</p>
<details><summary>{L('Manbalar','Манбалар','Источники','Sources')} ({len(c['sources'])})</summary><ul>{refs}</ul></details>
{related_readings}{footer}</article>
<aside>{self.locator(lang,active)}<strong>{today}</strong><p>{nearby}</p>
<a href="{share}">Telegram ↗</a></aside></div>"""
            site.page(lang, path, heading, page, description=c['lead'][lang])
        index = f'''<div class="chronicle chron-index">
<header><a href="{home}">← {title}</a><h1>{local_title}</h1></header>
<aside>{self.locator(lang,[],local_links,today)}<strong>{today}</strong></aside>
<ol>{''.join(local_index)}</ol></div>'''
        site.page(lang,'tarix/hudud/',local_title,index)
        reading_links = ''.join(f'<a class="chron-local" href="{site.url(lang,r.path)}">{r.title(lang)} →</a>'
                                for r in (*site.readings, site.stats, site.photos))
        all_chapters = L('Barça boblar', 'Барча боблар', 'Все главы', 'All chapters')
        topics = L('Mavzular va hududlar', 'Мавзулар ва ҳудудлар', 'Темы и районы', 'Topics and places')
        html = f"""<div class="chronicle chron-index chron-main" id="voqealar">
<header id="boblar"><h2>{all_chapters}</h2><p class="chron-lead">{intro}</p>
<nav class="chron-switch" aria-label="{title}">
<a href="#boblar">{all_chapters} ({total})</a>
<a href="#voqealar">{self.event_title(lang)} ({len(self.events)})</a></nav>
<details class="chron-topics"><summary>{topics}</summary>
<a class="chron-local" href="{local_home}">{local_title} →</a>
<a class="chron-local" href="{site.url(lang,site.toponyms.path)}">{site.toponyms.title(lang)} →</a>
{reading_links}
<a class="chron-local" href="{site.legends.url(lang)}">{site.legends.title(lang)} →</a>
<a href="{site.url(lang,'davrlar/')}">{directory} →</a></details></header>
<aside>{self.locator(lang,[],local_links,today)}<label hidden>{today}
<select><option value="">{all_places}</option>{options}</select>
<output aria-live="polite"></output></label>
<div class="chron-picks">{''.join(f'<p data-story="{k}" hidden>{self.local_link(lang,k)}</p>' for k in places)}</div></aside>
<div class="chron-stream">
<ol class="chron-chapters" aria-label="{all_chapters}">{''.join(entries[:6])}</ol>
<details class="sc-more-cards"><summary>{all_chapters} ({len(entries) - 6})</summary>
<ol class="chron-chapters" aria-label="{all_chapters}">{''.join(entries[6:])}</ol></details>
<details class="sc-more-cards" id="voqealar-list"><summary>{self.event_title(lang)} ({len(self.events)})</summary>
<ol class="chron-events" aria-label="{self.event_title(lang)}">{self.event_list(lang)}</ol></details>
</div></div>"""
        site.page(lang, 'tarix/', title, site.showcase.era_list(lang) + html, description=intro)
