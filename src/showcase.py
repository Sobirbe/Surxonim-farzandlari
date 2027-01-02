"""Photo-led front page, era timeline, stories index and district pages.

Everything here is a new way into pages that already exist: each of the history
chapters, stories and district links stays reachable, and every photograph comes
from the credited local album or from a record that carries its own licence.
"""
import json
from collections import Counter
from html import escape
from pathlib import Path


class Showcase:
    hero_photo = "termiz-tumani-7b-0c960.jpg"
    stories_photo = "termiz-tumani-4a-5867f.jpg"
    journey = ("tosh-davri", "qoyatosh", "kushon", "buddaviy-termiz", "termiziylar", "chagoniyon")
    people = ("usmon-azim", "bahodir-jalolov", "guljanoy-naimova", "eldor-shomurodov")
    lead_story = "qirqqiz-guloyim-kokildor"
    picks = ("bir-daqiqada-xazina", "chaghaniyon-denov", "hosila-rahimova", "termiz-porti", "bir-daqiqada-toda")
    places = (("sangardak-sharsharasi", "sariosiyo-8b-8bc34.jpg"),
              ("surxon-davlat-qoriqxonasi", "sherobod-be-7b06d.jpg"),
              ("kampirtepa", "muzrabot-01-bf2ad.jpg"))
    small = {"uzun-d0-8590e.jpg"}  # 226 px wide: fine in the album, too soft at card size
    culture_photo = "termiz-shahri-1c-3b8ef.jpg"
    heritage = {"alpomish-dostoni-boysun", "boysun-bahori", "qirqqiz-guloyim-kokildor", "hakim-termiziy-termiz-ota",
                "xojaipok-sahoba-rivoyati", "omonxona-sulton-valiy", "xoja-gur-gur-ota-bulogi"}

    gallery = (("yuqori-topalang-milliy-bogi", "sariosiyo-ce-c576c.jpg"), ("kampirtepa", "muzrabot-01-bf2ad.jpg"),
               ("xoja-gur-gur-ota", "boysun-bb-66bd7.jpg"), ("zarautsoy-qoyatosh-rasmlari", "sherobod-13-a34f3.jpg"),
               ("jarqorgon-minorasi", "jarqorgon-85-63a89.jpg"), ("eski-termiz", "termiz-tumani-cb-8b38e.jpg"),
               ("sulton-saodat-majmuasi", "termiz-tumani-73-cf349.jpg"), ("tavka-qorgon", "sherobod-1e-37845.jpg"))
    travel_photo = "sariosiyo-8b-8bc34.jpg"

    def __init__(self, site, eras, locales, name_of, mname, story_text, works_for, to_cyrl, routes):
        self.site = site
        self.routes = routes
        self.videos = json.loads((Path(__file__).parent.parent / "data" / "videos.json").read_text())
        self.eras = eras
        self.name_of, self.mname = name_of, mname
        self.story_text, self.works_for = story_text, works_for
        self.to_cyrl = to_cyrl
        self.photos = {p["file"]: p for album in site.photos.albums.values() for p in album}
        self.stories = {s["slug"]: s for s in site.stories}
        self.atlas = {p["slug"]: p for p in site.atlas}
        self.all_people = {p["slug"]: p for p in site.people}
        self.territory_ids = {t["id"] for t in site.territories}
        history = site.history
        listed = [slug for era in eras for slug in era["chapters"]]
        if sorted(listed) != sorted(c["slug"] for c in history.chapters):
            raise ValueError("Every history chapter must appear in exactly one era")
        for era in eras:
            for field in ("short", "period", "title", "text"):
                if any(not era[field].get(lang, "").strip() for lang in locales):
                    raise ValueError(f"Incomplete era {era['id']}.{field}")
            if not era["photos"] or set(era["photos"]) - self.photos.keys():
                raise ValueError(f"Era {era['id']} needs credited local photographs")
            if set(era["sites"]) - history.sites.keys():
                raise ValueError(f"Unknown site in era {era['id']}")
        needed = {self.hero_photo, self.stories_photo, self.culture_photo, *(f for _, f in self.places)}
        if needed - self.photos.keys():
            raise ValueError("Missing front-page photograph")
        for route in routes:
            files = {s["photo"] for s in route["stops"] if s["photo"]} | {route["video"]["photo"]}
            if files - self.photos.keys() or {s["site"] for s in route["stops"]} - history.sites.keys() or set(route["stories"]) - self.stories.keys():
                raise ValueError(f"Route {route['id']} points to a missing photo, place or story")
            for entry in (route["title"], route["note"], route["video"]["title"], *(s["text"] for s in route["stops"])):
                if any(not entry.get(lang, "").strip() for lang in locales):
                    raise ValueError(f"Incomplete route {route['id']}")
        if {self.lead_story, *self.picks, *self.heritage} - self.stories.keys():
            raise ValueError("Unknown front-page story")

        seen=set()
        for v in self.videos:
            if v["id"] in seen: raise ValueError(f"Duplicate curated video {v['id']}")
            seen.add(v["id"])
            if set(v.get("sites",[])) - history.sites.keys() or set(v.get("people",[])) - self.all_people.keys() or set(v.get("districts",[])) - self.territory_ids or set(v.get("stories",[])) - self.stories.keys() or not (v.get("sites") or v.get("people") or v.get("districts") or v.get("stories") or v.get("general")) or any(not v["title"].get(l,"").strip() for l in locales):
                raise ValueError(f"Bad curated video {v.get('id')}")

    # ---------- curated videos ----------
    def video_card(self, lang, v):
        site = self.site
        watch = site.L(lang, "Videoni köriş", "Видеони кўриш", "Смотреть видео", "Watch the film")
        title = escape(v["title"][lang])
        if v.get("photo") and v["photo"] in self.photos:
            thumb = self.img(lang, v["photo"])
        elif v.get("sites"):
            m = site.history.sites[v["sites"][0]]; ph = m.get("photo") or {}
            thumb = site.img_tag(ph.get("url",""), ph, "", self.mname(m, lang), (330,500,960), "(max-width:760px) 45vw, 400px")
        elif v.get("people"):
            person = self.all_people[v["people"][0]]
            thumb = site.photo_img(person, "sc-face", lang) or f'<span class="sc-video-blank">{escape(self.name_of(person, lang))}</span>'
        else:
            thumb = f'<span class="sc-video-blank">{title}</span>'
        length = f' · {v["length"]}' if v.get("length") else ""
        return (f'<figure class="sc-film"><a class="sc-video" href="https://www.youtube.com/watch?v={v["id"]}" '
                f'data-video="{v["id"]}" data-title="{title}" rel="noopener">{thumb}'
                f'<span class="sc-play">{watch}{length}</span></a>'
                f'<figcaption><strong>{title}</strong>YouTube · <a href="{escape(v["by_url"])}" rel="noopener">{escape(v["by"])}</a></figcaption></figure>')

    def videos_section(self, lang):
        site = self.site
        L = lambda *w: site.L(lang, *w)
        place = [v for v in self.videos if v.get("sites") or v.get("districts") or v.get("general")]
        rest = [v for v in self.videos if v not in place]
        cards = "".join(self.video_card(lang, v) for v in place)
        if rest:
            cards += (f'</div><details class="sc-more-block"><summary>{L(f"Şaxslar va hikoyalar: yana {len(rest)} video", f"Шахслар ва ҳикоялар: яна {len(rest)} видео", f"Люди и истории: ещё {len(rest)} видео", f"People and stories: {len(rest)} more films")}</summary><div class="sc-videos">'
                      + "".join(self.video_card(lang, v) for v in rest) + "</div></details><div>")
        note = L("Videolar öz mualliflari sahifasida turadi; bu yerda faqat havola va surat. Bosmasangiz, heç narsa yuklanmaydi.",
                 "Видеолар ўз муаллифлари саҳифасида туради; бу ерда фақат ҳавола ва сурат. Босмасангиз, ҳеч нарса юкланмайди.",
                 "Видео остаются на каналах их авторов; здесь только ссылка и кадр. Пока вы не нажмёте, ничего не загружается.",
                 "Each film stays on its publisher's channel; here there is only a link and a still. Nothing loads until you press play.")
        return (f'<section class="sc-band" id="videolar"><header><h2>{L("Videolavhalar","Видеолавҳалар","Видеоматериалы","Films")}</h2>'
                f'<p>{note}</p></header><div class="sc-videos">{cards}</div></section>')

    def video_block(self, lang, slug):
        vids = [v for v in self.videos if slug in v.get("sites",[])]
        if not vids: return ""
        head = self.site.L(lang, "Videolavha", "Видеолавҳа", "Видеоматериал", "Film")
        return f'<h2 class="centre">{head}</h2><div class="sc-videos one">{"".join(self.video_card(lang, v) for v in vids)}</div>'

    def _video_block(self, lang, key, slug):
        vids = [v for v in self.videos if slug in v.get(key,[])]
        if not vids: return ""
        head = self.site.L(lang, "Videolavha", "Видеолавҳа", "Видеоматериал", "Film")
        return f'<h2 class="centre">{head}</h2><div class="sc-videos one">{"".join(self.video_card(lang, v) for v in vids)}</div>'

    def person_video_block(self, lang, slug): return self._video_block(lang, "people", slug)
    def district_video_block(self, lang, slug): return self._video_block(lang, "districts", slug)
    def story_video_block(self, lang, slug): return self._video_block(lang, "stories", slug)

    # ---------- small pieces ----------
    def img(self, lang, file, cls="", priority=False):
        alt = self.site.photos.caption(lang, self.photos[file])
        widths = (500, 960, 1280) if priority else (330, 500, 960)
        sizes = "(max-width:760px) 100vw, 60vw" if priority else "(max-width:760px) 45vw, (max-width:1100px) 30vw, 430px"
        return self.site.img_tag(self.site.photos.assets + file, self.photos[file],
                                 cls, alt, widths, sizes, priority)

    def credits(self, lang, files, more=""):
        label = self.site.L(lang, "Suratlar manbalari", "Суратлар манбалари", "Источники фотографий", "Photo credits")
        rows = "".join(f'<li>{self.site.photos.caption(lang, self.photos[f])}{self.site.photos.credit(lang, self.photos[f])}</li>'
                       for f in dict.fromkeys(files))
        return f'<details class="sc-credits"><summary>{label}</summary><ul>{rows}{more}</ul></details>'

    def story_url(self, lang, slug):
        return self.site.url(lang, f"hikoyalar/{slug}/")

    def story_kind(self, slug):
        if slug.startswith("tuman-"): return "tumanlar"
        if slug in self.heritage: return "rivoyat"
        if slug in self.atlas: return "odamlar"
        return "tarix"

    def stories_title(self, lang):
        return self.site.L(lang, "Surxon hikoyalari", "Сурхон ҳикоялари", "Истории Сурхана", "Surkhan Stories")

    def face(self, lang, p):
        """Portrait card. Without a licensed portrait the initials stay, as elsewhere on the site."""
        site = self.site
        image = site.photo_img(p, "sc-face", lang)
        if not image:
            initials = "".join(w[0] for w in self.name_of(p, "uz").split()[:2]).upper()
            image = f'<span class="sc-face sc-initials" aria-hidden="true">{escape(initials)}</span>'
        texts = p.get("summary") or {}
        summary = texts.get(lang) or texts.get("uz", "")
        if lang == "uz_cyrl" and not texts.get(lang):
            summary = self.to_cyrl(summary)
        works = self.works_for(p, lang)[:2]
        titles = [w if isinstance(w, str) else w.get("title", "") for w in works]
        work = f'<span class="sc-works">{escape(" · ".join(filter(None, titles)))}</span>' if titles else ""
        return (f'<li>{image}<a href="{site.person_url(lang, p)}">{escape(self.name_of(p, lang))}</a>'
                f'<span>{escape(summary)}</span>{work}{site.photo_credit(p, lang)}</li>')

    # ---------- front page ----------
    def home(self, lang):
        site = self.site
        L = lambda *words: site.L(lang, *words)
        eras = {e["id"]: e for e in self.eras}
        history = site.url(lang, "tarix/")
        cards = "".join(
            f'<a href="{history}#{e["id"]}">{self.img(lang, e["photos"][0])}<strong>{escape(e["title"][lang])}</strong>'
            f'<span>{escape(e["short"][lang])} · {escape(e["period"][lang])}</span></a>'
            for e in (eras[k] for k in self.journey[:3]))
        lead = self.stories[self.lead_story]
        rows = "".join(
            f'<a href="{self.story_url(lang, k)}"><strong>{escape(self.story_text(self.stories[k], "title", lang))}</strong>'
            f'<span>{escape(self.story_text(self.stories[k], "dek", lang))}</span></a>' for k in self.picks[:3])
        sites = site.history.sites
        places = "".join(
            f'<a href="{site.url(lang, "yodgorliklar/" + slug + "/")}">{self.img(lang, file)}'
            f'<strong>{escape(self.mname(sites[slug], lang))}</strong>'
            f'<span>{escape(site.tmap[sites[slug]["district_id"]]["name"][lang])}</span></a>'
            for slug, file in self.places)
        faces = "".join(self.face(lang, self.atlas[k]) for k in self.people if k in self.atlas)
        districts = "".join(f'<a href="{site.url(lang, "hudud/" + t["id"] + "/")}">{escape(t["name"][lang])}</a>'
                            for t in site.territories)
        region = L("Surxondaryo", "Сурхондарё", "Сурхандарья", "Surkhandarya")
        files = [self.hero_photo, *(eras[k]["photos"][0] for k in self.journey), self.stories_photo,
                 *(f for _, f in self.places), self.culture_photo]
        total = len(site.atlas) + len(site.historical)
        boysun = site.history.link(lang, site.history.by_slug["boysun"])
        return f"""<div class="showcase">
<section class="sc-hero sc-teal"><div>
<h1>{region}</h1>
<p>{L("Teşiktoş ğoridagi neandertal boladan ikki karra Olimpiya çempionigaça. Bu zaminning tarixi, maskanlari va odamlari bir joyda.",
      "Тешиктош ғоридаги неандертал боладан икки карра Олимпия чемпионигача. Бу заминнинг тарихи, масканлари ва одамлари бир жойда.",
      "От неандертальского ребёнка из пещеры Тешик-Таш до двукратного олимпийского чемпиона. История, места и люди этой земли.",
      "From the Neanderthal child of Teshik-Tash cave to a two-time Olympic champion. The history, places and people of this land.")}</p>
<p class="sc-actions"><a class="sc-button" href="{history}">{L("Tarix bölab sayohat", "Тарих бўйлаб саёҳат", "Путешествие по истории", "Travel through history")}</a>
<a class="sc-button ghost" href="#hududlar">{L("Tumanimni topiş", "Туманимни топиш", "Найти свой район", "Find my district")}</a></p>
<form class="sc-search" action="{site.url(lang, 'katalog/')}" method="get">
<input type="search" name="q" placeholder="{L("Ism, tuman yoki kasb", "Исм, туман ёки касб", "Имя, район или профессия", "Name, district or profession")}" aria-label="{L("Qidiriş", "Қидириш", "Поиск", "Search")}">
<button type="submit">{L("Qidiriş", "Қидириш", "Найти", "Search")}</button></form>
<p class="small"><a href="{site.url(lang, 'sayyohlik/')}#videolar">{L(f"Matn va suratlar bilan birga {len(self.videos)} ta videolavha ham bor", f"Матн ва суратлар билан бирга {len(self.videos)} та видеолавҳа ҳам бор", f"Вместе с текстами и фотографиями здесь {len(self.videos)} видеоматериалов", f"Alongside the texts and photographs there are {len(self.videos)} films")}</a></p>
</div>{self.img(lang, self.hero_photo, priority=True)}</section>

<section class="sc-band sc-interest"><div class="sc-cards three">
<a href="{history}"><strong>{L("Tarix","Тарих","История","History")}</strong><span>{L("Qadimiy tamaddunlar","Қадимий тамаддунлар","Древние цивилизации","Ancient civilisations")}</span></a>
<a href="{site.url(lang,'katalog/')}"><strong>{L("Şaxslar","Шахслар","Личности","People")}</strong><span>{L("Mashhur insonlar","Машҳур инсонлар","Выдающиеся люди","Remarkable people")}</span></a>
<a href="{site.url(lang,'yodgorliklar/')}"><strong>{L("Maskanlar","Масканлар","Места","Places")}</strong><span>{L("Arxeologiya va me'morchilik","Археология ва меъморчилик","Археология и архитектура","Archaeology and architecture")}</span></a>
<a href="{site.url(lang,'hikoyalar/')}"><strong>{L("Madaniyat","Маданият","Культура","Culture")}</strong><span>{L("An'ana va adabiyot","Анъана ва адабиёт","Традиции и литература","Traditions and literature")}</span></a>
<a href="{site.url(lang,'sayyohlik/')}"><strong>{L("Sayyohlik","Сайёҳлик","Туризм","Travel")}</strong><span>{L("Yönalişlar va manzillar","Йўналишлар ва манзиллар","Маршруты и места","Routes and destinations")}</span></a>
<a href="#hududlar"><strong>{L("Hududlar","Ҳудудлар","Районы","Districts")}</strong><span>{L("Xarita böyiça tanlang","Харита бўйича танланг","Выберите на карте","Explore geographically")}</span></a>
</div></section>
<section class="sc-band"><header><h2>{L("Ğordan boşlangan tarix", "Ғордан бошланган тарих", "История, начавшаяся в пещере", "A history that began in a cave")}</h2></header>
<div class="sc-cards three">{cards}</div>
<p><a class="sc-more" href="{history}">{L(f"Barça {len(self.eras)} davr", f"Барча {len(self.eras)} давр", f"Все {len(self.eras)} эпох", f"All {len(self.eras)} eras")}</a></p></section>

<section class="sc-band sc-teal"><header><h2>{self.stories_title(lang)}</h2>
<p>{L("Çempionlar va baxşilar, xazinalar va unutilgan şaharlar, rivoyatlar va ularning haqiqati.",
      "Чемпионлар ва бахшилар, хазиналар ва унутилган шаҳарлар, ривоятлар ва уларнинг ҳақиқати.",
      "Чемпионы и бахши, клады и забытые города, предания и то, что за ними стоит.",
      "Champions and bards, hoards and forgotten cities, legends and the truth behind them.")}</p></header>
<div class="sc-stories"><a class="sc-lead" href="{self.story_url(lang, self.lead_story)}">{self.img(lang, self.stories_photo)}
<strong>{escape(self.story_text(lead, "title", lang))}</strong><span>{escape(self.story_text(lead, "dek", lang))}</span></a>
<div class="sc-rows">{rows}</div></div>
<p><a class="sc-more" href="{site.url(lang, 'hikoyalar/')}">{L(f"Barça {len(self.stories)} hikoya", f"Барча {len(self.stories)} ҳикоя", f"Все истории: {len(self.stories)}", f"All {len(self.stories)} stories")}</a></p></section>

<section class="sc-band sc-red"><header><h2>{L("Öz közingiz bilan köring", "Ўз кўзингиз билан кўринг", "Увидеть своими глазами", "See it for yourself")}</h2>
<p>{L(f"{len(site.monuments)} ta maskan: yodgorliklar, ziyoratgohlar, şarşaralar, ğorlar va daralar.",
      f"{len(site.monuments)} та маскан: ёдгорликлар, зиёратгоҳлар, шаршаралар, ғорлар ва даралар.",
      f"Мест в каталоге: {len(site.monuments)}. Памятники, святыни, водопады, пещеры и ущелья.",
      f"{len(site.monuments)} places: monuments, shrines, waterfalls, caves and gorges.")}</p></header>
<div class="sc-cards three tall">{places}</div>
<p><a class="sc-more" href="{site.url(lang, 'sayyohlik/')}">{L("Barça maskanlar xaritada", "Барча масканлар харитада", "Все места на карте", "All places on the map")}</a></p></section>

<section class="sc-band"><header><h2>{L("Surxon farzandlari", "Сурхон фарзандлари", "Дети Сурхана", "Children of Surkhan")}</h2>
<p>{L(f"{total} ta tarjimai hol: alloma va şoirlar, olim va sportçilar, qöşiqçi va çöponlar.",
      f"{total} та таржимаи ҳол: аллома ва шоирлар, олим ва спортчилар, қўшиқчи ва чўпонлар.",
      f"Биографий: {total}. Мыслители и поэты, учёные и спортсмены, певцы и чабаны.",
      f"{total} biographies: scholars and poets, scientists and athletes, singers and shepherds.")}</p></header>
<ul class="sc-people">{faces}</ul>
<p><a class="sc-more" href="{site.url(lang, 'katalog/')}">{L("Barça şaxslar", "Барча шахслар", "Все личности", "Everyone")}</a>
<a class="sc-more" href="{site.url(lang, 'tarixiy-siymolar/')}">{L("Buyuk tarixiy siymolar", "Буюк тарихий сиймолар", "Великие исторические личности", "Great historical figures")}</a></p></section>

<section class="sc-band" id="hududlar"><header><h2>{L("Siz qaysi tumandansiz?", "Сиз қайси тумандансиз?", "Из какого вы района?", "Which district are you from?")}</h2></header>
<div class="sc-map">{site.bw_map(lang, mahallas=False)}<nav class="sc-districts" aria-label="{L("Hududlar", "Ҳудудлар", "Территории", "Places")}">{districts}</nav></div>
{self.credits(lang, files)}</section></div>"""

    # ---------- history ----------
    def era_list(self, lang):
        site, history = self.site, self.site.history
        title = history.title(lang)
        nav = "".join(f'<a href="#{e["id"]}">{escape(e["short"][lang])}</a>' for e in self.eras)
        sections = []
        for e in self.eras:
            figures = "".join(f'<figure>{self.img(lang, f)}<figcaption>{site.photos.caption(lang, self.photos[f])}'
                              f'{site.photos.credit(lang, self.photos[f])}</figcaption></figure>' for f in e["photos"])
            links = "".join(history.link(lang, history.by_slug[k]) for k in e["chapters"])
            sites = " · ".join(f'<a href="{site.url(lang, "yodgorliklar/" + k + "/")}">{escape(self.mname(history.sites[k], lang))}</a>'
                               for k in e["sites"])
            open_attr = " open" if not sections else ""
            sections.append(f"""<details class="sc-era" id="{e['id']}"{open_attr}><summary><span class="sc-period">{escape(e['period'][lang])}</span><strong>{escape(e['title'][lang])}</strong></summary><div class="sc-era-body"><div class="sc-figures">{figures}</div>
<div><p>{escape(e['text'][lang])}</p><div class="sc-chapters">{links}</div><p class="sc-sites">{sites}</p></div></div></details>""")
        lead = site.L(lang, "Ğordagi boladan boşlab bugungi kungaça. Har davr ostida unga oid boblar va yodgorliklar turadi.",
                      "Ғордаги боладан бошлаб бугунги кунгача. Ҳар давр остида унга оид боблар ва ёдгорликлар туради.",
                      "От ребёнка из пещеры до наших дней. У каждой эпохи свои главы и памятники.",
                      "From the child in the cave to the present day. Each era opens onto its own chapters and monuments.")
        return f"""<div class="showcase">
<section class="sc-hero sc-red"><div><h1>{title}</h1><p>{lead}</p></div>{self.img(lang, 'sherobod-13-a34f3.jpg', priority=True)}</section>
<nav class="sc-band sc-gold sc-jump" aria-label="{title}">{nav}</nav>
<div class="sc-eras">{''.join(sections)}</div></div>"""

    # ---------- stories ----------
    def stories_index(self, lang, cards, legends):
        L = lambda *words: self.site.L(lang, *words)
        labels = (("all", L("Barçasi", "Барчаси", "Все", "All")),
                  ("odamlar", L("Odamlar", "Одамлар", "Люди", "People")),
                  ("rivoyat", L("Rivoyat va meros", "Ривоят ва мерос", "Предания и наследие", "Legends and heritage")),
                  ("tarix", L("Tarix", "Тарих", "История", "History")),
                  ("tumanlar", L("Tumanlar", "Туманлар", "Районы", "Districts")))
        counts = Counter(self.story_kind(k) for k in self.stories)
        counts["all"] = len(self.stories)
        buttons = "".join(f'<button type="button" data-storycat="{k}" aria-pressed="{"true" if k == "all" else "false"}">{label} {counts[k]}</button>'
                          for k, label in labels)
        lead = L("Çempion qanday yetişgan, xazina qayerdan topilgan, qal’ada rostdan ham qirq qiz yaşaganmi?",
                 "Чемпион қандай етишган, хазина қаердан топилган, қалъада ростдан ҳам қирқ қиз яшаганми?",
                 "Как вырастает чемпион, где нашли клад и правда ли в крепости жили сорок девушек?",
                 "How is a champion made, where was the hoard found, and did forty girls really live in the fortress?")
        group = L("Hikoya turi", "Ҳикоя тури", "Тема истории", "Story type")
        return f"""<div class="showcase">
<section class="sc-hero sc-teal">{self.img(lang, self.stories_photo, priority=True)}<div><h1>{self.stories_title(lang)}</h1><p>{lead}</p></div></section>
<div class="sc-band sc-gold">{legends}</div>
<div class="sc-band" id="stories"><div class="sc-filter" role="group" aria-label="{group}">{buttons}</div>
{self._split_cards(lang, cards)}{self.credits(lang, [self.stories_photo])}</div></div>"""

    def _split_cards(self, lang, cards, keep=12):
        parts = cards.split("<article")
        if len(parts) - 1 <= keep:
            return f'<div class="story-grid">{cards}</div>'
        head = "<article".join(parts[:keep + 1])
        rest = "<article" + "<article".join(parts[keep + 1:])
        label = self.site.L(lang, "Boşqa hikoyalar", "Бошқа ҳикоялар", "Другие истории", "More stories")
        return (f'<div class="story-grid">{head}</div>'
                f'<details class="sc-more-cards"><summary>{label} ({len(parts) - 1 - keep})</summary>'
                f'<div class="story-grid">{rest}</div></details>')

    # ---------- travel ----------
    def travel(self, lang):
        """Day routes, short films and practical notes placed above the sights map."""
        site = self.site
        L = lambda *words: site.L(lang, *words)
        sites = site.history.sites
        place = lambda slug: site.url(lang, f"yodgorliklar/{slug}/")
        name = lambda slug: escape(self.mname(sites[slug], lang))
        permit = L("Çegara ruxsatnomasi kerak", "Чегара рухсатномаси керак", "Нужен пропуск в погранзону", "Border permit needed")
        watch = L("Videoni köriş", "Видеони кўриш", "Смотреть видео", "Watch the film")
        reading = L("Yölda öqing", "Йўлда ўқинг", "Почитать в дороге", "Read on the way")
        routes, sections, used, linked = self.routes, [], [self.travel_photo], ""
        for route, tone in zip(routes, ("", " sc-teal", " sc-gold", "")):
            cards = ""
            for number, stop in enumerate(route["stops"], 1):
                text = escape(stop["text"][lang])
                badge = f'<em class="sc-permit">{permit}</em>' if stop.get("permit") else ""
                if stop["photo"]:
                    used.append(stop["photo"])
                    top, below = self.img(lang, stop["photo"]), f"<span>{text}</span>"
                elif photo := sites[stop["site"]].get("photo"):
                    # Shown from Wikimedia until a local copy is in the album.
                    label = name(stop["site"])
                    top = self.site.img_tag(photo["url"], photo, "", self.mname(sites[stop["site"]], lang),
                                            (330, 500, 960), "(max-width:760px) 45vw, 400px")
                    below = f"<span>{text}</span>"
                    linked += (f'<li>{label}<div class="ph-credit">{escape(photo["author"])} / <a href="{photo["license_url"]}">{photo["license"]}</a>'
                               f' · <a href="{escape(photo["source_url"])}">Wikimedia Commons</a></div></li>')
                else:
                    top, below = f'<span class="sc-plain">{text}</span>', ""
                cards += f'<li><a href="{place(stop["site"])}">{top}<strong>{number}. {name(stop["site"])}</strong>{below}{badge}</a></li>'
            film = route["video"]
            used.append(film["photo"])
            title = escape(film["title"][lang])
            video = (f'<figure class="sc-film"><a class="sc-video" href="https://www.youtube.com/watch?v={film["id"]}" data-video="{film["id"]}" '
                     f'data-title="{title}">{self.img(lang, film["photo"])}<span class="sc-play">{watch} · {film["length"]}</span></a>'
                     f'<figcaption><strong>{title}</strong> YouTube · {escape(film["by"])}</figcaption></figure>')
            tales = "".join(f'<a href="{self.story_url(lang, k)}"><strong>{escape(self.story_text(self.stories[k], "title", lang))}</strong>'
                            f'<span>{escape(self.story_text(self.stories[k], "dek", lang))}</span></a>' for k in route["stories"])
            wrap_open = "" if not sections else f'<details class="sc-more-block"><summary>{escape(route["title"][lang])}</summary>'
            wrap_close = "" if not sections else "</details>"
            items = cards.split("<li>")
            kind = 'four' if len(route['stops']) > 6 else 'three'
            stops_html = f'<ol class="sc-cards {kind} sc-stops">{cards}</ol>'
            if len(items) - 1 > 4:
                head = "<li>".join(items[:5])
                rest = "<li>" + "<li>".join(items[5:])
                more = L(f"Yana {len(items) - 5} manzil", f"Яна {len(items) - 5} манзил",
                         f"Ещё остановок: {len(items) - 5}", f"{len(items) - 5} more stops")
                stops_html = (f'<ol class="sc-cards three sc-stops">{head}</ol>'
                              f'<details class="sc-more-block"><summary>{more}</summary>'
                              f'<ol class="sc-cards three sc-stops" start="5">{rest}</ol></details>')
            film_label = L("Film va öqiş uçun", "Фильм ва ўқиш учун", "Фильм и чтение",
                           "Film and reading")
            sections.append(wrap_open + f"""<section class="sc-band sc-route{tone}" id="{route['id']}"><header><h2>{escape(route['title'][lang])}</h2><p>{escape(route['note'][lang])}</p></header>
{stops_html}
<details class="sc-more-block"><summary>{film_label}</summary><div class="sc-watch">{video}<div class="sc-rows"><h3>{reading}</h3>{tales}</div></div></details></section>""" + wrap_close)
        used += [f for _, f in self.gallery]
        picks = "".join(f'<a href="#{r["id"]}">{escape(r["title"][lang])}</a>' for r in routes)
        more = "".join(f'<a href="{place(slug)}">{self.img(lang, file)}<strong>{name(slug)}</strong></a>' for slug, file in self.gallery)
        link = lambda slug, label: f'<a href="{place(slug)}">{label}</a>'
        closed = L(
            f'{link("paygambar-oroli", "Payğambar oroli")} va {link("zulkifl-maqbarasi", "Zulkifl maqbarasi")} qöriqxona va davlat çegarasi hududida. {link("surxon-davlat-qoriqxonasi", "Surxon davlat qöriqxonasi")} ham erkin sayyohlik uçun yopiq. {link("qoratepa", "Qoratepa")}ga kiriş çeklangan. {link("xatak-gori", "Xatak ğori")} tik qoyada, 15–20 metr balandda: unga çiqiş xavfli.',
            f'{link("paygambar-oroli", "Пайғамбар ороли")} ва {link("zulkifl-maqbarasi", "Зулкифл мақбараси")} қўриқхона ва давлат чегараси ҳудудида. {link("surxon-davlat-qoriqxonasi", "Сурхон давлат қўриқхонаси")} ҳам эркин сайёҳлик учун ёпиқ. {link("qoratepa", "Қоратепа")}га кириш чекланган. {link("xatak-gori", "Хатак ғори")} тик қояда, 15–20 метр баландда: унга чиқиш хавфли.',
            f'{link("paygambar-oroli", "Остров Пайгамбар")} и {link("zulkifl-maqbarasi", "мавзолей Зуль-Кифла")} находятся в заповеднике у государственной границы. {link("surxon-davlat-qoriqxonasi", "Сурханский заповедник")} тоже закрыт для свободного посещения. Доступ на {link("qoratepa", "Каратепа")} ограничен. {link("xatak-gori", "Пещера Хатак")} расположена в отвесной скале на высоте 15–20 метров, подниматься туда опасно.',
            f'{link("paygambar-oroli", "Aral-Paygambar island")} and the {link("zulkifl-maqbarasi", "Zul-Kifl mausoleum")} lie in a reserve on the state border. The {link("surxon-davlat-qoriqxonasi", "Surkhan State Reserve")} is also closed to casual visits. Access to {link("qoratepa", "Kara-tepe")} is restricted. {link("xatak-gori", "Khatak Cave")} sits 15 to 20 metres up a sheer cliff, and climbing to it is dangerous.')
        notes = (
            (L("Çegara ruxsatnomasi", "Чегара рухсатномаси", "Пропуск в погранзону", "Border permit"),
             L("Fayoztepa va Sangardakka boriş uçun çegara ruxsatnomasi kerak. Uni yölga çiqişdan oldin oling, pasportingiz ham yoningizda bölsin.",
               "Фаёзтепа ва Сангардакка бориш учун чегара рухсатномаси керак. Уни йўлга чиқишдан олдин олинг, паспортингиз ҳам ёнингизда бўлсин.",
               "Для поездки на Фаязтепа и в Сангардак нужен пропуск в пограничную зону. Оформите его до выезда и возьмите с собой паспорт.",
               "You need a border permit for Fayaztepa and Sangardak. Get it before you set out, and carry your passport.")),
            (L("Qaçon boriş kerak?", "Қачон бориш керак?", "Когда ехать?", "When to go"),
             L("Termizda yoz juda issiq. Sangardakda esa suv may–sentabrda köp böladi, şuning uçun yozda toğ tomonni tanlang. «Boysun bahori» festivali 2022-yildan beri ikki yilda bir ötadi; 2026-yilda u 1–7-may kunlari böldi.",
               "Термизда ёз жуда иссиқ. Сангардакда эса сув май–сентябрда кўп бўлади, шунинг учун ёзда тоғ томонни танланг. «Бойсун баҳори» фестивали 2022 йилдан бери икки йилда бир ўтади; 2026 йилда у 1–7 май кунлари бўлди.",
               "Лето в Термезе очень жаркое. В Сангардаке воды больше всего с мая по сентябрь, поэтому летом выбирайте горы. Фестиваль «Бойсун бахори» с 2022 года проходит раз в два года; в 2026 году он состоялся 1–7 мая.",
               "Summer in Termez is very hot. Sangardak has most water from May to September, so choose the mountains then. The Boysun Bahori festival has been held every two years since 2022; in 2026 it ran from 1 to 7 May.")),
            (L("Qanday boriladi?", "Қандай борилади?", "Как добраться?", "How to get there"),
             L("Toşkentdan Termizga tungi poyezd va samolyot qatnaydi. Jadvalni çipta oliş paytida tekşiring. Viloyat içida eng qulayi maşina: manzillarning köpi şahardan taşqarida.",
               "Тошкентдан Термизга тунги поезд ва самолёт қатнайди. Жадвални чипта олиш пайтида текширинг. Вилоят ичида энг қулайи машина: манзилларнинг кўпи шаҳардан ташқарида.",
               "Из Ташкента в Термез ходит ночной поезд и летают самолёты. Расписание проверьте при покупке билета. По области удобнее всего на машине: большинство мест за городом.",
               "A night train and flights run from Tashkent to Termez. Check times when you book. Within the region a car is easiest, as most places are outside the towns.")))
        tips = "".join(f"<div><h3>{escape(a)}</h3><p>{escape(b)}</p></div>" for a, b in notes)
        return f"""<div class="showcase sc-travel">
<section class="sc-hero sc-teal">{self.img(lang, self.travel_photo, priority=True)}<div><h1>{L("Surxonga sayohat", "Сурхонга саёҳат", "Путешествие в Сурхан", "Visit Surkhan")}</h1>
<p>{L("Bir vohada Budda monastiri, sufiy ziyoratgohlari va toğ şarşarasi. Qaysi biridan boşlaysiz?", "Бир воҳада Будда монастири, суфий зиёратгоҳлари ва тоғ шаршараси. Қайси биридан бошлайсиз?", "Буддийский монастырь, суфийские святыни и горный водопад в одной долине. С чего начнёте?", "A Buddhist monastery, Sufi shrines and a mountain waterfall in one valley. Where will you start?")}</p>
<nav class="sc-picks" aria-label="{L("Yönalişlar", "Йўналишлар", "Маршруты", "Routes")}">{picks}</nav></div></section>
{"".join(sections)}
{self.videos_section(lang)}
<details class="sc-more-block sc-band"><summary>{L("Yana qayerga?", "Яна қаерга?", "Куда ещё?", "Where else?")}</summary><div class="sc-cards four sc-gallery">{more}</div></details>
<section class="sc-band"><header><h2>{L("Yölga çiqişdan oldin", "Йўлга чиқишдан олдин", "Перед поездкой", "Before you go")}</h2></header><div class="sc-tips">{tips}</div>
<div class="sc-closed"><h3>{L("Bu yerlarga erkin kirib bölmaydi", "Бу ерларга эркин кириб бўлмайди", "Сюда нельзя попасть свободно", "Not open to casual visitors")}</h3><p>{closed}</p></div>{self.credits(lang, used, linked)}</section></div>"""

    # ---------- districts ----------
    def featured(self, people, lang):
        """Editorial order for the top cards: portrait, documented works, research, then name."""
        ranked = sorted(people, key=lambda p: (not p.get("photo"), not p.get("works"), not p.get("research_highlight"),
                                               self.name_of(p, lang)))
        return ranked[:4]

    def district(self, lang, t, born_here, none_yet):
        site, history = self.site, self.site.history
        L = lambda *words: site.L(lang, *words)
        key, name = t["id"], t["name"][lang]
        people = [p for p in site.atlas if p.get("territory_id") == key]
        top = self.featured(people, lang)
        rest = sorted((p for p in people if p not in top), key=lambda p: self.name_of(p, lang))
        story = self.stories.get("tuman-" + key)
        cover = site.photos.previews[f"hudud/{key}/"]["file"]
        album = [p["file"] for p in site.photos.albums[key] if p["file"] not in {cover, *self.small}][:3]
        population = (site.territory_info.get(key, {}).get("socio", {}).get("population") or {})
        number = lambda n: f"{n:,.0f}".replace(",", " ")
        mahallas = sorted((m for m in site.mahallas if m["district_id"] == key), key=lambda m: m["name"])
        facts = []
        if population:
            facts.append((number(population["value"]), L("aholi", "аҳоли", "жителей", "people") + f', {population.get("year", "")}'))
        if t.get("area_km2"):
            facts.append((number(t["area_km2"]) + " km²", L("hudud", "ҳудуд", "площадь", "area")))
        if mahallas:
            facts.append((str(len(mahallas)), L("mahalla", "маҳалла", "махаллей", "mahallas")))
        fact_html = "".join(f"<span><strong>{a}</strong>{escape(b)}</span>" for a, b in facts)
        local = history.places[key]
        dek = self.story_text(story, "dek", lang) if story else local["lead"][lang]
        tale = ""
        if story:
            first = self.story_text(story, "narrative", lang).split("\n\n")[0]
            tale = (f'<h2>{escape(self.story_text(story, "title", lang))}</h2><p>{escape(first)}</p>'
                    f'<p><a class="sc-more" href="{self.story_url(lang, story["slug"])}">{L("Hikoyani öqiş", "Ҳикояни ўқиш", "Читать историю", "Read the story")}</a></p>')
        else:
            tale = f'<h2>{escape(local["title"][lang])}</h2><p>{escape(local["lead"][lang])}</p>'
        places, more = [], []
        for m in site.monuments:
            if m["district_id"] != key: continue
            href = site.url(lang, "yodgorliklar/" + m["slug"] + "/")
            label = escape(self.mname(m, lang))
            url = (m.get("photo") or {}).get("url")
            if url:
                tag = site.img_tag(url, m.get("photo"), "", self.mname(m, lang),
                                   (330, 500, 960), "(max-width:760px) 45vw, 400px")
                places.append(f'<a href="{href}">{tag}<strong>{label}</strong></a>')
            else:
                more.append(f'<a href="{href}">{label}</a>')
        sites = ""
        if places or more:
            sites = (f'<details class="sc-more-block"><summary>{L("Maskanlar", "Масканлар", "Места", "Places to see")}</summary>'
                     + (f'<div class="sc-cards three">{"".join(places)}</div>' if places else "")
                     + (f'<p class="sc-links">{"".join(more)}</p>' if more else "") + "</details>")
        fields = Counter(p.get("occupation_id") for p in rest if p.get("occupation_id") in site.omap)
        filters = ""
        if len(fields) > 1:
            everyone = L("Barçasi", "Барчаси", "Все", "All")
            filters = (f'<div class="sc-filter" role="group" aria-label="{L("Soha", "Соҳа", "Область", "Field")}">'
                       f'<button type="button" data-field="" aria-pressed="true">{everyone} {len(rest)}</button>'
                       + "".join(f'<button type="button" data-field="{k}" aria-pressed="false">{escape(site.omap[k]["name"][lang])} {n}</button>'
                                 for k, n in fields.most_common()) + "</div>")
        rows = "".join(site.person_row(lang, p) for p in rest)
        more_label = L(f"Yana {len(rest)} şaxs", f"Яна {len(rest)} шахс", f"Ещё {len(rest)} человек", f"{len(rest)} more people")
        others = (f'<details class="sc-more-block"><summary>{born_here} — {more_label}</summary>{filters}<ul class="people sc-list">{rows}</ul></details>'
                  if rest else "")
        faces = "".join(self.face(lang, p) for p in top) or f'<li class="empty">{none_yet}</li>'
        gallery = "".join(f"<figure>{self.img(lang, f)}<figcaption>{site.photos.caption(lang, self.photos[f])}</figcaption></figure>"
                          for f in album)
        names = "".join(f'<li><a href="{site.url(lang, "mahalla/" + m["id"] + "/")}">{escape(m["name"])}</a></li>' for m in mahallas)
        proud = L("Şu yerdan çiqqan odamlar", "Шу ердан чиққан одамлар", "Люди этой земли", "People of this place")
        return f"""<div class="showcase sc-district">
<section class="sc-hero sc-red">{self.img(lang, cover, priority=True)}<div>
<p class="crumb"><a href="{site.url(lang, 'hududlar/')}">{L("Hududlar", "Ҳудудлар", "Территории", "Places")}</a> / {escape(name)}</p>
<h1>{escape(name)}</h1><p>{escape(dek)}</p><p class="sc-facts">{fact_html}</p></div></section>
<section class="sc-band sc-split"><div>{tale}
<div class="sc-reading"><p class="centre">{history.local_link(lang, key)}</p>{site.toponyms.link(lang, key)}{history.related(lang, "districts", key)}</div></div>
<div class="place-grid">{site.bw_map(lang, highlight=key, mahallas=False, link=False, labels=False)}</div></section>
<section class="sc-band sc-teal"><header><h2>{proud}</h2></header><ul class="sc-people">{faces}</ul></section>
{others}{sites}
<details class="sc-more-block"><summary>{L("Suratlar", "Суратлар", "Фотографии", "Photographs")}</summary>
<div class="sc-cards three sc-album">{gallery}</div>{site.photos.link(lang, key)}{self.credits(lang, [cover, *album])}</details>
{self.district_video_block(lang, key)}
<details class="sc-mahallas"><summary>{L("Mahallalar", "Маҳаллалар", "Махалли", "Mahallas")} ({len(mahallas)})</summary><ul class="mahalla-list">{names}</ul></details></div>"""
