"""Published regional series and separate historical observations."""
from html import escape


class RegionStats:
    path = 'tarix/raqamlarda/'

    def __init__(self, site, data):
        self.site = site
        self.data = data

    def title(self, lang):
        return self.site.L(lang, 'Surxon tarixi raqamlarda', 'Сурхон тарихи рақамларда',
                           'История Сурхандарьи в цифрах', 'Surkhandarya’s history in numbers')

    def build(self, lang):
        site = self.site
        L = lambda *args: site.L(lang, *args)
        title = self.title(lang)
        lead = L('2010 yildan 2025 yilgaça viloyatda aholi soni qariyb 39 foizga ösdi. Avtomobil transportida qatnovlar soni esa ikki baravardan ziyod ortdi. Bir kunda avtobusga ikki marta çiqqan yölovçi ham ikki marta hisobga olinadi.',
                 '2010 йилдан 2025 йилгача вилоятда аҳоли сони қарийб 39 фоизга ўсди. Автомобиль транспортида қатновлар сони эса икки баравардан зиёд ортди. Бир кунда автобусга икки марта чиққан йўловчи ҳам икки марта ҳисобга олинади.',
                 'С 2010 по 2025 год население области выросло почти на 39%, а число пассажирских поездок на автомобильном транспорте увеличилось более чем вдвое. Если человек дважды за день сел в автобус, в статистику попали две поездки.',
                 'Between 2010 and 2025 the population grew by nearly 39%, while passenger journeys by road more than doubled. If you took a bus twice in a day, you contributed two journeys to the total.')
        labels = {
            'population': L('Doimiy aholi · 1 yanvar, ming kişi', 'Доимий аҳоли · 1 январь, минг киши', 'Постоянное население · 1 января, тыс. человек', 'Resident population · 1 January, thousands'),
            'urban': L('Şahar aholisi · 1 yanvar, ming kişi', 'Шаҳар аҳолиси · 1 январь, минг киши', 'Городское население · 1 января, тыс. человек', 'Urban population · 1 January, thousands'),
            'share': L('Şahar aholisining uluşi · 1 yanvar, %', 'Шаҳар аҳолисининг улуши · 1 январь, %', 'Доля городского населения · 1 января, %', 'Urban share · 1 January, %'),
            'trips': L('Avtomobil transportida yölovçi qatnovlari · mln', 'Автомобиль транспортида йўловчи қатновлари · млн', 'Поездки пассажиров автотранспортом · млн', 'Road passenger journeys · millions'),
            'grain': L('Don hosili · barça xöjaliklar, ming tonna', 'Дон ҳосили · барча хўжаликлар, минг тонна', 'Урожай зерновых · все хозяйства, тыс. тонн', 'Grain harvest · all farms, thousand tonnes'),
            'pupils': L('Umumta’lim maktablaridagi öquvçilar soni', 'Умумтаълим мактабларидаги ўқувчилар сони', 'Число учащихся общеобразовательных школ', 'Pupils in general education schools'),
        }
        def fmt(value):
            s = f'{value:,}' if isinstance(value, int) else f'{value:,.1f}'
            return s if lang == 'en' else s.replace(',', ' ').replace('.', ',')

        charts = []
        series = self.data['series']
        start = self.data['start']
        for key, label in labels.items():
            if key == 'share':
                ids = ['urban', 'population']
                values = [100*u/p for u,p in zip(*(series[k]['values'] for k in ids), strict=True)]
            else:
                ids = [key]
                values = series[key]['values']
            ceiling = 100 if key == 'share' else max(values)
            refs = []
            for item in ids:
                code = series[item]['siat']
                refs.append(f'<a href="https://siat.stat.uz/data/{code}/">SIAT {code}</a> (<a href="https://api.siat.stat.uz/media/uploads/sdmx/sdmx_data_{code}.csv">CSV</a>)')
            rows = ''.join(f'<tr><th scope="row">{start+i}</th><td><span aria-hidden="true" style="width:{100*v/ceiling:.2f}%"></span></td><td>{fmt(v)}</td></tr>'
                           for i,v in enumerate(values))
            charts.append(f"""<details class="annual" {'open' if key=='population' else ''}>
<summary>{label}<small>{start}–{start+len(values)-1}　{fmt(values[0])} → {fmt(values[-1])}</small></summary>
<table aria-label="{label}"><tbody>{rows}</tbody></table><p>{' / '.join(refs)}{' × 100' if key=='share' else ''}</p></details>""")
        records = ''.join(f"""<article><div class="chron-date">{r['year']}</div>
<h2>{escape(r['title'][lang])}</h2><p>{escape(r['body'][lang])}</p>
<a class="stat-source" href="{escape(r['source']['url'])}">{escape(r['source']['title'])} ↗</a></article>""" for r in self.data['records'])
        archive = L('Eski hisoblarda kimlar bor?', 'Эски ҳисобларда кимлар бор?', 'Кто попал в подсчёт?', 'Who was counted?')
        heading = L('Viloyat yilma-yil', 'Вилоят йилма-йил', 'Область по годам', 'The region year by year')
        note = L('Har bir qatorni oçib, yillik raqamlarni köring. 2026 yil uçun faqat aholi ma’lumotlari berilgan. Öquvçilar soni savodxonlik darajasini körsatmaydi.',
                 'Ҳар бир қаторни очиб, йиллик рақамларни кўринг. 2026 йил учун фақат аҳоли маълумотлари берилган. Ўқувчилар сони саводхонлик даражасини кўрсатмайди.',
                 'Раскройте строку, чтобы увидеть значения по годам. За 2026 год приведены только данные о населении. Число школьников не измеряет уровень грамотности.',
                 'Open a row for annual figures. Only population figures are included for 2026. School enrolment does not measure literacy.')
        chapter = next(c for c in site.history.chapters if c['slug']=='manzil')
        body = f"""<div class="chronicle travel regional">
<a href="{site.url(lang,'tarix/')}">← {site.history.title(lang)}</a>
<h1>{title}</h1><p class="chron-lead">{lead}</p>
<nav><a href="#yillar">{heading}</a><a href="#hisob">{archive}</a></nav>
<h2 id="yillar">{heading}</h2><p>{note}</p>
<small>SIAT · Surxondaryo ({self.data['code']}) · {self.data['as_of']}</small>
{''.join(charts)}<h2 id="hisob">{archive}</h2>{records}
{site.women.related(lang,"statistics_links","hisob")}<p>{site.history.link(lang,chapter,after=' →')}</p></div>"""
        site.page(lang, self.path, title, body, description=lead)
