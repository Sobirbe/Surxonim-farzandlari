"""Source-linked place names with stable fragments for all language editions."""
from html import escape
import re


class Toponyms:
    path = 'tarix/joy-nomlari/'
    kinds = {
        'sense': ('Luğaviy ma’no', 'Луғавий маъно', 'Значение слов', 'Word meaning'),
        'proposal': ('Taxmin', 'Тахмин', 'Гипотеза', 'Proposed origin'),
        'debate': ('Turli talqinlar', 'Турли талқинлар', 'Разные версии', 'Competing readings'),
        'record': ('Tarixiy qöllaniş', 'Тарихий қўлланиш', 'Историческое употребление', 'Historical usage'),
    }

    def __init__(self, site, data, locales):
        self.site = site
        self.sources = data['sources']
        self.entries = data['entries']
        self.by_area = {k: [] for k in site.tmap}
        seen = set()
        for entry in self.entries:
            key = entry['id']
            if not re.fullmatch('[a-z][a-z0-9-]*', key) or key in seen:
                raise ValueError(f'Invalid place-name fragment {key}')
            seen.add(key)
            if entry['kind'] not in self.kinds or not entry['refs']:
                raise ValueError(f'Missing interpretation or source for {key}')
            for field in ('name', 'text'):
                if any(not entry[field].get(lang, '').strip() for lang in locales):
                    raise ValueError(f'Incomplete {field} for {key}')
            for ref in entry['refs']:
                source = self.sources[ref['source']]
                if not source['url'].startswith('https://') or (ref['page'] is not None and ref['page'] < 1):
                    raise ValueError(f'Invalid reference for {key}')
            for area in entry['areas']:
                self.by_area[area].append(entry)

    def title(self, lang):
        return self.site.L(lang, 'Joy nomlari', 'Жой номлари', 'Названия мест', 'Place names')

    def link(self, lang, area):
        links = ' · '.join(f'<a href="{self.site.url(lang,self.path)}#{e["id"]}">{escape(e["name"][lang])}</a>'
                           for e in self.by_area[area])
        return f'<p class="centre"><strong>{self.title(lang)}</strong>　{links}</p>' if links else ''

    def source(self, lang, ref):
        item = self.sources[ref['source']]
        url, label = item['url'], item['title']
        if ref['page']:
            number = ref['page']
            url += f'#page={number}'
            label += ' · ' + self.site.L(lang, f'{number}-bet', f'{number}-бет', f'с. {number}', f'p. {number}')
        return f'<li><a href="{escape(url)}">{escape(label)}</a></li>'

    def build(self, lang):
        site = self.site
        L = lambda *args: site.L(lang, *args)
        title = self.title(lang)
        lead = L('Nega Denov “yangi qişloq” deb ataladi? Şerobod nomidagi şer kim yoki nima? Bir nomning bir neçta izohi bölişi mumkin.',
                 'Нега Денов «янги қишлоқ» деб аталади? Шеробод номидаги шер ким ёки нима? Бир номнинг бир нечта изоҳи бўлиши мумкин.',
                 'Почему Денау называют «новой деревней»? Кто такой Шер в названии Шерабада? У одного названия бывает несколько объяснений.',
                 'Why does Denov mean “new village”? Does Sherobod take its name from a lion or a person?')
        search = L('Nom böyiça qidiriş', 'Ном бўйича қидириш', 'Поиск по названию', 'Search by name')
        all_kinds = L('Barça talqinlar','Барча талқинлар','Все толкования','All interpretations')
        choices = ''.join(f'<option value="{k}">{L(*v)}</option>' for k,v in self.kinds.items())
        source_label = L('Manbalar','Манбалар','Источники','Sources')
        index, articles = [], []
        for e in self.entries:
            name, key, kind = escape(e['name'][lang]), e['id'], e['kind']
            index.append(f'<a href="#{key}">{name}</a>')
            names = escape('|'.join([*e['name'].values(), *e['aliases']]))
            refs = ''.join(self.source(lang, r) for r in e['refs'])
            places = ' · '.join(f'<a href="{site.history.local_url(lang,a)}">{escape(site.tmap[a]["name"][lang])} →</a>'
                                for a in e['areas'])
            if not places:
                places = f'<a href="{site.url(lang,"tarix/")}">{site.history.title(lang)} →</a>'
            articles.append(f"""<article id="{key}" tabindex="-1" data-names="{names}" data-kind="{kind}">
<header><h2><a href="#{key}">{name}</a></h2><small>{L(*self.kinds[kind])}</small></header>
{''.join(f'<p>{escape(line)}</p>' for line in e['text'][lang].splitlines())}
<div class="name-places">{places}</div>
<details><summary>{source_label} ({len(e['refs'])})</summary><ul>{refs}</ul></details>
</article>""")
        method = L('Sözning luğaviy ma’nosi joyga nega şu nom berilganini hamma vaqt ham tuşuntirmaydi. Talqinlarni soliştiriş uçun har bir maqola ostidagi manbalarni oçing.',
                   'Сўзнинг луғавий маъноси жойга нега шу ном берилганини ҳамма вақт ҳам тушунтирмайди. Талқинларни солиштириш учун ҳар бир мақола остидаги манбаларни очинг.',
                   'Значение слова не всегда объясняет, почему так назвали место. В конце каждой статьи можно открыть источники и сопоставить версии.',
                   'The meaning of a word can be clear even when the reason for naming a place is uncertain. Open the sources under each entry to compare accounts.')
        body = f"""<div class="names">
<a href="{site.url(lang,'tarix/')}">← {site.history.title(lang)}</a>
<h1>{title}</h1><p class="lede">{lead}</p>
<div class="name-tools" hidden>
<label>{search}<input type="search" placeholder="Denov, Денов, Denau" autocomplete="off"></label>
<label>{L('Talqin turi','Талқин тури','Тип толкования','Interpretation')}<select>
<option value="">{all_kinds}</option>{choices}</select></label>
<button type="button">{L('Tozalaş','Тозалаш','Сбросить','Reset')}</button>
<output aria-live="polite"></output></div>
<div class="name-layout"><div class="name-list">
<p class="name-empty" hidden>{L('Nom topilmadi. Boşqa yozilişini sinab köring.','Ном топилмади. Бошқа ёзилишини синаб кўринг.','Попробуйте другой вариант написания.','No matches. Try another spelling.')}</p>
{''.join(articles)}</div>
<aside><details open><summary>{L('Barça nomlar','Барча номлар','Все названия','All names')}</summary>
<nav aria-label="{title}">{''.join(index)}</nav><p>{method}</p></details></aside></div></div>"""
        site.page(lang, self.path, title, body, description=lead)
