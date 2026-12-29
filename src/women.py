"""Source-led readings about women connected with the valley."""
from html import escape

from readings import Readings


class WomenInHistory(Readings):
    path = 'tarix/ayollar/'
    show_sources = True

    def __init__(self, site, data, locales, person_name):
        self.person_name = person_name
        self.profiles = {p['slug']: p for p in site.people}
        super().__init__(site, data, locales)
        for item in self.stories:
            if item.get('statistics_links', []) not in ([], ['hisob']):
                raise ValueError(f'Invalid statistics link: {item["slug"]}')
            for slug in item['people']:
                person = self.profiles[slug]
                if person.get('territory_id') and person['territory_id'] not in item['areas']:
                    raise ValueError(f'Profile location mismatch: {slug}')

    def title(self, lang):
        return self.site.L(lang, 'Surxon tarixida ayollar', 'Сурхон тарихида аёллар',
                           'Женщины в истории Сурхандарьи', 'Women in Surkhandarya’s history')

    def intro(self, lang):
        return self.title(lang), self.site.L(lang,
            'Bir ayolning tasviri loyda, boşqasining hikoyasi eri yozgan kitobda saqlangan. Yana birining öz ovozini suhbatda eşitamiz. Bu ayollar haqida bilganlarimiz bizga qanday yetib kelgan?',
            'Бир аёлнинг тасвири лойда, бошқасининг ҳикояси эри ёзган китобда сақланган. Яна бирининг ўз овозини суҳбатда эшитамиз. Бу аёллар ҳақида билганларимиз бизга қандай етиб келган?',
            'Образ одной женщины сохранился в глине, рассказ другой записал её муж. Голос третьей звучит в интервью. Как дошли до нас истории этих женщин?',
            'One woman survives in clay. Another told a story her husband wrote down. A third speaks to us in an interview. How did these women’s stories reach us?')

    def links(self, lang, story):
        site = self.site
        links = super().links(lang, story)
        for key in story['people']:
            person = self.profiles[key]
            name = escape(self.person_name(person, lang))
            links.append(f'<a href="{site.person_url(lang, person)}">{name} →</a>')
        if story.get('statistics_links'):
            links.append(f'<a href="{site.url(lang, site.stats.path)}#hisob">{site.stats.title(lang)} →</a>')
        return links

    def layout(self, lang, title, lead, articles):
        items = []
        for s in self.stories:
            period = escape(s['parts'][0]['label'][lang].split(' · ')[0])
            items.append(f'<a href="#{s["slug"]}"><small>{period}</small>{escape(s["title"][lang])}</a>')
        return f"""<div class="chronicle travel women">
<a href="{self.site.url(lang,'tarix/')}">← {self.site.history.title(lang)}</a>
<h1>{title}</h1><p class="chron-lead">{lead}</p>
<nav aria-label="{title}">{''.join(items)}</nav>{articles}</div>"""
