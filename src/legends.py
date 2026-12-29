"""Short, source-linked questions inside the existing Surkhan Stories index."""
from html import escape
import re


class Legends:
    section = "afsona-va-haqiqat"
    verdicts = {
        "tradition": ("Rivoyat", "Ривоят", "Предание", "Oral tradition"),
        "unconfirmed": ("Tasdiqlanmagan", "Тасдиқланмаган", "Не подтверждено", "Unconfirmed"),
        "debated": ("Bahsli", "Баҳсли", "Предмет спора", "Disputed"),
    }

    def __init__(self, site, data, locales):
        self.site = site
        self.sources = {**site.cities.sources, **data["sources"]}
        self.questions = data["questions"]
        self.stories = {s["slug"]: s for s in site.stories}
        ids = set()
        for item in self.questions:
            slug = item["slug"]
            if not re.fullmatch("[a-z][a-z0-9-]*", slug) or slug in ids:
                raise ValueError(f"Invalid question anchor: {slug}")
            ids.add(slug)
            if item["site"] not in site.history.sites or item.get("story") and item["story"] not in self.stories:
                raise ValueError(f"Missing related page: {slug}")
            if item["status"] not in self.verdicts or not item["refs"]:
                raise ValueError(f"Missing evidence: {slug}")
            for key in item["refs"]:
                source = self.sources[key]
                if not source["title"] or not source["url"].startswith("https://"):
                    raise ValueError(f"Invalid reference: {key}")
            for field in ("question", "claim", "finding", "answer"):
                if not all(item[field].get(lang, '').strip() for lang in locales):
                    raise ValueError(f"Incomplete translation: {slug}.{field}")

    def title(self, lang):
        return self.site.L(lang, "Surxon haqidagi afsona va haqiqatlar", "Сурхон ҳақидаги афсона ва ҳақиқатлар",
                           "Легенды Сурхана и исторические факты", "Surkhandarya’s legends and the evidence")

    def url(self, lang, item=None):
        return self.site.url(lang, "hikoyalar/#" + (item["slug"] if item else self.section))

    def related(self, lang, field, slug):
        return ''.join(f'<p class="centre"><a href="{self.url(lang,q)}">{escape(q["question"][lang])} →</a></p>'
                       for q in self.questions if q.get(field) == slug)

    def render(self, lang, monument_name, story_text, source_label):
        site = self.site
        L = lambda *words: site.L(lang, *words)
        fact = L("Manbalarda", "Манбаларда", "Что известно", "Documented evidence")
        jump = L("Barça hikoyalar", "Барча ҳикоялар", "Все истории", "All stories")
        rows = []
        for q in self.questions:
            target = site.url(lang, 'yodgorliklar/' + q['site'] + '/')
            name = monument_name(site.history.sites[q['site']], lang)
            links = [f'<a href="{target}">{escape(name)} →</a>']
            if q.get("story"):
                title = story_text(self.stories[q["story"]], "title", lang)
                story = site.url(lang, 'hikoyalar/' + q['story'] + '/')
                links.append(f'<a href="{story}">{escape(title)} →</a>')
            sources = [self.sources[k] for k in q["refs"]]
            refs = ' · '.join(f'<a href="{escape(s["url"])}">{escape(s["title"])}</a>' for s in sources)
            rows.append(f'''<details id="{q['slug']}">
<summary>{escape(q['question'][lang])}</summary>
<div class="answer"><p>{escape(q['claim'][lang])}</p>
<p><strong class="documented">{fact}</strong> {escape(q['finding'][lang])}</p>
<p><strong class="{q['status']}">{L(*self.verdicts[q['status']])}</strong> {escape(q['answer'][lang])}</p>
<p class="small"><b>{source_label}</b> · {refs}</p>
<p>{' · '.join(links)}</p></div></details>''')
        return f'''<section class="legends" id="{self.section}" aria-labelledby="legend-title">
<div class="legend-head"><h2 id="legend-title">{self.title(lang)}</h2>
<a href="#stories">{jump} ({len(site.stories)}) ↓</a></div>
{''.join(rows)}</section>'''
