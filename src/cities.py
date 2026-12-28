"""Lost settlements. The locator links modern districts, not ancient boundaries."""
from html import escape
from readings import Readings


class LostCities(Readings):
    path = 'tarix/yoqolgan-shaharlar/'

    def __init__(self, site, data, locales):
        super().__init__(site, data, locales)
        self.districts = {}
        for s in self.stories:
            area, = s['areas']
            if area in self.districts or area not in site.geometry['paths']:
                raise ValueError(f'Invalid city locator: {area}')
            self.districts[area] = '#' + s['slug']
            for key in s['sites']:
                if site.history.sites[key]['district_id'] != area:
                    raise ValueError(f'Misplaced site: {key}')

    def title(self, lang):
        return self.site.L(lang, 'Yöqolgan şaharlar', 'Йўқолган шаҳарлар',
                           'Исчезнувшие города', 'Lost cities')

    def intro(self, lang):
        L = lambda *args: self.site.L(lang, *args)
        title = L('Surxon vohasining yöqolgan şaharlari', 'Сурхон воҳасининг йўқолган шаҳарлари',
                  'Исчезнувшие города Сурханской долины', 'The lost cities of Surkhandarya')
        lead = L('Kampirtepada daryo özanini özgartirgan. Termizda esa şaharning özi köçgan. Vohadagi beş qadimiy şahardan bugun nima qolgan?',
                 'Кампиртепада дарё ўзанини ўзгартирган. Термизда эса шаҳарнинг ўзи кўчган. Воҳадаги беш қадимий шаҳардан бугун нима қолган?',
                 'У Кампыртепы река сменила русло. В Термезе переместился сам город. Что осталось сегодня от пяти древних городов долины?',
                 'At Kampyrtepa, the river moved. At Termez, the city did. What remains of five towns that once flourished in the valley?')
        return title, lead

    def links(self, lang, story):
        site = self.site
        links = []
        for key in story['sites']:
            name = escape(site.history.monument_name(site.history.sites[key], lang))
            links.append(f'<a href="{site.url(lang, "yodgorliklar/"+key+"/")}">{name} →</a>')
        if not links:
            links.append(site.history.local_link(lang, story['areas'][0]))
        return links + super().links(lang, story)

    def layout(self, lang, title, lead, articles):
        site = self.site
        label = site.L(lang, 'Bugungi tumanlar', 'Бугунги туманлар', 'Современные районы', 'Present-day districts')
        locator = site.history.locator(lang, self.districts, self.districts, label)
        links = []
        for s in self.stories:
            name = escape(s['parts'][0]['label'][lang])
            district = escape(site.tmap[s['areas'][0]]['name'][lang])
            links.append(f'<a href="#{s["slug"]}"><strong>{name}</strong> <span>{district}</span></a>')
        return f"""<div class="chronicle travel cities">
<header><a href="{site.url(lang,'tarix/')}">← {site.history.title(lang)}</a>
<h1>{title}</h1><p class="chron-lead">{lead}</p></header>
<aside>{locator}<nav aria-label="{label}"><strong>{label}</strong>{''.join(links)}</nav></aside>
<div>{articles}</div></div>"""
