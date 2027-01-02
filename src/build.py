#!/usr/bin/env python3
"""Surxon vohasi static site generator.

Public output is built ONLY from approved records (explicit allowlist).
Research notes and unapproved records never reach dist/.
"""
import json, html, os, re, shutil, unicodedata
from pathlib import Path
from history import History
from toponyms import Toponyms
from travellers import Travellers
from cities import LostCities
from everyday import EverydayLife
from women import WomenInHistory
from region_stats import RegionStats
from photos import PhotoHistory
from legends import Legends
from showcase import Showcase
from collections import Counter, defaultdict

ROOT = Path(__file__).resolve().parent.parent
BASE = os.environ.get("BASE_PATH", "/Surxonim-farzandlari").rstrip("/")  # e.g. /Surxonim-farzandlari on GitHub Pages
SITE_ORIGIN = os.environ.get("SITE_ORIGIN", "https://sobirbe.github.io").rstrip("/")
DATA, DIST, ASSETS = ROOT / "data", ROOT / "dist", ROOT / "assets"

LANGS = ["uz", "uz_cyrl", "ru", "en"]  # English restored 2026-12-27 for tourists
LANG_PREFIX = {"uz": "", "uz_cyrl": "uz-cyrl/", "ru": "ru/", "en": "en/"}
LANG_LABEL = {"uz": "Özbekça", "uz_cyrl": "Ўзбекча", "ru": "Русский", "en": "English"}
# Single source of truth for choropleth fills AND legend swatches (review 2026-12-28:
# legend had drifted from map fills). (upper bound inclusive or None, colour, label)
CHOROPLETH = [(0, "#ECEEEB", "0"), (4, "#DCEFE8", "1–4"), (9, "#B4DCCE", "5–9"),
              (14, "#6FB59B", "10–14"), (19, "#2E7D64", "15–19"), (None, "#164E43", "20+")]
def choropleth_fill(n):
    for bound, colour, _lab in CHOROPLETH:
        if bound is None or n <= bound:
            return colour

UI = {
 "site": {"uz": "Surxon vohasi", "uz_cyrl": "Сурхон воҳаси", "ru": "Сурханская долина", "en": "Surkhan Valley"},
 "tagline": {"uz": "Surxon vohasini kaşf eting", "uz_cyrl": "Сурхон воҳасини кашф этинг",
             "ru": "Сурханская долина", "en": "Discover the Surkhan Valley"},
 "home": {"uz": "Boş sahifa", "uz_cyrl": "Бош саҳифа", "ru": "Главная", "en": "Home"},
 "territories": {"uz": "Hududlar", "uz_cyrl": "Ҳудудлар", "ru": "Районы", "en": "Districts"},
 "directory": {"uz": "Katalog", "uz_cyrl": "Каталог", "ru": "Каталог", "en": "Directory"},
 "occupations": {"uz": "Sohalar", "uz_cyrl": "Соҳалар", "ru": "Сферы деятельности", "en": "Occupations"},
 "historical": {"uz": "Buyuk tarixiy siymolar", "uz_cyrl": "Буюк тарихий сиймолар",
                "ru": "Выдающиеся исторические личности", "en": "Historical figures"},
 "literature": {"uz": "Adabiy meros", "uz_cyrl": "Адабий мерос", "ru": "Литературное наследие", "en": "Literary heritage"},
 "world": {"uz": "Surxondan dunyoga", "uz_cyrl": "Сурхондан дунёга", "ru": "Из Сурхана в мир", "en": "From Surkhan to the world"},
 "method": {"uz": "Metodologiya", "uz_cyrl": "Методология", "ru": "Методология", "en": "Methodology"},
 "all_territories": {"uz": "Barça tumanlar", "uz_cyrl": "Барча туманлар", "ru": "Все районы", "en": "All districts"},
 "published": {"uz": "Saytda e'lon qilingan tarjimai hollar", "uz_cyrl": "Сайтда эълон қилинган таржимаи ҳоллар",
               "ru": "Опубликованные на сайте биографии", "en": "Biographies published on this site"},
 "none_yet": {"uz": "Bu hudud böyiça tarjimai hollar hali e'lon qilinmagan.",
              "uz_cyrl": "Бу ҳудуд бўйича таржимаи ҳоллар ҳали эълон қилинмаган.",
              "ru": "Биографии по этой территории пока не опубликованы.",
              "en": "No biographies have been published for this place yet."},
 "born_here": {"uz": "Şu yerda tuğilganlar", "uz_cyrl": "Шу ерда туғилганлар",
               "ru": "Родившиеся здесь", "en": "Born here"},
 "search": {"uz": "Ism, hudud yoki soha böyiça qidiriş", "uz_cyrl": "Исм, ҳудуд ёки соҳа бўйича қидириш",
            "ru": "Поиск по имени, территории или области", "en": "Search by name, place or field"},
 "clear": {"uz": "Filtrlarni tozalaş", "uz_cyrl": "Фильтрларни тозалаш", "ru": "Сбросить фильтры", "en": "Clear filters"},
 "life": {"uz": "Hayot yöli", "uz_cyrl": "Ҳаёт йўли", "ru": "Жизненный путь", "en": "Life path"},
 "achievements": {"uz": "Asosiy yutuqlari", "uz_cyrl": "Асосий ютуқлари", "ru": "Главные достижения", "en": "Main achievements"},
 "works": {"uz": "Asarlari", "uz_cyrl": "Асарлари", "ru": "Произведения", "en": "Works"},
 "sources": {"uz": "Manbalar", "uz_cyrl": "Манбалар", "ru": "Источники", "en": "Sources"},
 "same_place": {"uz": "Şu tumandan", "uz_cyrl": "Шу тумандан", "ru": "Из этого района", "en": "From this district"},
 "same_field": {"uz": "Şu sohada", "uz_cyrl": "Шу соҳада", "ru": "В этой области", "en": "In this field"},
 "birthplace": {"uz": "Tuğilgan joyi", "uz_cyrl": "Туғилган жойи", "ru": "Место рождения", "en": "Birthplace"},
 "fallback": {"uz": "", "uz_cyrl": "Матн ҳозирча лотин ёзувида берилган.",
              "ru": "Текст пока доступен на узбекском языке.",
              "en": "This text is currently available in Uzbek."},
 "nominate": {"uz": "Nomzod tavsiya qiliş", "uz_cyrl": "Номзод тавсия қилиш",
              "ru": "Предложить кандидатуру", "en": "Nominate a person"},
 "report_error": {"uz": "Xatoni bildiriş", "uz_cyrl": "Хatони билдириш", "ru": "Сообщить об ошибке", "en": "Report an error"},
}
# fix a typo guard
UI["report_error"]["uz_cyrl"] = "Хатoни билдириш".replace("o", "о")

PRIVATE_FIELDS = {"phone", "email", "contact", "address", "consent", "review_notes", "private_notes"}
PUBLIC_PERSON_FIELDS = [
    "id", "slug", "collection", "name", "aliases", "territory_id", "birthplace_wording",
    "birth_year", "death_year", "birth_hijri", "death_hijri", "date_uncertainty",
    "occupation_id", "summary", "achievements", "timeline", "works", "international",
    "sources", "association_type", "association_note", "original_name", "teachers",
    "students", "legacy", "memorial", "tradition", "discipline",
]

def esc(x): return html.escape(str(x), quote=True)
def load(name): return json.loads((DATA / name).read_text(encoding="utf-8"))

def source_publisher(url):
    """Publisher key for source-depth labelling: subdomains of one publisher
    (n.ziyouz.com / ziyouz.com, jurnal.tamaddunnuri.uz, ru.wikipedia.org)
    count once, so several links from one outlet are not independent depth."""
    from urllib.parse import urlsplit
    host = (urlsplit(url).hostname or "").lower().removeprefix("www.")
    parts = [part for part in host.split(".") if part]
    return ".".join(parts[-2:]) if len(parts) >= 2 else host

def active_source_publishers(person):
    sources = {s["url"]: s for s in person.get("sources", []) if s.get("url")}
    return {source_publisher(url) for url, s in sources.items()
            if not s.get("unavailable_on")}

def normalize(s):
    s = str(s).lower()
    for k, v in {"ў": "o", "ғ": "g", "қ": "q", "ҳ": "h", "ё": "yo"}.items():
        s = s.replace(k, v)
    repl = {"ş": "sh", "ç": "ch", "ğ": "g", "ö": "o", "ü": "u", "‘": "", "’": "", "`": "", "'": "", "ʻ": "", "ʼ": "",
            "қ": "q", "ғ": "g", "ҳ": "h", "ў": "o", "ж": "j", "ш": "sh", "ч": "ch", "х": "x",
            "а": "a", "б": "b", "в": "v", "г": "g", "д": "d", "е": "e", "ё": "yo", "з": "z",
            "и": "i", "й": "y", "к": "k", "л": "l", "м": "m", "н": "n", "о": "o", "п": "p",
            "р": "r", "с": "s", "т": "t", "у": "u", "ф": "f", "ц": "ts", "щ": "sh", "ъ": "",
            "ы": "i", "ь": "", "э": "e", "ю": "yu", "я": "ya"}
    for k, v in repl.items(): s = s.replace(k, v)
    s = re.sub(r"[^a-z0-9 ]", " ", s)
    for a,b in [("termez","termiz"),("baysun","boysun"),("denau","denov"),("sherabad","sherobod"),
                ("jarkurgan","jarqorgon"),("jarqurgan","jarqorgon"),("shurchi","shorchi"),("shurci","shorchi"),
                ("teshik tash","teshiktosh"),("teshiktash","teshiktosh"),("surkhandarya","surxondaryo"),
                ("surkhan","surxon")]:
        s = re.sub(r"\b"+a+r"\b", b, s)
    return re.sub(r"\s+", " ", s).strip()

def validate(territories, occupations, people):
    errors = []
    tids = [t["id"] for t in territories]
    if len(tids) != len(set(tids)): errors.append("duplicate territory ids")
    if len(territories) != 15: errors.append(f"expected 15 territories, got {len(territories)}")
    if "termiz-shahri" not in tids or "termiz-tumani" not in tids:
        errors.append("Termiz city/district must both exist separately")
    oids = {o["id"] for o in occupations}
    pids = [p["id"] for p in people]
    if len(pids) != len(set(pids)): errors.append("duplicate person ids")
    slugs = [p["slug"] for p in people]
    if len(slugs) != len(set(slugs)): errors.append("duplicate person slugs")
    for p in people:
        bad = PRIVATE_FIELDS & set(p.keys())
        if bad: errors.append(f"{p['id']}: private fields present {bad}")
        if p.get("territory_id") and p["territory_id"] not in tids:
            errors.append(f"{p['id']}: unknown territory {p['territory_id']}")
        if p.get("occupation_id") and p["occupation_id"] not in oids:
            errors.append(f"{p['id']}: unknown occupation {p['occupation_id']}")
        if p.get("status") == "approved":
            urls = [s.get("url") for s in p.get("sources", []) if s.get("url")]
            if len(urls) != len(set(urls)):
                errors.append(f"{p['id']}: duplicate citation URL")
            if not p.get("sources"): errors.append(f"{p['id']}: approved without sources")
            if p.get("collection") == "historical":
                if not p.get("association_type"):
                    errors.append(f"{p['id']}: historical without association_type")
            else:
                if not p.get("birthplace_wording"):
                    errors.append(f"{p['id']}: approved atlas record without birthplace evidence wording")
                if not p.get("achievements"):
                    errors.append(f"{p['id']}: approved atlas record without achievements")
    return errors

RU_NAME_OVERRIDES = {"eldor-shomurodov": "Эльдор Шомуродов",
                     "bahodir-jalolov": "Баходир Джалолов"}

def to_ru(t):
    """Russian rendering of an Uzbek Latin name: transliteration, never invention.
    Stored name.ru always wins; this only fills the gap (359/385 in batch 3 audit)."""
    t = re.sub(r"(?i)kh", lambda m: "X" if m.group(0)[0].isupper() else "x", t)
    t = re.sub(r"(?i)x[öo]ja", lambda m: "Xodja" if m.group(0)[0].isupper() else "xodja", t)
    return (to_cyrl(t).replace("Ў", "У").replace("ў", "у").replace("Ғ", "Г")
            .replace("ғ", "г").replace("Қ", "К").replace("қ", "к")
            .replace("Ҳ", "Х").replace("ҳ", "х"))

def to_en(t):
    """English-convention spelling of an Uzbek Latin name (stored name.en wins)."""
    for a, b in [("Ş", "Sh"), ("ş", "sh"), ("Ç", "Ch"), ("ç", "ch"),
                 ("Ğ", "Gh"), ("ğ", "gh"), ("Ö", "O‘"), ("ö", "o‘")]:
        t = t.replace(a, b)
    return t

def commons_base(photo):
    """Special:FilePath base for a photo record, from its Commons source."""
    url = (photo or {}).get("url") or ""
    if "Special:FilePath/" in url:
        return url.split("?")[0]
    src = (photo or {}).get("source_url") or (photo or {}).get("source") or ""
    for marker in ("/wiki/File:", "/wiki/File%3A"):
        if marker in src:
            return "https://commons.wikimedia.org/wiki/Special:FilePath/" + src.split(marker, 1)[1]
    if "commons.wikimedia.org/wiki/" in src and src.rsplit(".", 1)[-1].lower() in ("jpg", "jpeg", "png"):
        return "https://commons.wikimedia.org/wiki/Special:FilePath/" + src.rsplit("/wiki/", 1)[1]
    return ""

def commons_srcset(photo, widths):
    base = commons_base(photo)
    return ", ".join(f"{base}?width={w} {w}w" for w in widths) if base else ""

def name_of(person, lang):
    n = person.get("name", {})
    if n.get(lang):
        return n[lang]
    if not n.get("uz"):
        return person["slug"]
    if lang == "uz_cyrl":
        return to_cyrl(n["uz"])
    if lang == "ru":
        return RU_NAME_OVERRIDES.get(person.get("slug"), to_ru(n["uz"]))
    if lang == "en":
        return to_en(n["uz"])
    return n["uz"]

def works_for(person, lang):
    # Atlas titles carry works_en/works_ru glosses and works_uz for Cyrillic;
    # the Cyrillic fallback transliterates so Latin titles never leak there.
    if lang == "uz_cyrl":
        return [to_cyrl(t) for t in person.get("works_uz") or person.get("works", [])]
    return person.get("works_" + lang) or person.get("works", [])


def years(person):
    if "regional_context" in person:
        return person["regional_context"]["dates"]
    b, d = person.get("birth_year"), person.get("death_year")
    if b and d: return f"{b}–{d}"
    if b: return f"{b}–"
    if d: return f"–{d}"
    return ""

def to_cyrl(t):
    if re.search(r"\b[IVXLCDM]+\b", t):
        return "".join(part if re.fullmatch(r"[IVXLCDM]+", part) else to_cyrl(part)
                       for part in re.split(r"(\b[IVXLCDM]+\b)", t))
    t = re.sub("[‘’ʻʼ]", "'", t)
    # Context-aware: word-initial e -> э (esa->эса, edi->эди); yü->ю (yüz->юз), ü->у (üç->уч)
    t = re.sub(r"(?<![A-Za-zÖĞŞÇöğşçÜü])E", "Э", t)
    t = re.sub(r"(?<![A-Za-zÖĞŞÇöğşçÜü])e", "э", t)
    t = t.replace("Yü","Ю").replace("yü","ю").replace("Ü","У").replace("ü","у")
    t = re.sub(r"(?i)\bkh", lambda m: "Х" if m.group(0)[0].isupper() else "х", t)
    t = re.sub(r"ey\b", "ей", t)
    for a,b in [("w","в"),("W","В"),("ı","и"),("İ","И"),("ä","а"),("ï","и"),("ŗ","р")]:
        t = t.replace(a,b)
    pairs=[("Ö","Ў"),("ö","ў"),("Ğ","Ғ"),("ğ","ғ"),("Ş","Ш"),("ş","ш"),("Ç","Ч"),("ç","ч"),
    ("O'","Ў"),("o'","ў"),("G'","Ғ"),("g'","ғ"),("Sh","Ш"),("sh","ш"),("Ch","Ч"),("ch","ч"),
    ("Ng","Нг"),("ng","нг"),("Ya","Я"),("ya","я"),("Yu","Ю"),("yu","ю"),("Yo","Ё"),("yo","ё"),
    ("Ye","Е"),("ye","е"),("A","А"),("a","а"),("B","Б"),("b","б"),("D","Д"),("d","д"),("E","Э"),("e","е"),
    ("F","Ф"),("f","ф"),("G","Г"),("g","г"),("H","Ҳ"),("h","ҳ"),("I","И"),("i","и"),("J","Ж"),("j","ж"),
    ("K","К"),("k","к"),("L","Л"),("l","л"),("M","М"),("m","м"),("N","Н"),("n","н"),("O","О"),("o","о"),
    ("P","П"),("p","п"),("Q","Қ"),("q","қ"),("R","Р"),("r","р"),("S","С"),("s","с"),("T","Т"),("t","т"),
    ("U","У"),("u","у"),("V","В"),("v","в"),("X","Х"),("x","х"),("Y","Й"),("y","й"),("Z","З"),("z","з"),("'","ъ")]
    for a,b in pairs: t=t.replace(a,b)
    return t.replace("c","ч").replace("C","Ч")


def story_text(st, field, lang):
    value = st.get(field+"_"+lang) or st.get(field+"_uz") or st.get(field) or ""
    if isinstance(value, list):
        value = " · ".join(f"{row['label']}: {row['value']}" for row in value)
    return to_cyrl(value) if lang == "uz_cyrl" and not st.get(field+"_uz_cyrl") else value


def mname(m,lang):
    if lang=="uz_cyrl":
        # Retain Roman numerals in site names such as Bandixontepa II.
        name = m.get("name_uz","")
        return "".join(part if re.fullmatch(r"[IVXLCDM]+", part) else to_cyrl(part)
                       for part in re.split(r"(\b[IVXLCDM]+\b)", name))
    return m.get("name_"+lang) or m.get("name_uz","")
def mfield(m,field,lang):
    if lang=="uz_cyrl":
        v = m.get(field+"_uz_cyrl")
        if v:
            for a,b in [("üч","уч"),("йüз","юз"),("ü","у"),(" еса "," эса "),(" еди "," эди "),(" емас "," эмас ")]:
                v = v.replace(a,b)
            return v
        return to_cyrl(m.get(field+"_uz") or m.get(field) or "")
    return m.get(field+"_"+lang) or m.get(field+"_uz") or m.get(field) or ""


class Site:
    def __init__(self):
        self.translations = load("achievement_translations.json")
        self.territories = load("territories.json")
        self.territory_info = load("territory_info.json") if (DATA / "territory_info.json").exists() else {}
        self.mahallas = load("mahallas.json") if (DATA / "mahallas.json").exists() else []
        self.occupations = load("occupations.json")
        self.geometry = load("geometry.json")
        all_people = load("people.json")
        try:
            self.stories = load("stories.json")
            self.monuments = load("monuments.json")
        except Exception:
            self.stories = []
            self.monuments = []
        errors = validate(self.territories, self.occupations, all_people)
        if errors:
            raise SystemExit("VALIDATION FAILED:\n- " + "\n- ".join(errors))
        self.people = [p for p in all_people if p.get("status") == "approved"]
        self.atlas = [p for p in self.people if p.get("collection", "atlas") == "atlas"]
        self.book = load("scholars.json")
        self.scholar_pages = {r["profile"]: r["page"] for r in self.book["entries"] if "profile" in r}
        self.historical = [p for p in self.people if p.get("collection") == "historical"]
        self.tmap = {t["id"]: t for t in self.territories}
        self.omap = {o["id"]: o for o in self.occupations}
        self.history = History(self, load("history.json"), load("turning_points.json"), LANGS, name_of, mname)
        self.toponyms = Toponyms(self, load("toponyms.json"), LANGS)
        self.travellers = Travellers(self, load("travellers.json"), LANGS)
        self.cities = LostCities(self, load("lost_cities.json"), LANGS)
        self.everyday = EverydayLife(self, load("everyday.json"), LANGS)
        self.women = WomenInHistory(self, load("women.json"), LANGS, name_of)
        self.stats = RegionStats(self, load("region_stats.json"))
        self.photos = PhotoHistory(self, load("photo_history.json"), BASE)
        # Use the credited local copy only when it is the same Commons photograph.
        self.album_sources = {p["source"]: p for album in self.photos.albums.values() for p in album}
        for item in self.monuments + self.stories:
            photo = item.get("photo") or {}
            if photo.get("source_url") in self.album_sources:
                photo["url"] = self.photos.assets + self.album_sources[photo["source_url"]]["file"]
        self.legends = Legends(self, load("legends.json"), LANGS)
        self.readings = (self.travellers, self.cities, self.everyday, self.women)
        self.showcase = Showcase(self, load("eras.json"), LANGS, name_of, mname, story_text, works_for, to_cyrl, load("routes.json"))
        self.pages = []  # (relative path) for sitemap

    # ---------- helpers ----------
    def url(self, lang, path=""):
        return BASE + "/" + LANG_PREFIX[lang] + path

    def L(self, lang, uz, cyrl, ru, en):
        return {"uz": uz, "uz_cyrl": cyrl, "ru": ru, "en": en}[lang]

    def person_url(self, lang, p):
        if p.get("collection") == "historical":
            return self.url(lang, f"tarixiy-siymolar/{p['slug']}/")
        return self.url(lang, f"shaxs/{p['slug']}/")

    def counts_by_territory(self):
        c = Counter(p["territory_id"] for p in self.atlas if p.get("territory_id"))
        return c

    def sections(self, lang):
        """Every section of the site once. The menu and the footer both read this list."""
        t = lambda *words: self.L(lang, *words)
        return [
            ("history", [("tarix/", self.history.title(lang)), ("tarix/hudud/", self.history.local_title(lang)),
                         *((r.path, r.title(lang)) for r in (self.cities, self.travellers, self.everyday)),
                         (self.stats.path, self.stats.title(lang))]),
            ("places", [("yodgorliklar/", t("Tarixiy yodgorliklar", "Тарихий ёдгорликлар", "Памятники", "Monuments"))]),
            ("travel", [("sayyohlik/", t("Sayyohlik", "Сайёҳлик", "Туризм", "Sightseeing")),
                        ("yonalishlar/", t("Yönalişlar", "Йўналишлар", "Маршруты", "Routes"))]),
            ("people", [("katalog/", UI["directory"][lang]), ("tarixiy-siymolar/", UI["historical"][lang]),
                        (self.women.path, self.women.title(lang)),
                        ("davrlar/", t("Asrlar böyiça şaxslar", "Асрлар бўйича шахслар", "Люди по векам", "People by century")),
                        ("sohalar/", UI["occupations"][lang])]),
            ("culture", [("hikoyalar/", self.showcase.stories_title(lang)), ("adabiy-meros/", UI["literature"][lang]), (self.toponyms.path, self.toponyms.title(lang)),
                         (self.photos.path, self.photos.title(lang))]),
        ]

    def footer(self, lang):
        t = lambda *words: self.L(lang, *words)
        sections = dict(self.sections(lang))
        columns = [
            (t("Tarix", "Тарих", "История", "History"), sections["history"]),
            (t("Hikoyalar va madaniyat", "Ҳикоялар ва маданият", "Истории и культура", "Stories and culture"), sections["culture"]),
            (t("Şaxslar", "Шахслар", "Личности", "People"), sections["people"]),
            (t("Maskanlar va hududlar", "Масканлар ва ҳудудлар", "Места и районы", "Places and districts"),
             [*sections["places"], *sections["travel"], ("xarita/", t("Xarita", "Харита", "Карта", "Map")),
              ("raqamlarda/", t("Surxon raqamlarda", "Сурхон рақамларда", "Сурхан в цифрах", "Surkhan in numbers"))]),
            (t("Loyiha", "Лойиҳа", "Проект", "Project"),
             [("hissa/", t("Hissa qöşiş", "Ҳисса қўшиш", "Внести вклад", "Contribute")), ("metodologiya/", UI["method"][lang])]),
        ]
        return "".join(f'<div><strong>{esc(label)}</strong>' + "".join(
            f'<a href="{self.url(lang, path)}">{esc(text)}</a>' for path, text in items) + "</div>"
            for label, items in columns)

    def nav(self, lang, current="", path=""):
        def t(uz,cy,ru,en): return self.L(lang,uz,cy,ru,en)
        def direct(pth,txt,active):
            return f'<a href="{self.url(lang,pth)}"{" aria-current=page" if current in active else ""}>{esc(txt)}</a>'
        def group(label,items):
            cur=" cur" if any(pth==current for pth,_ in items) else ""
            sub="".join(f'<a href="{self.url(lang,pth)}"{" aria-current=page" if pth==current else ""}>{esc(txt)}</a>' for pth,txt in items)
            return f'<details class="nav-group{cur}"><summary>{esc(label)}</summary><div class="nav-menu">{sub}</div></details>'
        sections=dict(self.sections(lang))
        links=(group(t("Tarix","Тарих","История","History"),sections["history"])
               +group(t("Şaxslar","Шахслар","Личности","People"),sections["people"])
               +group(t("Maskanlar","Масканлар","Места","Places"),sections["places"])
               +group(t("Madaniyat","Маданият","Культура","Culture"),sections["culture"])
               +group(t("Sayyohlik","Сайёҳлик","Туризм","Travel"),sections["travel"])
               +direct("xarita/",t("Hududlar","Ҳудудлар","Районы","Districts"),("xarita/","hududlar/")))
        lang_links="".join(f'<a href="{self.url(l,path)}" lang="{l.replace("_","-")}"{" aria-current=true" if l==lang else ""}>{esc(LANG_LABEL[l])}</a>' for l in LANGS)
        return (f'<header class="top"><div class="wrap"><a class="wordmark" href="{self.url(lang)}">{esc(UI["site"][lang])}</a>'
                f'<button hidden type="button" class="nav-toggle" aria-expanded="false" aria-controls="site-menu">'
                f'<span aria-hidden="true"></span>{t("Menyu","Меню","Меню","Menu")}</button>'
                f'<div id="site-menu"><nav aria-label="{t("Asosiy menyu","Асосий меню","Главное меню","Main menu")}">{links}</nav></div>'
                f'<div class="langs" role="group" aria-label="{t("Til","Тил","Язык","Language")}">{lang_links}</div></div></header>')

    def page(self, lang, path, title, body, current=None, description=""):
        if current is None: current = path
        hreflang = "".join(
            f'<link rel="alternate" hreflang="{code}" href="{SITE_ORIGIN}{self.url(l, path)}">'
            for l, code in (("uz", "uz"), ("uz_cyrl", "uz-Cyrl"), ("ru", "ru"), ("en", "en")))
        hreflang += f'<link rel="alternate" hreflang="x-default" href="{SITE_ORIGIN}{self.url("uz", path)}">'
        canonical = f'<link rel="canonical" href="{SITE_ORIGIN}{self.url(lang, path)}">'
        goup = "" if path in ("","sohalar/","hissa/") or path.startswith("soha/") else '<p class="centre"><button onclick="window.scrollTo({top:0,behavior:\'smooth\'})">' + self.L(lang,"Yuqoriga","Юқорига","Наверх","Go up") + ' ↑</button></p>'
        extra = ""
        # Warm the Commons/thumb origins only on pages that use them, and
        # preload the first fetchpriority image with its exact srcset/sizes
        # so the LCP image is discovered in <head>, not after the header.
        hints = ""
        if "Special:FilePath" in body:
            hints = ('<link rel="preconnect" href="https://commons.wikimedia.org">'
                     '<link rel="preconnect" href="https://thumb.wikimedia.org">')
            hero = re.search(r'<img [^>]*fetchpriority="high"[^>]*>', body)
            if hero:
                srcset = re.search(r'srcset="([^"]+)"', hero.group(0))
                sizes = re.search(r'sizes="([^"]+)"', hero.group(0))
                if srcset and sizes:
                    hints += (f'<link rel="preload" as="image" fetchpriority="high"'
                              f' imagesrcset="{srcset.group(1)}" imagesizes="{sizes.group(1)}">')
        if path.startswith("tarix/"):
            extra = f'<link rel="stylesheet" href="{BASE}/assets/history.css">'
            if path == "tarix/":
                extra += f'<script defer src="{BASE}/assets/history.js"></script>'
        doc = f"""<!DOCTYPE html>
<html lang="{lang.replace('_', '-')}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><script>document.documentElement.classList.add("js")</script>
<meta name="theme-color" content="#0b5f6b">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 100 100%27%3E%3Crect width=%27100%27 height=%27100%27 fill=%27%230b5f6b%27/%3E%3Ctext x=%2750%27 y=%2768%27 font-size=%2760%27 text-anchor=%27middle%27 fill=%27%23f3c069%27%3ES%3C/text%3E%3C/svg%3E">
<title>{esc(title)} · {esc(UI['site'][lang])}</title>
<meta name="description" content="{esc(description or title)}">
<meta property="og:title" content="{esc(title)} · {esc(UI['site'][lang])}">
<meta property="og:description" content="{esc(description or title)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{esc(UI['site'][lang])}">
<meta property="og:url" content="{SITE_ORIGIN}{self.url(lang, path)}">
{self.og_tags(lang, path)}
{self.structured_data(lang, path, title, description)}
{canonical}{hreflang}
{hints}<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Commissioner:wght@400;600;800&amp;display=swap">
<link rel="stylesheet" href="{BASE}/assets/style.css">{extra}</head>
<body><a class="skip" href="#main">{self.L(lang,"Asosiy mazmunga ötiş","Асосий мазмунга ўтиш","К основному содержанию","Skip to content")}</a>{self.nav(lang, current, path)}
<main class="wrap" id="main">{body}{goup}</main>
<footer><div class="wrap footer-grid">
<div><strong>{esc(UI["site"][lang])}</strong><p class="small">{self.L(lang,"Surxon vohasining tarixi, tabiati, madaniyati va siymolari haqida raqamli ensiklopediya.","Сурхон воҳасининг тарихи, табиати, маданияти ва сиймолари ҳақида рақамли энциклопедия.","Цифровая энциклопедия об истории, природе, культуре и людях Сурханской долины.","A digital encyclopedia of the history, nature, culture and people of the Surkhan Valley.")}</p></div>
{self.footer(lang)}
</div><div class="wrap"><p class="small">© 2026 {esc(UI["site"][lang])}</p></div></footer>
<script src="{BASE}/assets/app.js" defer></script></body></html>"""
        out = DIST / LANG_PREFIX[lang] / path / "index.html"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(doc, encoding="utf-8")
        self.pages.append("/" + LANG_PREFIX[lang] + path)


    def structured_data(self, lang, path, title, description=""):
        """Schema.org JSON-LD from verified record data only; no ratings/reviews."""
        url = SITE_ORIGIN + self.url(lang, path)
        graph = []
        if path == "":
            graph.append({"@type": "WebSite", "name": UI["site"][lang], "url": url,
                          "inLanguage": lang.replace("_", "-"),
                          "potentialAction": {"@type": "SearchAction",
                                              "target": SITE_ORIGIN + self.url(lang, "katalog/") + "?q={query}",
                                              "query-input": "required name=query"}})
        else:
            crumbs = [{"@type": "ListItem", "position": 1, "name": UI["site"][lang],
                       "item": SITE_ORIGIN + self.url(lang)}]
            parts = [x for x in path.split("/") if x]
            parents = {"shaxs": ("katalog/", UI["directory"][lang]),
                       "hudud": ("hududlar/", UI["territories"][lang]),
                       "mahalla": ("hududlar/", UI["territories"][lang]),
                       "soha": ("sohalar/", UI["occupations"][lang]),
                       "hikoyalar": ("hikoyalar/", self.showcase.stories_title(lang)),
                       "yodgorliklar": ("yodgorliklar/", self.L(lang, "Tarixiy yodgorliklar", "Тарихий ёдгорликлар", "Исторические памятники", "Historical Monuments")),
                       "tarixiy-siymolar": ("tarixiy-siymolar/", UI["historical"][lang]),
                       "tarix": ("tarix/", self.history.title(lang))}
            if len(parts) > 1 and parts[0] in parents:
                ppath, pname = parents[parts[0]]
                crumbs.append({"@type": "ListItem", "position": 2, "name": pname,
                               "item": SITE_ORIGIN + self.url(lang, ppath)})
            crumbs.append({"@type": "ListItem", "position": len(crumbs) + 1,
                           "name": title, "item": url})
            graph.append({"@type": "BreadcrumbList", "itemListElement": crumbs})
        for prefix, items in (("shaxs/", self.atlas), ("tarixiy-siymolar/", self.historical)):
            if path.startswith(prefix) and path != prefix:
                slug = path[len(prefix):].strip("/")
                rec = next((x for x in items if x.get("slug") == slug), None)
                if rec:
                    summ = (rec.get("summary") or {}).get(lang) or (to_cyrl((rec.get("summary") or {}).get("uz", "")) if lang == "uz_cyrl" else "")
                    node = {"@type": "Person", "name": name_of(rec, lang), "url": url}
                    if summ: node["description"] = summ[:300]
                    if rec.get("birth_year") and rec["birth_year"] > 0:
                        node["birthDate"] = str(rec["birth_year"])
                    if rec.get("death_year") and rec["death_year"] > 0:
                        node["deathDate"] = str(rec["death_year"])
                    occ = self.omap.get(rec.get("occupation_id"), {}).get("name", {}).get(lang)
                    if occ: node["jobTitle"] = occ
                    graph.append(node)
        if path.startswith("yodgorliklar/") and path != "yodgorliklar/":
            slug = path[len("yodgorliklar/"):].strip("/")
            m = next((x for x in self.monuments if x.get("slug") == slug), None)
            if m:
                node = {"@type": "TouristAttraction", "name": mname(m, lang), "url": url,
                        "description": mfield(m, "description", lang)[:300]}
                if m.get("lat") and m.get("lon"):
                    node["geo"] = {"@type": "GeoCoordinates",
                                   "latitude": m["lat"], "longitude": m["lon"]}
                terr = self.tmap.get(m.get("district_id"), {}).get("name", {}).get(lang)
                if terr:
                    node["address"] = {"@type": "PostalAddress", "addressLocality": terr,
                                       "addressRegion": self.L(lang, "Surxondaryo", "Сурхондарё", "Сурхандарья", "Surkhandarya"), "addressCountry": "UZ"}
                graph.append(node)
        if path in ("yodgorliklar/",):
            items = self.atlas if path == "katalog/" else self.monuments
            prefix = "shaxs/" if path == "katalog/" else "yodgorliklar/"
            graph.append({"@type": "ItemList", "numberOfItems": len(items),
                          "itemListElement": [
                              {"@type": "ListItem", "position": i + 1,
                               "url": SITE_ORIGIN + self.url(lang, prefix + x["slug"] + "/")}
                              for i, x in enumerate(items)]})
        payload = {"@context": "https://schema.org", "@graph": graph}
        return '<script type="application/ld+json">' + json.dumps(payload, ensure_ascii=False).replace("</", "<\\/") + "</script>"

    def og_tags(self, lang, path):
        # Page-specific preview where a verified photo exists; album fallback otherwise.
        rec = None
        for prefix, items in (("shaxs/", self.atlas), ("tarixiy-siymolar/", self.historical), ("yodgorliklar/", self.monuments)):
            if path.startswith(prefix) and path != prefix:
                slug = path[len(prefix):].strip("/")
                rec = next((x for x in items if x.get("slug") == slug), None)
        photo = (rec or {}).get("photo") or {}
        url = photo.get("url") or (BASE + "/assets/photos/" + photo["file"] if photo.get("file") else None)
        if url:
            if url.startswith("/"): url = SITE_ORIGIN + url
            alt = esc((name_of(rec, lang) if "name" in rec else mname(rec, lang)) + " · " + (photo.get("author","")) + " · " + (photo.get("license","")))
            return (f'<meta property="og:image" content="{esc(url)}">\n<meta property="og:image:alt" content="{alt}">\n'
                    f'<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:image" content="{esc(url)}">\n<meta name="twitter:image:alt" content="{alt}">')
        return self.photos.sharing_tags(lang, path, SITE_ORIGIN)

    def img_tag(self, src, photo, cls, alt, widths=(330, 500, 960),
                sizes="(max-width:760px) 45vw, 400px", priority=False, dims=(960, 640)):
        # Widths must be Wikimedia standard thumbnail buckets (60/120/250/330/
        # 500/960/1280): ?width=640 silently serves the 960px file, so a 640w
        # descriptor both lies to the browser and downloads the large image.
        # dims reserve the display box (CSS object-fit crops); no CLS on load.
        srcset = commons_srcset(photo, widths)
        load = 'fetchpriority="high"' if priority else 'loading="lazy"'
        fallback = ""
        if srcset and not src.startswith("http"):
            fallback = f' onerror="this.onerror=null;this.removeAttribute(\'srcset\');this.src=\'{esc(src)}\'"'
        return (f'<img class="{cls}" src="{esc(src)}" width="{dims[0]}" height="{dims[1]}"'
                + (f' srcset="{esc(srcset)}" sizes="{sizes}"' if srcset else "")
                + f' alt="{esc(alt)}" {load} decoding="async"{fallback}>')

    def photo_img(self, p, cls="avatar", lang="uz"):
        ph = p.get("photo")
        if not ph:
            return None
        src = ph.get("url") or (BASE + "/assets/photos/" + ph["file"])
        profiles = {"avatar": ((60, 120), "46px", False, (92, 92)),
                    "avatar big": ((250, 330), "160px", True, (320, 320)),
                    "sc-face": ((330, 500), "(max-width:760px) 45vw, 300px", False, (300, 330)),
                    "story-hero": ((500, 960), "(max-width:760px) 92vw, 420px", True, (960, 640))}
        widths, sizes, priority, dims = profiles.get(
            cls, ((330, 500, 960), "(max-width:760px) 45vw, 360px", False, (960, 640)))
        image = self.img_tag(src, ph, cls + " photo", name_of(p, lang), widths, sizes, priority, dims)
        if cls == "avatar big" and p.get("research_highlight"):
            return f'<a href="{esc(src)}" class="portrait-full">{image}</a>'
        return image

    def photo_credit(self, p, lang):
        ph = p.get("photo")
        if not ph:
            return ""
        kind = (self.L(lang,"Maqbara / yodgorlik surati","Мақбара ёки ёдгорлик сурати","Фото памятника","Memorial photo")
                if ph.get("kind") == "memorial" else self.L(lang,"Surat","Сурат","Фото","Photo"))
        rights = esc(ph.get("license") or "")
        if ph.get("license_url"):
            rights = f'<a href="{esc(ph["license_url"])}">{rights}</a>'
        elif ph.get("license") == "Public domain":
            rights = self.L(lang,"Umumiy mulk","Умумий мулк","Общественное достояние","Public domain")
        return (f'<p class="small centre photo-credit">{kind}: {esc(ph.get("author",""))}, '
                f'{rights}, '
                f'<a href="{esc(ph.get("source_url",""))}">{esc(ph.get("source_name", "Wikimedia Commons"))}</a></p>')

    def person_row(self, lang, p):
        occ = self.omap.get(p.get("occupation_id"), {})
        occ_name = occ.get("name", {}).get(lang, "")
        color = occ.get("color", "#888")
        terr = self.tmap.get(p.get("territory_id"), {})
        terr_name = self.association(lang,p) if p.get("association_type") else terr.get("name", {}).get(lang, "")
        summary = (p.get("summary") or {}).get(lang) or (to_cyrl((p.get("summary") or {}).get("uz","")) if lang=="uz_cyrl" else (p.get("summary") or {}).get("uz", ""))
        contemporaries=[q for q in self.atlas if q['id']!=p['id'] and p.get('birth_year') and q.get('birth_year') and abs(q['birth_year']-p['birth_year'])<=10]
        initials = "".join(w[0] for w in name_of(p, lang).split()[:2]).upper()
        avatar = self.photo_img(p, lang=lang) or f'<span class="avatar" style="--c:{color}" aria-hidden="true">{esc(initials)}</span>'
        return (f'<li class="person" data-search="{esc(normalize(name_of(p, lang) + " " + name_of(p, "uz") + " " + " ".join(p.get("aliases", [])) + " " + terr_name + " " + " ".join(terr.get("aliases", [])) + " " + occ_name))}" '
                f'data-territory="{esc(p.get("territory_id") or "")}" data-occupation="{esc(p.get("occupation_id") or "")}">'
                f'{avatar}'
                f'<span class="p-main"><a href="{self.person_url(lang, p)}">{esc(name_of(p, lang))}</a>'
                f'<span class="p-meta">{esc(years(p))}{" · " if years(p) and occ_name else ""}{esc(occ_name)}'
                f'{" · " + esc(terr_name) if terr_name else ""}</span>'
                f'<span class="p-sum">{esc(summary)}</span></span></li>')

    def map_svg(self, lang, highlight=None, link=True):
        counts = self.counts_by_territory()
        parts = [f'<svg class="map" viewBox="{self.geometry["viewBox"]}" role="group" '
                 f'aria-label="{esc(UI["territories"][lang])}">']
        for t in self.territories:
            d = self.geometry["paths"].get(t["id"], "")
            if not d: continue
            cls = "district" + (" hl" if t["id"] == highlight else "") + (" has" if counts.get(t["id"]) else "")
            n = counts.get(t["id"], 0)
            fill = choropleth_fill(n)
            title = f'{t["name"][lang]} — {n}'
            path = f'<path class="{cls}" fill="{fill}" data-district="{t["id"]}" data-count="{n}" d="{d}"><title>{esc(title)}</title></path>'
            if link:
                parts.append(f'<a href="{self.url(lang, "hudud/" + t["id"] + "/")}" aria-label="{esc(title)}">{path}</a>')
            else:
                parts.append(path)
        parts.append("</svg>")
        return "".join(parts)

    # ---------- pages ----------
    def build(self):
        if DIST.exists(): shutil.rmtree(DIST)
        DIST.mkdir(parents=True)
        shutil.copytree(ASSETS, DIST / "assets")
        for lang in LANGS:
            self.history.build(lang, SITE_ORIGIN)
            self.photos.build(lang)
            self.stats.build(lang)
            self.toponyms.build(lang)
            for group in self.readings:
                group.build(lang)
            self.home(lang); self.map_page(lang); self.territories_index(lang)
            for m in self.mahallas: self.mahalla_page(lang, m)
            for t in self.territories: self.territory_page(lang, t)
            self.directory(lang); self.occupations_index(lang); self.scholars(lang)
            for o in self.occupations: self.occupation_page(lang, o)
            for p in self.atlas: self.person_page(lang, p)
            self.historical_index(lang)
            for p in self.historical: self.historical_page(lang, p)
            self.literature(lang); self.world(lang); self.methodology(lang); self.nominate(lang); self.contribute(lang); self.stories_index(lang); self.monuments_index(lang); self.tourism(lang); self.davrlar(lang); self.raqamlarda(lang); self.routes(lang)
        # public JSON (allowlist only)
        public = [{k: p.get(k) for k in PUBLIC_PERSON_FIELDS} for p in self.people]
        (DIST / "data.json").write_text(json.dumps(
            {"territories": self.territories, "occupations": self.occupations, "people": public},
            ensure_ascii=False, indent=1), encoding="utf-8")
        sm = ['<?xml version="1.0" encoding="UTF-8"?>',
              '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        sm += [f"<url><loc>{SITE_ORIGIN}{BASE}{esc(p)}</loc></url>" for p in sorted(set(self.pages))]
        sm.append("</urlset>")
        (DIST / "sitemap.xml").write_text("\n".join(sm), encoding="utf-8")
        (DIST / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE_ORIGIN}{BASE}/sitemap.xml\n", encoding="utf-8")
        print(f"built {len(set(self.pages))} pages; atlas={len(self.atlas)} historical={len(self.historical)}")

    def totals(self, lang):
        labels = [self.L(lang,"Tarjimai hollar","Таржимаи ҳоллар","Биографии","Biographies"),
                  UI["historical"][lang], UI["territories"][lang]]
        return "".join(f'<a href="{self.url(lang, path)}"><strong>{len(items)}</strong> {esc(label)}</a>'
                       for path, items, label in zip(("katalog/", "tarixiy-siymolar/", "xarita/"),
                                                      (self.atlas, self.historical, self.territories), labels))

    def home(self, lang):
        self.page(lang, "", UI["tagline"][lang], self.showcase.home(lang), current="", description=self.L(lang,
            "Surxondaryo — qadimiy Baqtriya va Toxariston zamini: ğorlar, buddaviy ibodatxonalar, Termiz allomalari va Boysun an'analari. Xarita, surat va tarjimai hollar orqali tanishing.",
            "Сурхон воҳасининг тарихи, маданияти ва табиатини хариталар, суратлар ва таржимаи ҳоллар орқали кашф этинг.",
            "Изучайте историю, культуру и природу Сурханской долины по картам, фотографиям и биографиям её жителей.",
            "Explore the Surkhan Valley’s history, culture and landscapes through maps, photographs and the stories of its people."))


    # ---------- Pantheon-style black-and-white map ----------
    def bw_map(self, lang, highlight=None, mahallas=True, link=True, labels=True):
        counts = self.counts_by_territory()
        vb = self.geometry["viewBox"]
        if highlight:
            ms = [m for m in self.mahallas if m["district_id"] == highlight]
            if ms:
                x0=min(m["bbox"][0] for m in ms); y0=min(m["bbox"][1] for m in ms)
                x1=max(m["bbox"][2] for m in ms); y1=max(m["bbox"][3] for m in ms)
                vb = f"{x0-15:.0f} {y0-15:.0f} {x1-x0+30:.0f} {y1-y0+30:.0f}"
        else:
            x, y, w, h = map(float, vb.split())
            vb = f"{x:g} {y:g} {w:g} {h+24:g}"
        label = self.L(lang,"Surxondaryo xaritasi","Сурхондарё харитаси","Карта Сурхандарьи","Map of Surkhandarya")
        parts = [f'<svg class="bwmap" viewBox="{vb}" role="group" '
                 f'aria-label="{label}">']
        for t in self.territories:
            if highlight and t["id"] != highlight: continue
            d = self.geometry["paths"].get(t["id"], "")
            if not d: continue
            n = counts.get(t["id"], 0)
            fill = choropleth_fill(n)
            cls = "bw-district" + (" hl" if t["id"] == highlight else "") + (" has" if n else "")
            title = f'{t["name"][lang]} — {counts.get(t["id"], 0)}'
            path = f'<path class="{cls}" fill="{fill}" data-district="{t["id"]}" data-count="{n}" d="{d}"><title>{esc(title)}</title></path>'
            if link:
                parts.append(f'<a href="{self.url(lang, "hudud/" + t["id"] + "/")}" aria-label="{esc(title)}">{path}</a>')
            else:
                parts.append(path)
        if mahallas:
            parts.append('<g class="mahalla-layer">')
            for m in self.mahallas:
                parts.append(f'<a href="{self.url(lang, "mahalla/" + m["id"] + "/")}" aria-label="{esc(self.mahalla_title(lang, m["name"]))}">'
                             f'<path class="mahalla" d="{m["path"]}"><title>{esc(self.mahalla_title(lang, m["name"]))}</title></path></a>')
            parts.append('</g>')
        if labels:
            for t in self.territories:
                ms = [m for m in self.mahallas if m["district_id"] == t["id"]]
                if not ms: continue
                cx = sum((m["bbox"][0] + m["bbox"][2]) / 2 for m in ms) / len(ms)
                cy = sum((m["bbox"][1] + m["bbox"][3]) / 2 for m in ms) / len(ms)
                dy = -10 if t["id"] == "termiz-tumani" else (16 if t["id"] == "termiz-shahri" else 0)
                short = t["name"][lang] if t["id"]=="termiz-shahri" else t["name"][lang].split()[0]
                dark = counts.get(t["id"], 0) >= 15
                parts.append(f'<text class="bw-label{" light" if dark else ""}" x="{cx:.0f}" y="{cy+dy:.0f}">{esc(short)}</text>')
                parts.append(f'<text class="bw-count{" light" if dark else ""}" x="{cx:.0f}" y="{cy+dy+15:.0f}">{counts.get(t["id"], 0)}</text>')
        parts.append("</svg>")
        return "".join(parts)

    def map_page(self, lang):
        counts = self.counts_by_territory()
        L = {"uz": ("Surxondaryo xaritasi", "hudud", "Mahalla çegaralarini körsatiş", "E'lon qilingan tarjimai hollar soni", "Barça siymolarni köriş"),
             "uz_cyrl": ("Сурхондарё харитаси", "ҳудуд", "Маҳалла чегараларини кўрсатиш", "Эълон қилинган таржимайи ҳоллар сони", "Барча сиймоларни кўриш"),
             "ru": ("Карта Сурхандарьи", "территорий", "Показать границы махаллей", "Число опубликованных биографий", "Смотреть всех"),
             "en": ("Map of Surkhandarya", "administrative areas", "Show mahalla boundaries", "Number of published biographies", "View all personalities")}[lang]
        rows = "".join(
            f'<li><button type="button" class="dist-btn" data-district="{t["id"]}">{esc(t["name"][lang])}'
            f'<span class="count">{counts.get(t["id"], 0)}</span></button></li>'
            for t in sorted(self.territories, key=lambda t: -counts.get(t["id"], 0)))
        legend = "".join(f'<span class="lg"><i style="background:{c}"></i>{lab}</span>'
                         for _bound, c, lab in CHOROPLETH)
        import json as _json
        panel_data = {}
        for t in self.territories:
            people = [p for p in self.atlas if p.get("territory_id") == t["id"]]
            occ_counts = {}
            for p in people:
                o = self.omap.get(p.get("occupation_id"), {}).get("name", {}).get(lang, "")
                if o: occ_counts[o] = occ_counts.get(o, 0) + 1
            panel_data[t["id"]] = {
                "name": t["name"][lang], "count": len(people),
                "total": self.L(lang, "Tarjimai hollar", "Таржимаи ҳоллар", "Биографии", "Biographies"),
                "preview": self.L(lang,"Körsatildi","Кўрсатилди","Показано","Showing"),
                "url": self.url(lang, "hudud/" + t["id"] + "/"),
                "occ": sorted(occ_counts.items(), key=lambda x: -x[1]),
                "people": [{"name": name_of(p, lang), "url": self.person_url(lang, p),
                            "meta": years(p)} for p in people[:6]]}
        body = f"""
<h1 class="centre">{L[0]}</h1>
<div class="map-layout">
 <aside class="map-left"><ul class="terr-list">{rows}</ul>
 <p><label><input type="checkbox" id="toggle-mahalla"> {L[2]}</label></p></aside>
 <section class="map-centre">{self.bw_map(lang)}
 <p class="centre small">{len(self.territories)} {L[1]} · {len(self.mahallas)} mahalla</p><p class="legend"><strong>{L[3]}:</strong> {legend}</p></section>
 <aside class="map-right" id="district-panel" aria-live="polite"></aside>
</div>
<script>window.DISTRICT_DATA={_json.dumps(panel_data, ensure_ascii=False)};window.VIEW_ALL="{L[4]}";</script>
<p class="small centre">{self.L(lang,"Tuman çegaralari","Туман чегаралари","Границы районов","District boundaries")}: OpenStreetMap (ODbL) + HDX COD-AB (CC BY-IGO) ·
{self.L(lang,"Mahalla çegaralari","Маҳалла чегаралари","Границы махаллей","Mahalla boundaries")}: pdlpad/SOATO (CC BY 4.0).
{self.L(lang,"Ranglar baza qamrovini bildiradi, hudud salohiyatini emas.","Ранглар маълумотлар қамровини кўрсатади.","Цвет отражает количество опубликованных биографий.","Shading reflects the number of published biographies.")}</p>"""
        self.page(lang, "xarita/", L[0], body)

    def info_cards(self, lang, tid):
        # Owner decision 2026-12-27: district population only.
        rec = self.territory_info.get(tid, {}).get("socio", {}).get("population")
        if not rec:
            return ""
        label = self.L(lang, "Aholi", "Аҳоли", "Население", "Population")
        unit = self.L(lang, "kişi", "киши", "человек", "people")
        area = self.tmap.get(tid, {}).get("area_km2")
        area_label = self.L(lang, "Hududi", "Ҳудуди", "Площадь", "Area")
        area_html = f' · {area_label}: <strong>{area:,.0f} km²</strong>'.replace(",", " ") if area else ""
        return (f'<p class="centre lede">{label}: <strong>{rec["value"]:,.0f}</strong> {unit} · {esc(rec.get("year",""))}{area_html}</p>'
                .replace(",", " "))

    def mahalla_title(self, lang, name):
        return self.L(lang, f"{name} mahallasi", f"{name} маҳалласи", f"Махалля {name}", f"{name} mahalla")

    def mahalla_page(self, lang, m):
        t = self.tmap[m["district_id"]]
        # locator: own district outline (cropped), this mahalla filled black
        sibs = [x for x in self.mahallas if x["district_id"] == t["id"]]
        x0, y0, x1, y1 = m["bbox"]
        pad = max(6, (x1-x0)*0.25)
        vb = f"{x0-pad:.0f} {y0-pad:.0f} {x1-x0+2*pad:.0f} {y1-y0+2*pad:.0f}"
        parts = [f'<svg class="bwmap locator" viewBox="{vb}" role="group" aria-label="{esc(m["name"])}">']
        for x in sibs:
            parts.append(f'<a href="{self.url(lang, "mahalla/" + x["id"] + "/")}"><path class="mahalla" d="{x["path"]}"><title>{esc(self.mahalla_title(lang, x["name"]))}</title></path></a>')
        d = self.geometry["paths"].get(t["id"], "")
        if d: parts.append(f'<path class="bw-district" fill="none" stroke="#164E43" stroke-width="3" d="{d}"></path>')
        parts.append(f'<path class="mahalla hl" d="{m["path"]}"></path></svg>')
        title = self.mahalla_title(lang, m["name"])
        lang_code = {"uz": "uz", "uz_cyrl": "uzc", "ru": "ru", "en": "en"}[lang]
        body = f"""
<p class="crumb"><a href="{self.url(lang, 'hudud/' + t['id'] + '/')}">{esc(t['name'][lang])}</a> / {esc(m['name'])}</p>
<h1 class="centre">{esc(title)}</h1>
<p class="centre lede">{esc(t['name'][lang])}, {self.L(lang,"Surxondaryo","Сурхондарё","Сурхандарья","Surkhandarya")}</p>
<p class="centre">{self.L(lang,"Aholi","Аҳоли","Население","Population")}: {f"{m['population_2026']:,}".replace(',',' ') if m.get('population_2026') else '—'} (2026) · {self.L(lang,"Hududi","Ҳудуди","Площадь","Area")}: {m.get('area_km2','—')} km²</p>
<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<div id="mahalla-map" class="district-map" style="height:560px"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>(function(){{var map=L.map('mahalla-map');
var topo=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{{z}}/{{y}}/{{x}}',{{attribution:'Esri'}});
var sat=L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{{z}}/{{y}}/{{x}}',{{attribution:'Esri'}});
sat.addTo(map);
fetch('{BASE}/assets/geo/{t["soato"]}.json').then(function(r){{return r.json()}}).then(function(g){{
var layer=L.geoJSON(g,{{style:function(f){{return f.properties.id=='{m["id"]}'?{{color:'#164E43',weight:1.5,fillColor:'#2E7D64',fillOpacity:.35}}:{{color:'#888',weight:.7,fillOpacity:.05}}}}}}).addTo(map);
layer.eachLayer(function(l){{if(l.feature.properties.id=='{m["id"]}')map.fitBounds(l.getBounds());}});
}});}})();</script>
<p class="centre">{self.L(lang,"Mahalla çegarasi rasmiy kadastr emas.","Маҳалла чегараси расмий кадастр эмас.","Граница махалли не является официальной кадастровой границей.","The mahalla boundary is indicative only.")} · pdlpad/SOATO (CC BY 4.0)</p>
<p class="centre"><a href="https://ochiq-mahalla.fly.dev/mahalla/{esc(m['id'])}?lang={lang_code}">{self.L(lang,"Ochiq Mahallada batafsil","Очиқ Маҳаллада батафсил","Подробнее в Ochiq Mahalla","Explore on Ochiq Mahalla")} →</a></p>
"""
        self.page(lang, f"mahalla/{m['id']}/", title + " · " + t["name"][lang], body, current="xarita/")

    def territories_index(self, lang):
        counts = self.counts_by_territory()
        cards = "".join(
            f'<li class="card"><a href="{self.url(lang, "hudud/" + t["id"] + "/")}">{esc(t["name"][lang])}</a>'
            f'<span>{counts.get(t["id"], 0)} / {len(self.atlas)}</span></li>' for t in self.territories)
        body = f'<h1 class="centre">{esc(UI["territories"][lang])}</h1>{self.map_svg(lang)}<ul class="cards">{cards}</ul>'
        self.page(lang, "hududlar/", UI["territories"][lang], body)

    def territory_page(self, lang, t):
        name = t["name"][lang]
        body = self.showcase.district(lang, t, esc(UI["born_here"][lang]), esc(UI["none_yet"][lang]))
        self.page(lang, f"hudud/{t['id']}/", name, body, current="hududlar/")

    def directory(self, lang):
        terr_opts = "".join(f'<option value="{t["id"]}">{esc(t["name"][lang])}</option>' for t in self.territories)
        occ_opts = "".join(f'<option value="{o["id"]}">{esc(o["name"][lang])}</option>' for o in self.occupations)
        rows = "".join(self.person_row(lang, p) for p in sorted(self.atlas, key=lambda p: name_of(p, lang)))
        rows += "".join(self.person_row(lang, p) for p in sorted(self.historical, key=lambda p: name_of(p, lang)))
        rows += "".join(
            f'<li class="person" data-search="{esc(normalize(mname(m,lang) + " " + m.get("name_uz","") + " " + m.get("name_ru","")))}" data-territory="{esc(m.get("district_id") or "")}" data-occupation="">'
            f'<span class="avatar" style="--c:#164E43">Y</span><span class="p-main">'
            f'<a href="{self.url(lang, "yodgorliklar/" + m["slug"] + "/")}">{esc(mname(m,lang))}</a>'
            f'<span class="p-meta">{esc(mfield(m,"era",lang))}</span></span></li>' for m in self.monuments)
        rows += "".join(
            f'<li class="person" data-search="{esc(normalize(t["name"]["uz"] + " " + t["name"].get("ru","") + " " + t["name"].get("en","")))}" data-territory="{t["id"]}" data-occupation="">'
            f'<span class="avatar" style="--c:#B08D57">H</span><span class="p-main">'
            f'<a href="{self.url(lang, "hudud/" + t["id"] + "/")}">{esc(t["name"][lang])}</a></span></li>' for t in self.territories)
        body = f"""
<h1 class="centre">{esc(UI['directory'][lang])}</h1>
<div class="chips">{self.scholars_link(lang)}{self.research_link(lang)}</div>
<form class="filters" id="directory-filters">
<label>{esc(UI['search'][lang])}<input type="search" id="q" autocomplete="off"></label>
<label>{esc(UI['territories'][lang])}<select id="f-territory"><option value="">{esc(UI['all_territories'][lang])}</option>{terr_opts}</select></label>
<label>{esc(UI['occupations'][lang])}<select id="f-occupation"><option value="">—</option>{occ_opts}</select></label>
<button type="button" id="f-clear">{esc(UI['clear'][lang])}</button>
</form>
<div class="totals">{self.totals(lang)}</div>
<p class="centre" id="result-count" aria-live="polite"></p>
<ul class="people" id="directory-list">{rows}</ul>
<p class="empty centre" id="no-results" hidden>{esc(UI['none_yet'][lang])}</p>"""
        self.page(lang, "katalog/", UI["directory"][lang], body)

    scholars_path = "soha/fan/surxondaryo-olimlari/"

    def scholars_title(self, lang):
        return self.L(lang, "Surxondaryo olimlari", "Сурхондарё олимлари",
                      "Учёные Сурхандарьи", "Scholars of Surkhandarya")

    def scholars_link(self, lang, slug=None):
        anchor = ""
        if slug:
            if slug not in self.scholar_pages:
                return ""
            anchor = "#pdf-" + str(self.scholar_pages[slug])
        url = self.url(lang, self.scholars_path) + anchor
        return f'<a class="chip" href="{url}">{self.scholars_title(lang)} · 1990 →</a>'

    def scholars(self, lang):
        def L(*args):
            return self.L(lang, *args)

        title = self.scholars_title(lang)
        pdf = esc(self.book["source"])
        profiles = {p["slug"]: p for p in self.atlas}
        context = {
            27: L("Manbalarda sana farq qiladi", "Манбаларда сана фарқ қилади",
                  "Источники расходятся в дате", "Sources disagree on the date"),
            103: L("Tarix · Muzrobod", "Тарих · Музробод", "История · Музробод", "History · Muzrobod"),
            104: L("Iqtisodiyot · Şerobod", "Иқтисодиёт · Шеробод", "Экономика · Шерабад", "Economics · Sherobod"),
        }
        rows = []
        for entry in self.book["entries"]:
            page = entry["page"]
            name, alt = entry["name"], entry["latin"]
            if lang in ("uz", "en"):
                name, alt = alt, name
            year = entry["year"]
            person = profiles.get(entry.get("profile"))
            search = [name, alt, entry["latin"].replace("yev", "ev"), str(year), str(page)]
            if person:
                search.extend(person["name"].values())
                search.extend(person.get("aliases", []))
                if lang in ("en", "ru"):
                    name = name_of(person, lang)
                heading = f'<a href="{self.person_url(lang, person)}">{esc(name)} →</a>'
                target = f' id="pdf-{page}"'
            else:
                heading = f'<strong>{esc(name)}</strong>'
                target = ""
            detail = context.get(page, "")
            if detail:
                search.append(detail)
                detail = f'<span class="book-detail">{esc(detail)}</span>'
            rows.append(f'<li{target} class="person" data-search="{esc(" ".join(search))}" '
                        f'data-occupation="{"linked" if person else "scan"}">'
                        f'<span class="p-main">{heading}<span class="p-meta">{esc(alt)} · {year}</span>{detail}</span>'
                        f'<a class="book-page" aria-label="{esc(name)} · PDF {page}" href="{pdf}#page={page}">PDF {page} ↗</a></li>')
        intro = L(
            "1938-yilda tuğilgan ikki Çori Jumayevdan biri yoşlar tarixini, ikkinçisi qişloq xöjaligi mahsulotlarining xarid narxlarini örgangan.",
            "1938 йилда туғилган икки Чори Жумаевдан бири ёшлар тарихини, иккинчиси қишлоқ хўжалиги маҳсулотларининг харид нархларини ўрганган.",
            "В книге два Чори Жумаева, оба родились в 1938 году. Один изучал историю молодёжи, другой исследовал закупочные цены на сельхозпродукцию.",
            "Two scholars named Chori Jumayev were born in 1938. One studied the history of youth movements. The other studied the prices paid to farmers.")
        note = L(
            "Tuğilgan yillar kitobdan olindi. Ayrim olimlar boşqa yurtda tuğilib, vohada işlagan. Skan nusxada ba’zi betlar tuşib qolgan. Havolalar PDF sahifalariga olib boradi.",
            "Туғилган йиллар китобдан олинди. Айрим олимлар бошқа юртда туғилиб, воҳада ишлаган. Скан нусхада баъзи бетлар тушиб қолган. Ҳаволалар PDF саҳифаларига олиб боради.",
            "Годы рождения приведены по книге. Некоторые учёные родились в других краях и работали в области. В скане есть пропуски. Номера в ссылках относятся к страницам PDF.",
            "Birth years follow the book. Some scholars worked in the region and were born elsewhere. There are gaps in the scan. Links use PDF page numbers.")
        query = L("Ism, familiya yoki yil", "Исм, фамилия ёки йил", "Имя, фамилия или год", "Name or year")
        linked = L("Tarjimai holi bor", "Таржимаи ҳоли бор", "С биографией на сайте", "With site profiles")
        scan = L("Faqat kitobda", "Фақат китобда", "Только в книге", "Book only")
        total = L("Barça qaydlar", "Барча қайдлар", "Все записи", "All entries")
        count = len(self.scholar_pages)
        body = f"""
<h1 class="centre">{title}</h1>
<p class="centre small"><a href="{pdf}#page=1">Б. Қодиров · Сурхондарё олимлари · Тошкент · Меҳнат · 1990 ↗</a></p>
<div class="book-intro"><p class="lede">{intro} <a href="?q=Chori+Jumayev+1938">PDF 103–104 →</a></p>
<p class="small">{note}</p></div>
<div class="filters">
<label>{query}<input id="q" type="search" autocomplete="off"></label>
<label>{L("Körsatiş", "Кўрсатиш", "Показать", "Show")}<select id="f-occupation">
<option value="">{total} ({len(rows)})</option>
<option value="linked">{linked} ({count})</option>
<option value="scan">{scan} ({len(rows)-count})</option></select></label>
<button type="button" id="f-clear">{esc(UI['clear'][lang])}</button></div>
<p class="centre" id="result-count" aria-live="polite"></p>
<ol class="people book-entries" id="directory-list">{"".join(rows)}</ol>
<p class="empty centre" id="no-results" hidden>{esc(UI['none_yet'][lang])}</p>"""
        self.page(lang, self.scholars_path, title, body, current="sohalar/", description=intro)

    def occupations_index(self, lang):
        counts = Counter(p.get("occupation_id") for p in self.people)
        cards = "".join(
            f'<li class="card"><a href="{self.url(lang, "soha/" + o["id"] + "/")}">{esc(o["name"][lang])}</a>'
            f'<span>{counts.get(o["id"], 0)}</span></li>' for o in self.occupations)
        self.page(lang, "sohalar/", UI["occupations"][lang],
                  f'<h1 class="centre">{esc(UI["occupations"][lang])}</h1><p class="centre">{self.scholars_link(lang)}</p><ul class="cards">{cards}</ul>')

    def research_title(self, lang):
        return self.L(lang, "Mustaqillik davridagi tadqiqotlar", "Мустақиллик давридаги тадқиқотлар",
                      "Исследования в годы независимости", "Research since independence")

    def research_link(self, lang):
        return (f'<a class="chip" href="{self.url(lang, "soha/fan/")}#tadqiqotlar">'
                f'{self.research_title(lang)} →</a>')

    def research_section(self, lang, people):
        featured = [p for p in people if p.get("research_highlight")]
        if not featured:
            return ""
        cards = []
        for person in sorted(featured, key=lambda p: -p["research_highlight"]["year"]):
            item = person["research_highlight"]
            cards.append(f'<li><a href="{self.person_url(lang, person)}">'
                         f'<span class="p-meta">{item["year"]} · {esc(name_of(person, lang))}</span>'
                         f'<strong>{esc(item["question"][lang])}</strong></a>'
                         f'{self.portrait_link(lang, person, compact=True)}</li>')
        more = ""
        if len(cards) > 8:
            label = self.L(lang, "Boşqa tadqiqotlar", "Бошқа тадқиқотлар", "Другие исследования", "More research")
            more = (f'<details class="more-research"><summary>{label} ({len(cards) - 8})</summary>'
                    f'<ul class="cards research-cards">{"".join(cards[8:])}</ul></details>')
        all_label = self.L(lang, "Töliq röyxat", "Тўлиқ рўйхат", "Весь список", "Full list")
        return (f'<section id="tadqiqotlar" aria-labelledby="research-title">'
                f'<h2 class="centre" id="research-title">{self.research_title(lang)}</h2>'
                f'<p class="centre"><a href="#royxat">{all_label} ↓</a></p>'
                f'<ul class="cards research-cards">{"".join(cards[:8])}</ul>{more}</section>'
                f'<h2 id="royxat" class="centre">{all_label}</h2>')


    def occupation_page(self, lang, o):
        people = [p for p in self.people if p.get("occupation_id") == o["id"]]
        by_terr = Counter(p.get("territory_id") for p in people if p.get("territory_id"))
        dist = "".join(
            f'<li><a href="{self.url(lang, "hudud/" + tid + "/")}">{esc(self.tmap[tid]["name"][lang])}</a> · {n}</li>'
            for tid, n in by_terr.most_common())
        rows = "".join(self.person_row(lang, p) for p in sorted(people, key=lambda p: name_of(p, lang)))
        body = f"""
<h1 class="centre">{esc(o['name'][lang])}</h1>
{f'<p class="centre">{self.scholars_link(lang)}</p>' if o["id"] == "fan" else ""}
{self.research_section(lang, self.atlas) if o["id"] == "fan" else ""}
<p class="centre lede">{len(people)} / {len(self.people)}</p>
<ul class="people">{rows or f'<li class="empty">{esc(UI["none_yet"][lang])}</li>'}</ul>
<h2 class="centre">{esc(UI['territories'][lang])}</h2><ul class="plain centre">{dist}</ul>"""
        self.page(lang, f"soha/{o['id']}/", o["name"][lang], body, current="sohalar/")

    def association(self, lang, p):
        kind = p.get("association_type", "")
        return {
            "Tuğilgan joyi tasdiqlangan": self.L(lang, kind, "Туғилган жойи тасдиқланган", "Место рождения подтверждено", "Confirmed birthplace"),
            "Tuğilgan joyi ehtimoliy": self.L(lang, kind, "Эҳтимолий туғилган жойи", "Предполагаемое место рождения", "Probable birthplace"),
            "Yaşagan / faoliyat yuritgan": self.L(lang, kind, "Яшаган ёки фаолият юритган", "Жизнь или деятельность", "Lived or worked here"),
            "Dafn etilgan / maqbarasi": self.L(lang, kind, "Дафн этилган ёки мақбараси бор", "Захоронение или мавзолей", "Burial site or mausoleum"),
        }.get(kind, kind)

    def original(self, lang, body, source_lang):
        label = self.L(lang, "Asl matn", "Асл матн", "Оригинал", "Original text")
        # The source language is named in the page language, not its own.
        language = {"uz": self.L(lang, "Özbekça", "Ўзбекча", "узбекский", "Uzbek"),
                    "en": self.L(lang, "Inglizça", "Инглизча", "английский", "English"),
                    }.get(source_lang, "")
        return (f'<details class="original-note"><summary>{label} · {language}</summary>'
                f'<div lang="{source_lang}">{body}</div></details>')

    def birthplace(self, lang, p):
        text = p.get("birthplace_wording", "")
        if lang == "uz":
            return esc(text)
        translated = p.get("birthplace_translations", {}).get(lang)
        if translated:
            return esc(translated) + self.original(lang, esc(text), "uz")
        if lang == "uz_cyrl":
            return esc(to_cyrl(text))
        label = self.L(lang, "Manbadagi matn", "Манбадаги матн", "Сведения из источника", "Birthplace evidence")
        return f'<details class="original-note"><summary>{label}</summary>{esc(text)}</details>'

    def achievement_section(self, lang, p):
        primary = p.get("achievement_language", "en" if p.get("collection") == "historical" else "uz")
        translated, pending = [], []
        for text in p.get("achievements", []):
            value = text if lang == primary else self.translations.get(text, {}).get(lang)
            if lang == "uz_cyrl" and not value:
                uz = text if primary == "uz" else self.translations.get(text, {}).get("uz")
                value = to_cyrl(uz) if uz else None
            (translated if value else pending).append(f'<li>{esc(value or text)}</li>')
        if not translated and not pending:
            return ""
        result = f'<h2 class="centre">{esc(UI["achievements"][lang])}</h2>'
        if translated:
            result += '<ul>' + "".join(translated) + '</ul>'
        if pending:
            result += self.original(lang, '<ul>' + "".join(pending) + '</ul>', primary)
        return result

    def sources_html(self, lang, p):
        from urllib.parse import urlsplit
        sources = {s["url"]:s for s in p.get("sources", []) if s.get("url")}
        if not sources:
            return ""
        labels = {
            "Tuğilgan joy manbasi": self.L(lang,"Tuğilgan joy manbasi","Туғилган жой ҳақидаги манба","Место рождения","Birthplace"),
            "Yutuq manbasi": self.L(lang,"Yutuq manbasi","Ютуқлар ҳақидаги манба","Достижения","Achievements"),
            "Qöşimça manba": self.L(lang,"Qöşimça manba","Қўшимча манба","Дополнительный источник","Further reading"),
        }
        scopes = {
            "profile": self.L(lang,"Tarjimai hol","Таржимаи ҳол","Биографическая справка","Biographical reference"),
            "publication": self.L(lang,"Naşr","Нашр","Публикация","Publication record"),
            "sport": self.L(lang,"Sport faoliyati","Спорт фаолияти","Спортивная карьера","Sporting record"),
            "role": self.L(lang,"Faoliyati yoki mukofoti","Фаолияти ёки мукофоти","Работа или награда","Role or award"),
        }
        items = []
        for url, src in sources.items():
            domain = urlsplit(url).hostname or url
            title = src.get("title") or domain
            if title in labels:
                title = labels[title] + " · " + domain
            if src.get("scope") in scopes:
                title = scopes[src["scope"]] + " · " + title
            note = esc(src.get("bibliography", ""))
            if note:
                note = '<br><small>' + self.L(lang,"Manbada keltirilgan","Манбада келтирилган","В источнике упоминается","Cited by this source") + ": " + note + "</small>"
            if src.get("unavailable_on"):
                label = self.L(lang,"Havola oçilmadi","Ҳавола очилмади","Ссылка была недоступна","Link unavailable when checked")
                items.append(f'<li>{esc(title)} · {esc(domain)} <small>({label}, {esc(src["unavailable_on"])})</small>{note}</li>')
            else:
                items.append(f'<li><a href="{esc(url)}" rel="noopener">{esc(title)}</a>{note}</li>')
        caution = ""
        active = [url for url, s in sources.items() if not s.get("unavailable_on")]
        if active and all((urlsplit(url).hostname or "").endswith(".wikipedia.org") for url in active):
            caution = self.L(lang,
                "Hozirça faqat Vikipediyaga havola bor. Tafsilotlar mustaqil manba bilan hali tasdiqlanmagan.",
                "Ҳозирча фақат Википедияга ҳавола бор. Тафсилотлар мустақил манба билан ҳали тасдиқланмаган.",
                "Пока есть ссылки только на Википедию. Сведения ещё требуют независимого подтверждения.",
                "Only Wikipedia is linked so far. The details still need independent confirmation.")
        elif len(active) == 1:
            caution = self.L(lang,"Hozirça bitta manba keltirilgan. Ayrim tafsilotlar qöşimça tasdiq talab qilişi mumkin.",
                "Ҳозирча битта манба келтирилган. Айрим тафсилотлар қўшимча тасдиқ талаб қилиши мумкин.",
                "Пока указан один источник. Отдельные сведения могут требовать дополнительного подтверждения.",
                "This entry has one active reference. Some details may need independent confirmation.")
        elif len(active_source_publishers(p)) == 1:
            caution = self.L(lang,"Hozirça manbalarning barchasi bitta naşriyotga tegishli. Ayrim tafsilotlar mustaqil manba bilan tasdiqlanişi kerak.",
                "Ҳозирча манбаларнинг барчаси битта нашриётга тегишли. Айрим тафсилотлар мустақил манба билан тасдиқланиши керак.",
                "Пока все ссылки ведут к одному издателю. Отдельные сведения ещё нужно подтвердить по независимому источнику.",
                "All references currently come from one publisher. Some details still need confirmation from an independent source.")
        notice = f'<p class="source-note">{caution}</p>' if caution else ""
        if p.get("evidence_note"):
            notice += f'<p class="source-note">{esc(p["evidence_note"][lang])}</p>'
        return f'<h2 class="centre">{esc(UI["sources"][lang])}</h2>{notice}<ul class="sources">{"".join(items)}</ul>'

    def portrait_link(self, lang, p, compact=False):
        external = p.get("portrait_link")
        photo = p.get("photo")
        if not external and not photo:
            return ""
        name = name_of(p, lang)
        label = self.L(lang, "Suratni köriş", "Суратни кўриш", "Открыть фото", "View portrait")
        url = external["url"] if external else photo.get("url") or BASE + "/assets/photos/" + photo["file"]
        if ".pdf#page=" in url.lower():
            label += " · PDF " + url.split("#page=")[1]
        icon = ('<svg aria-hidden="true" width="17" height="17" viewBox="0 0 24 24" fill="none" '
                'stroke="currentColor" stroke-width="1.7"><rect x="3" y="3" width="18" height="18" rx="4"/>'
                '<circle cx="12" cy="10" r="3"/><path d="M6 20a6 6 0 0 1 12 0"/></svg>')
        link = (f'<a class="portrait-link" href="{esc(url)}" aria-label="{esc(label)} · {esc(name)}" '
                f'target="_blank" rel="noopener noreferrer">{icon}{esc(label)} ↗</a>')
        if compact:
            return link
        credit = esc(external["credit"])
        if external["source_url"] != url:
            credit = f'<a href="{esc(external["source_url"])}" rel="noopener">{credit}</a>'
        return f'<div class="portrait-ref">{link}<div class="small">{credit}</div></div>'


    def photo_link(self, lang, p):
        if p.get("portrait_link"):
            return self.portrait_link(lang, p)
        if p.get("photo"):
            return ""
        src = next((x for x in p.get("sources", []) if x.get("url") and not x.get("unavailable_on")), None)
        if not src or src["url"].startswith(self.book["source"]):
            return ""
        label = self.L(lang, "Suratini manbada köriş", "Суръатини манбада кўриш",
                       "Смотреть фото в источнике", "View photo at source")
        return (f'<p class="centre small"><a href="{esc(src["url"])}" rel="noopener" '
                f'target="_blank">{label} ↗</a></p>')

    def person_page(self, lang, p):
        related_research = self.scholars_link(lang, p["slug"])
        if p.get("research_highlight"):
            related_research += self.research_link(lang)
        if related_research:
            related_research = f'<div class="chips">{related_research}</div>'
        occ = self.omap.get(p.get("occupation_id"), {})
        terr = self.tmap.get(p.get("territory_id"), {})
        summary = (p.get("summary") or {}).get(lang) or (to_cyrl((p.get("summary") or {}).get("uz","")) if lang=="uz_cyrl" else (p.get("summary") or {}).get("uz", ""))
        fallback = f'<p class="small centre">{esc(UI["fallback"][lang])}</p>' if lang not in ("uz","uz_cyrl") and not (p.get("summary") or {}).get(lang) else ""
        ach = self.achievement_section(lang, p)
        tl = "".join(f'<li><strong>{esc(e.get("year", ""))}</strong> {esc(e.get("text", ""))}</li>'
                     for e in p.get("timeline", []))
        works = "".join(f"<li>{esc(w if isinstance(w, str) else w.get('title', ''))}</li>" for w in works_for(p, lang))
        same_place = [q for q in self.atlas if q["id"] != p["id"] and q.get("territory_id") == p.get("territory_id")]
        same_field = [q for q in self.atlas if q["id"] != p["id"] and q.get("occupation_id") == p.get("occupation_id")]
        contemporaries=[q for q in self.atlas if q['id']!=p['id'] and p.get('birth_year') and q.get('birth_year') and abs(q['birth_year']-p['birth_year'])<=10]
        initials = "".join(w[0] for w in name_of(p, lang).split()[:2]).upper()
        body = f"""
<p class="centre eyebrow">{esc(occ.get('name', {}).get(lang, ''))}</p>
<h1 class="centre">{esc(name_of(p, lang))}</h1>
<p class="centre lede">{esc(years(p))}</p>
<div class="profile-grid">
 <aside>{self.photo_img(p, 'avatar big', lang) or ''}{self.photo_credit(p, lang)}{self.photo_link(lang, p)}
 <dl>
  <dt>{esc(UI['birthplace'][lang])}</dt>
  <dd>{f'<a href="{self.url(lang, "hudud/" + terr["id"] + "/")}">{esc(terr["name"][lang])}</a>' if terr else self.L(lang,"Surxondaryo viloyati","Сурхондарё вилояти","Сурхандарьинская область","Surkhandarya Region")}
  <div class="small">{self.birthplace(lang,p)}</div></dd>
  <dt>{esc(UI['occupations'][lang])}</dt>
  <dd>{f'<a href="{self.url(lang, "soha/" + occ["id"] + "/")}">{esc(occ["name"][lang])}</a>' if occ else '—'}</dd>
 </dl></aside>
 <section>{fallback}<p class="intro">{esc(summary)}</p>
 {ach}
 {f'<h2 class="centre">{esc(UI["life"][lang])}</h2><ul class="timeline">{tl}</ul>' if tl else ''}
 {f'<h2 class="centre">{esc(UI["works"][lang])}</h2><ul>{works}</ul>' if works else ''}
 {self.women.related(lang, "people", p["slug"])}
 {self.showcase.person_video_block(lang, p["slug"])}
 {self.sources_html(lang, p)}
 {related_research}
 <p class="share"><a href="https://t.me/share/url?url=" onclick="this.href+=encodeURIComponent(location.href)" target="_blank" rel="noopener">Telegram</a>
 <button type="button" onclick="navigator.clipboard&&navigator.clipboard.writeText(location.href)">{self.L(lang,"Havolani nusxalaş","Ҳаволани нусхалаш","Скопировать ссылку","Copy link")}</button></p>
 </section>
</div>
{f'<h2 class="centre">{esc(UI["same_place"][lang])}</h2><ul class="people">' + "".join(self.person_row(lang, q) for q in same_place[:6]) + '</ul>' if same_place else ''}
{f'<h2 class="centre">{esc(UI["same_field"][lang])}</h2><ul class="people">' + "".join(self.person_row(lang, q) for q in same_field[:6]) + '</ul>' if same_field else ''}
{f'<h2 class="centre">{self.L(lang,"Zamondoşlari","Замондошлари","Современники","Contemporaries")}</h2><ul class="people">' + "".join(self.person_row(lang, q) for q in contemporaries[:6]) + '</ul>' if contemporaries else ''}"""
        self.page(lang, f"shaxs/{p['slug']}/", name_of(p, lang), body, current="katalog/",
                  description=summary[:160])

    # ---------- M07.1 historical ----------
    def historical_index(self, lang):
        people = sorted(self.historical, key=lambda p: p.get("birth_year") or ((p.get("death_year") or 9999) - 60))
        # timeline by century
        by_century = defaultdict(list)
        for p in people:
            y = p.get("birth_year") or p.get("death_year")
            if y: by_century[(y - 1) // 100 + 1].append(p)
        timeline = ""
        for c in sorted(by_century):
            rows = "".join(self.person_row(lang, p) for p in by_century[c])
            timeline += f'<section><h3 class="centre">{self.century(lang,c)}</h3><ul class="people">{rows}</ul></section>'
        disciplines = sorted({p.get("discipline") for p in people if p.get("discipline")})
        disc_opts = "".join(f'<option value="{esc(d)}">{esc(d)}</option>' for d in disciplines)
        birth = [p for p in people if p["association_type"].startswith("Tuğilgan")]
        other = [p for p in people if p not in birth]
        groups = [(self.L(lang,"Vohada tuğilgan yoki tuğilgan deb taxmin qilinadi","Воҳада туғилган ёки туғилган деб тахмин қилинади","Родившиеся или предположительно родившиеся в долине","Confirmed or probable births in the valley"),birth),
                  (self.L(lang,"Voha bilan boğliq siymolar","Воҳа билан боғлиқ сиймолар","Связанные с долиной","Other connections to the valley"),other)]
        rows = "".join(f'<h2>{label}</h2><ul class="people">' + "".join(self.person_row(lang,p) for p in group) + '</ul>' for label,group in groups if group)
        undated = [p for p in people if not (p.get("birth_year") or p.get("death_year"))]
        if undated:
            timeline += (f'<section><h3 class="centre">{self.L(lang,"Sanasi aniq emas","Санаси аниқ эмас","Точная дата неизвестна","Dates uncertain")}</h3><ul class="people">'
                         + "".join(self.person_row(lang, p) for p in undated) + "</ul></section>")
        body = f"""
<h1 class="centre">{esc(UI['historical'][lang])}</h1>
{rows}
<p class="empty centre" id="no-results" hidden>{esc(UI['none_yet'][lang])}</p>
<h2 class="centre">{self.L(lang,"Asrlar böyiça","Асрлар бўйича","По векам","By century")}</h2>{timeline}"""
        self.page(lang, "tarixiy-siymolar/", UI["historical"][lang], body)

    def historical_page(self, lang, p):
        occ = self.omap.get(p.get("occupation_id"), {})
        summary = (p.get("summary") or {}).get(lang) or (to_cyrl((p.get("summary") or {}).get("uz","")) if lang=="uz_cyrl" else (p.get("summary") or {}).get("uz", ""))
        ach = self.achievement_section(lang, p)
        works = "".join(f"<li>{esc(w if isinstance(w, str) else w.get('title', ''))}</li>" for w in works_for(p, lang))
        related = [q for q in self.historical if q["id"] != p["id"] and
                   (q.get("occupation_id") == p.get("occupation_id") or q.get("tradition") == p.get("tradition"))]
        context = p.get("regional_context", {})
        regional = to_cyrl(context.get("uz","")) if lang=="uz_cyrl" else context.get(lang,"")
        discipline = occ.get("name", {}).get(lang, "")
        if lang=="en" and p.get("discipline"):
            discipline = p["discipline"]
        dates = years(p)
        if p.get("birth_hijri") or p.get("death_hijri"):
            ah = f"{p.get('birth_hijri') or '?'}–{p.get('death_hijri') or '?'}"
            ah = context.get("hijri", ah)
            dates += " · " + ah + " " + self.L(lang,"hijriy","ҳижрий","г. х.","AH")
        extras = ""
        for key, title in (("memorial", self.L(lang,"Yodgorlik","Ёдгорлик","Мемориал","Memorial")),
                           ("legacy", self.L(lang,"Merosi","Мероси","Наследие","Legacy"))):
            text = mfield(p,key,lang) if lang != "en" else p.get(key)
            if text:
                body = f"<p>{esc(text)}</p>"
                extras += f"<h2>{title}</h2>" + body
        body = f"""
<p class="centre eyebrow">{esc(discipline)}</p>
<h1 class="centre">{esc(name_of(p, lang))}</h1>
{f'<p class="centre original" dir="rtl" lang="ar">{esc(p["original_name"])}</p>' if p.get('original_name') else ''}
<p class="centre lede">{esc(dates)}</p>
<div class="profile-grid">
 <aside>{self.photo_img(p, 'avatar big', lang) or ''}{self.photo_credit(p, lang)}{self.photo_link(lang, p)}
 <dl>
  <dt>{self.L(lang,"Voha bilan aloqasi","Воҳа билан алоқаси","Связь с долиной","Connection to the valley")}</dt>
  <dd>{esc(self.association(lang,p))}<p class="small">{esc(regional)}</p></dd>
  {f'<dt>{self.L(lang,"Ustozlari","Устозлари","Учителя","Teachers")}</dt><dd>{esc(", ".join(p["teachers"]))}</dd>' if p.get('teachers') else ''}
  {f'<dt>{self.L(lang,"Şogirdlari","Шогирдлари","Ученики","Students")}</dt><dd>{esc(", ".join(p["students"]))}</dd>' if p.get('students') else ''}

 </dl></aside>
 <section><p class="intro">{esc(summary)}</p>
 {ach}
 {f'<h2 class="centre">{esc(UI["works"][lang])}</h2><ul>{works}</ul>' if works else ''}
 {extras}
 {self.women.related(lang, "people", p["slug"])}
 {self.showcase.person_video_block(lang, p["slug"])}
 {self.sources_html(lang, p)}
 <p class="share"><a href="https://t.me/share/url?url=" onclick="this.href+=encodeURIComponent(location.href)" target="_blank" rel="noopener">Telegram</a>
 <button type="button" onclick="navigator.clipboard&&navigator.clipboard.writeText(location.href)">{self.L(lang,"Havolani nusxalaş","Ҳаволани нусхалаш","Скопировать ссылку","Copy link")}</button></p>
 </section>
</div>
{f'<h2 class="centre">{self.L(lang,"Boğliq siymolar","Боғлиқ сиймолар","Связанные личности","Related figures")}</h2><ul class="people">' + "".join(self.person_row(lang, q) for q in related[:6]) + '</ul>' if related else ''}"""
        body += self.history.related(lang, "people", p["slug"])
        self.page(lang, f"tarixiy-siymolar/{p['slug']}/", name_of(p, lang), body,
                  current="tarixiy-siymolar/", description=summary[:160])

    def literature(self, lang):
        authors = [p for p in self.people if p.get("works")]
        rows = ""
        for p in sorted(authors, key=lambda p: name_of(p, lang)):
            works = "".join(f"<li>{esc(w if isinstance(w, str) else w.get('title', ''))}</li>" for w in works_for(p, lang))
            rows += (f'<section><h2 class="centre"><a href="{self.person_url(lang, p)}">{esc(name_of(p, lang))}</a></h2>'
                     f'<ul>{works}</ul></section>')
        self.page(lang, "adabiy-meros/", UI["literature"][lang],
                  f'<h1 class="centre">{esc(UI["literature"][lang])}</h1>{rows or f"<p class=empty>{esc(UI[chr(110)+chr(111)+chr(110)+chr(101)+chr(95)+chr(121)+chr(101)+chr(116)][lang])}</p>"}')

    def world(self, lang):
        rows = ""
        for p in self.atlas:
            for iv in p.get("international", []):
                entry = iv if lang == "uz" else iv["translations"][lang]
                meta = " · ".join(filter(None, (entry["country"], entry["kind"], iv.get("period"))))
                rows += (f'<li class="person"><span class="p-main">'
                         f'<a href="{self.person_url(lang, p)}">{esc(name_of(p, lang))}</a>'
                         f'<span class="p-meta">{esc(meta)}</span>'
                         f'<span class="p-sum">{esc(entry["note"])}</span></span></li>')
        self.page(lang, "surxondan-dunyoga/", UI["world"][lang],
                  f'<h1 class="centre">{esc(UI["world"][lang])}</h1><ul class="people">{rows or f"<li class=empty>{esc(UI[chr(110)+chr(111)+chr(110)+chr(101)+chr(95)+chr(121)+chr(101)+chr(116)][lang])}</li>"}</ul>')

    def methodology(self, lang):
        remaining = sum(len(active_source_publishers(p)) == 1 for p in self.people)
        total = len(self.people)
        secs = [
         (self.L(lang,"Manbalar qanday tanlanadi?","Манбалар қандай танланади?","Как выбираются источники?","How are sources chosen?"),
          self.L(lang,"Har bir yozuv tekşiriladigan manbaga tayanadi: rasmiy hujjatlar, ilmiy naşrlar, ensiklopediyalar, işonçli matbuot va arxiv materiallari. Yagona manbaga tayangan ma'lumot ehtiyotkorlik bilan beriladi, tortişuvli da'volar manbalari bilan birga saqlanadi. Aniqlanmagan sana yoki koordinata taxmin bilan yozilmaydi — böş qoldiriladi.",
                      "Ҳар бир ёзув текшириладиган манбага таянади: расмий ҳужжатлар, илмий нашрлар, энциклопедиялар, ишончли матбуот ва архив материаллари. Ягона манбага таянган маълумот эҳтиёткорлик билан берилади, тортишувли даъволар манбалари билан бирга сақланади. Аниқланмаган сана ёки координата тахмин билан ёзилмайди — бўш қолдирилади.",
                      "Каждая запись опирается на проверяемый источник: официальные документы, научные публикации, энциклопедии, надёжную прессу и архивные материалы. Сведения из единственного источника подаются осторожно, спорные утверждения сохраняются вместе с источниками. Неустановленная дата или координата не выдумывается — поле остаётся пустым.",
                      "Every entry rests on a checkable source: official documents, scholarly publications, encyclopedias, reliable press and archival material. Single-source information is presented cautiously, and disputed claims are kept together with their sources. An unestablished date or coordinate is never guessed — it stays blank.")
          + " " + self.L(lang,
                      f"Hozir {total} tarjimai holdan {remaining} tasida manbalar bitta naşriyot bilan çeklangan; bunday sahifalarda «Manbalar» bölimida ogohlantiriş beriladi va mustaqil manba qöşiş işi davom etmoqda.",
                      f"Ҳозир {total} таржимаи ҳолдан {remaining} тасида манбалар битта нашриёт билан чекланган; бундай саҳифаларда «Манбалар» бўлимида огоҳлантириш берилади ва мустақил манба қўшиш иши давом этмоқда.",
                      f"Сейчас у {remaining} из {total} биографий источники ограничены одним издателем; на таких страницах в разделе «Источники» стоит предупреждение, а работа по добавлению независимых источников продолжается.",
                      f"At present, {remaining} of {total} biographies rely on a single publisher; those pages carry a warning under “Sources”, and work to add independent sources is continuing.")),
         (self.L(lang,"Şaxsning voha bilan aloqasi","Шахснинг воҳа билан алоқаси","Связь личности с долиной","A person's connection with the valley"),
          self.L(lang,"Tarjimai holga Surxon vohasida tuğilgani hujjatlaştirilgan şaxslar kiritiladi. Tuğilgan joy familiya, nisba, iş yoki yaşaş joyidan xulosa qilinmaydi. Tarixiy siymolarda aloqa turi alohida belgilanadi: tasdiqlangan tuğilgan joy, ehtimoliy, yaşaş/faoliyat yoki dafn/yodgorlik. Davlat xizmatçilari faqat tuğilgan joyi hujjatlaştirilgan va lavozimi respublika yoki viloyat darajasida ahamiyatli bölganda kiritiladi; mahalliy lavozimning özi yetarli emas.",
                      "Таржимаи ҳолга Сурхон воҳасида туғилгани ҳужжатлаштирилган шахслар киритилади. Туғилган жой фамилия, нисба, иш ёки яшаш жойидан хулоса қилинмайди. Тарихий сиймоларда алоқа тури алоҳида белгиланади: тасдиқланган туғилган жой, эҳтимолий, яшаш/фаолият ёки дафн/ёдгорлик. Давлат хизматчилари фақат туғилган жойи ҳужжатлаштирилган ва лавозими республика ёки вилоят даражасида аҳамиятли бўлганда киритилади; маҳаллий лавозимнинг ўзи етарли эмас.",
                      "В биографический раздел включаются личности, чьё рождение в Сурханской долине документировано. Место рождения не выводится из фамилии, нисбы, места работы или проживания. Для исторических фигур тип связи указывается отдельно: подтверждённое место рождения, вероятное, проживание/деятельность или погребение/памятник. Государственные служащие включаются только при документированном месте рождения и должности республиканского или областного уровня; местной должности самой по себе недостаточно.",
                      "The biographical collection includes people whose birth in the Surkhan Valley is documented. Birthplace is never inferred from surname, nisba, work or residence. For historical figures the association type is labelled separately: confirmed birthplace, probable, residence/activity, or burial/memorial. Officials are included only with a documented birthplace and republic- or region-level office; local office alone is not enough.")),
         (self.L(lang,"Obidalar, tabiat va sayohat","Обидалар, табиат ва саёҳат","Памятники, природа и путешествия","Monuments, nature and travel"),
          self.L(lang,"Yodgorliklar va tabiat maskanlari ilmiy va rasmiy manbalar asosida tavsiflanadi; rivoyat hujjatlaştirilgan ma'lumotdan ajratib beriladi. Koordinatalar faqat tekşirilgan manbadan olinadi. Sayohat ma'lumotlari — yöl holati, oçiliş vaqti, kiriş haqi — tasdiqlanmagunça e'lon qilinmaydi.",
                      "Ёдгорликлар ва табиат масканлари илмий ва расмий манбалар асосида тавсифланади; ривоят ҳужжатлаштирилган маълумотдан ажратиб берилади. Координаталар фақат текширилган манбадан олинади. Саёҳат маълумотлари — йўл ҳолати, очилиш вақти, кириш ҳақи — тасдиқланмагунча эълон қилинмайди.",
                      "Памятники и природные места описываются по научным и официальным источникам; предание отделяется от документированных сведений. Координаты берутся только из проверенных источников. Туристическая информация — состояние дорог, часы работы, стоимость входа — не публикуется без подтверждения.",
                      "Monuments and natural places are described from scholarly and official sources; tradition is kept separate from documented information. Coordinates come only from verified sources. Travel details — road conditions, opening hours, admission fees — are not published until confirmed.")),
         (self.L(lang,"Xarita va katalogdagi sonlar nega farq qiladi?","Харита ва каталогдаги сонлар нега фарқ қилади?","Почему числа на карте и в каталоге различаются?","Why do the map and catalogue counts differ?"),
          self.L(lang,"Xaritadagi sonlar — hudud böyiça e'lon qilingan tarjimai hollar soni. Katalog esa tarjimai hollar, tarixiy siymolar, maskanlar va hududlarni birga öz içiga oladi, şuning uçun uning jami kattaroq. Bu sonlar tadqiqot qamrovini körsatadi, hududlar iste'dodi yoki ahamiyati böyiça reyting emas: soni kam hudud hali yetarliça örganilmagan bölişi mumkin.",
                      "Харитадаги сонлар — ҳудуд бўйича эълон қилинган таржимаи ҳоллар сони. Каталог эса таржимаи ҳоллар, тарихий сиймолар, масканлар ва ҳудудларни бирга ўз ичига олади, шунинг учун унинг жами каттароқ. Бу сонлар тадқиқот қамровини кўрсатади, ҳудудлар истеъдоди ёки аҳамияти бўйича рейтинг эмас: сони кам ҳудуд ҳали етарлича ўрганилмаган бўлиши мумкин.",
                      "Числа на карте — количество опубликованных биографий по территориям. Каталог же объединяет биографии, исторических личностей, места и территории, поэтому его итог больше. Эти числа отражают охват исследования, а не рейтинг талантов или значимости территорий: территория с малым числом, возможно, ещё недостаточно изучена.",
                      "The map numbers are published biographies by territory. The catalogue combines biographies, historical figures, places and territories, so its total is larger. These counts describe research coverage, not a ranking of districts by talent or importance: a district with few entries may simply be under-researched.")),
         (self.L(lang,"Videolavhalar","Видеолавҳалар","Видеоматериалы","Films"),
          self.L(lang,f"Sayt faqat matn va suratlardan iborat emas: şaxs, maskan, tuman va tarixiy mavzularga oid {len(self.showcase.videos)} ta videolavha tegishli sahifalarda va Sayyohlik bölimida toplangan. Videolar öz mualliflari kanallarida turadi, bu yerda faqat havola va surat beriladi; bosmasangiz, heç narsa yuklanmaydi. Faqat rasmiy, teleradio, nashriyot yoki muallifning öz kanallari tanlanadi.",
                      f"Сайт фақат матн ва суратлардан иборат эмас: шахс, маскан, туман ва тарихий мавзуларга оид {len(self.showcase.videos)} та видеолавҳа тегишли саҳифаларда ва Сайёҳлик бўлимида тўпланган. Видеолар ўз муаллифлари каналларида туради, бу ерда фақат ҳавола ва сурат берилади; босмасангиз, ҳеч нарса юкланмайди. Фақат расмий, телерадио, нашриёт ёки муаллифнинг ўз каналлари танланади.",
                      f"Сайт состоит не только из текстов и фотографий: {len(self.showcase.videos)} видеоматериалов о людях, местах, районах и исторических темах собраны на соответствующих страницах и в разделе «Туризм». Видео остаются на каналах их авторов, здесь даны только ссылка и кадр; пока вы не нажмёте, ничего не загружается. Отбираются только официальные, вещательные, издательские или авторские каналы.",
                      f"The site is not only texts and photographs: {len(self.showcase.videos)} films about people, places, districts and historical themes are gathered on the relevant pages and under Travel. Each film stays on its publisher's channel; here there is only a link and a still, and nothing loads until you press play. Only official, broadcaster, label or the subject's own channels are chosen.")),
         (self.L(lang,"Xatoni qanday bildiriş mumkin?","Хатони қандай билдириш мумкин?","Как сообщить об ошибке?","How can I report an error?"),
          self.L(lang,"Xato yoki qöşimça topsangiz, Hissa qöşiş sahifasidagi şaklda «Tuzatiş yoki qöşimça» turini tanlab, manba havolasi bilan yuboring yoki sobirbek@gmail.com manziliga yozing. Tasdiqlangan tuzatişlar kiritiladi.",
                      "Хато ёки қўшимча топсангиз, Ҳисса қўшиш саҳифасидаги шаклда «Тузатиш ёки қўшимча» турини танлаб, манба ҳаволаси билан юборинг ёки sobirbek@gmail.com манзилига ёзинг. Тасдиқланган тузатишлар киритилади.",
                      "Если вы нашли ошибку или дополнение, выберите в форме на странице «Внести вклад» тип «Исправление или дополнение» и отправьте со ссылкой на источник, либо напишите на sobirbek@gmail.com. Подтверждённые исправления вносятся.",
                      "If you find an error or an addition, choose the “Correction or addition” type in the form on the Contribute page and send it with a source link, or write to sobirbek@gmail.com. Verified corrections are applied.")),
        ]
        body = f'<h1 class="centre">{esc(UI["method"][lang])}</h1>' + "".join(
            f'<section><h2 class="centre">{esc(h)}</h2><p>{esc(t)}</p></section>' for h, t in secs)
        self.page(lang, "metodologiya/", UI["method"][lang], body)

    def stories_index(self, lang):
        by = {p["slug"]: p for p in self.atlas}
        cards = ""
        for st in self.stories:
            p = by.get(st["slug"])
            if not p:
                terr = self.tmap.get(st.get("district_id"), {})
                ph = st.get("photo") or {}
                img = self.img_tag(ph["url"], ph, "story-img", "") if ph.get("url") else ""
                cards += (f'<article class="story-card" data-cat="{self.showcase.story_kind(st["slug"])}">{img}<h2><a href="{self.url(lang, "hikoyalar/" + st["slug"] + "/")}">{esc(story_text(st,"title",lang))}</a></h2>'
                          f'<p>{esc(story_text(st,"dek",lang))}</p><p class="small">{esc(story_text(st,"place",lang))}'
                          f'{" · " + esc(terr["name"][lang]) if terr else ""}</p></article>')
                self.place_story_page(lang, st)
                continue
            terr = self.tmap.get(p.get("territory_id"), {})
            img = self.photo_img(p, "story-img", lang) or ""
            cards += (f'<article class="story-card" data-cat="{self.showcase.story_kind(st["slug"])}">{img}<h2><a href="{self.url(lang, "hikoyalar/" + st["slug"] + "/")}">{esc(story_text(st,"title",lang))}</a></h2>'
                      f'<p>{esc(story_text(st,"dek",lang))}</p><p class="small">{esc(name_of(p, lang))}'
                      f'{" · " + esc(terr["name"][lang]) if terr else ""}</p></article>')
            self.story_page(lang, st, p)
        legends = self.legends.render(lang, mname, story_text, UI["sources"][lang])
        body = self.showcase.stories_index(lang, cards, legends)
        self.page(lang, "hikoyalar/", self.L(lang,"Surxon hikoyalari","Сурхон ҳикоялари","Истории Сурхана","Surkhan Stories"), body, current="hikoyalar/")

    def story_page(self, lang, st, p):
        terr = self.tmap.get(p.get("territory_id"), {})
        summary = (p.get("summary") or {}).get(lang) or (to_cyrl((p.get("summary") or {}).get("uz","")) if lang=="uz_cyrl" else (p.get("summary") or {}).get("uz", ""))
        ach = self.achievement_section(lang, p)
        tl = "".join(f'<li><strong>{esc(e.get("year",""))}</strong> {esc(e.get("text",""))}</li>' for e in p.get("timeline", []))
        body = f"""
<p class="centre eyebrow">{esc(terr["name"][lang]) if terr else ""}</p>
<h1 class="centre">{esc(story_text(st,"title",lang))}</h1>
<p class="centre lede">{esc(story_text(st,"dek",lang))}</p>
<div class="centre">{self.photo_img(p, "story-hero", lang) or ""}{self.photo_credit(p, lang)}</div>
<p class="intro">{esc(summary)}</p>
<div>{self.birthplace(lang,p)}</div>
{f'<h2 class="centre">{self.L(lang,"Muhim bosqiçlar","Муҳим босқичлар","Вехи жизни","Milestones")}</h2><ul class="timeline">{tl}</ul>' if tl else ""}
 {ach}
<p class="centre"><a href="{self.person_url(lang, p)}">{esc(name_of(p, lang))} — {self.L(lang,"töliq tarjimai hol va manbalar","тўлиқ таржимаи ҳол ва манбалар","биография и источники","biography and sources")}</a></p>
{self.women.related(lang, "people", p["slug"])}
{self.showcase.story_video_block(lang, st["slug"])}
{self.sources_html(lang, p)}"""
        self.page(lang, f"hikoyalar/{st['slug']}/", story_text(st,"title",lang), body, current="hikoyalar/")


    def place_story_page(self, lang, st):
        terr = self.tmap.get(st.get("district_id"), {})
        ph = st.get("photo") or {}
        img = self.img_tag(ph["url"], ph, "story-hero", "", (500, 960),
                           "(max-width:760px) 92vw, 420px", priority=True) if ph.get("url") else ""
        if img and ph["url"].startswith(self.photos.assets):
            alt = esc(story_text(st, "place", lang))
            credit = self.photos.credit(lang, self.album_sources[ph['source_url']])
            img = (self.img_tag(ph["url"], ph, "story-hero", story_text(st, "place", lang),
                                (500, 960), "(max-width:760px) 92vw, 420px", priority=True)
                   + f'<div class="small">{credit}</div>')
        paras = "".join(f"<p>{esc(x)}</p>" for x in story_text(st,"narrative",lang).split("\n\n") if x.strip())
        body = f"""
<p class="centre eyebrow">{esc(story_text(st,"place",lang))}{" · " + esc(terr["name"][lang]) if terr else ""}</p>
<h1 class="centre">{esc(story_text(st,"title",lang))}</h1>
<p class="centre lede">{esc(story_text(st,"dek",lang))}</p>
<div class="centre">{img}</div>
{paras}
<h2 class="centre">{self.L(lang,"Rivoyat va talqin","Ривоят ва талқин","Предания и интерпретации","Tradition and interpretation") if not isinstance(st.get("documented_note_uz"),list) else self.L(lang,"Izoh","Изоҳ","Примечание","Context")}</h2>
<p>{esc(story_text(st,"legend_note",lang))}</p>
<h2 class="centre">{self.L(lang,"Manbalarda","Манбаларда","Что говорят источники","What the sources say")}</h2>
{self.md_lite(story_text(st,"documented_note",lang))}
{self.legends.related(lang, "story", st["slug"])}
{self.showcase.story_video_block(lang, st["slug"])}
{self.sources_html(lang, st)}"""
        self.page(lang, f"hikoyalar/{st['slug']}/", story_text(st,"title",lang), body, current="hikoyalar/")

    def monument_img(self, m, lang, cls="story-img"):
        ph = m.get("photo")
        if not ph or not ph.get("url"):
            return f'<div class="{cls} photo-placeholder" aria-hidden="true">{esc(mname(m,lang)[:1])}</div>'
        hero = cls == "story-hero"
        return self.img_tag(ph["url"], ph, cls + " photo", mname(m, lang),
                            (500, 960) if hero else (330, 500, 960),
                            "(max-width:760px) 92vw, 420px" if hero else "(max-width:760px) 45vw, 400px",
                            priority=hero)


    def md_lite(self, text):
        import re as _re
        out = ""
        for block in text.split("\n\n"):
            block = block.strip()
            if not block:
                continue
            block = esc(block.replace("\n", " "))
            block = _re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", block)
            if block.startswith("### "):
                out += f'<h2 class="centre">{block[4:]}</h2>'
            else:
                out += f"<p>{block}</p>"
        return out

    def monuments_index(self, lang):
        cards = ""
        for m in self.monuments:
            terr = self.tmap.get(m.get("district_id"), {})
            cards += (f'<article class="story-card">{self.monument_img(m,lang)}'
                      f'<h2><a href="{self.url(lang, "yodgorliklar/" + m["slug"] + "/")}">{esc(mname(m,lang))}</a></h2>'
                      f'<p class="small">{esc(mfield(m,"era",lang))} · {esc(mfield(m,"centuries",lang))}</p>'
                      f'<p class="small">{esc(terr["name"][lang]) if terr else ""}</p></article>')
            self.monument_page(lang, m)
        cats = [("arxeologik", "Arxeologik", "Археологик", "Археологические", "Archaeological"),
                ("ziyorat", "Ziyoratgohlar", "Зиёратгоҳлар", "Святыни", "Shrines"),
                ("tabiat", "Tabiat", "Табиат", "Природные", "Nature"),
                ("suv", "Şarşara va buloqlar", "Шаршара ва булоқлар", "Водопады и источники", "Waterfalls & springs"),
                ("gor", "Ğorlar va daralar", "Ғорлар ва даралар", "Пещеры и ущелья", "Caves & gorges"),
                ("muzey", "Muzeylar", "Музейлар", "Музеи", "Museums")]
        cat_opts = "".join(f'<option value="{cid}">{esc(self.L(lang, uz, cy, ru, en))}</option>'
                           for cid, uz, cy, ru, en in cats)
        dist_opts = "".join(f'<option value="{t["id"]}">{esc(t["name"][lang])}</option>'
                            for t in self.territories)
        heritage_cards = self.monument_cards(lang, self.monuments)
        body = f"""
<h1 class="centre">{self.L(lang, "Tarixiy yodgorliklar", "Тарихий ёдгорликлар", "Исторические памятники", "Historical Monuments")}</h1>
<p class="centre lede">{self.L(lang,"Surxon vohasining moddiy merosi — buddaviy Termizdan Sulton Saodatgaça","Сурхон воҳасининг моддий мероси — буддавий Термиздан Султон Саодатгача","Материальное наследие Сурханской долины — от буддийского Термеза до Султан-Саадата","The material heritage of the Surkhan Valley — from Buddhist Termez to Sultan Saodat")}</p>
<p class="centre"><a href="{self.url(lang,'tarix/')}">{self.history.title(lang)} →</a></p>
{self.illustrated_map(lang)}
<form class="filters" onsubmit="return false">
<label>{esc(UI['search'][lang])}<input type="search" id="heritage-q" autocomplete="off"></label>
<label>{self.L(lang, "Tur", "Тур", "Категория", "Category")}<select id="heritage-cat"><option value="">—</option>{cat_opts}</select></label>
<label>{esc(UI['territories'][lang])}<select id="heritage-dist"><option value="">—</option>{dist_opts}</select></label>
</form>
<p class="centre" id="heritage-count" aria-live="polite"></p>
<details class="sc-more-block"><summary>{self.L(lang,"Barça maskanlar","Барча масканлар","Все места","All places")} ({len(self.monuments)})</summary><div class="story-grid" id="heritage-grid">{heritage_cards}</div></details>"""
        self.page(lang, "yodgorliklar/", self.L(lang,"Tarixiy yodgorliklar","Тарихий ёдгорликлар","Исторические памятники","Historical Monuments"), body, current="yodgorliklar/")


    def illustrated_map(self, lang):
        palette=["#F6C6C6","#F9DFB8","#D9EBC0","#BFE3D0","#BFD9EA","#DCCFEE","#F6D3E0","#E8E3B8","#CDE8C5","#F9CFC0","#C5E0E8","#E5D8F0","#D8EBC8","#F3E2B3","#C8DCE8"]
        parts=[f'<svg class="bwmap illus" viewBox="{self.geometry["viewBox"]}" role="group" aria-label="{self.L(lang,"Surxon maskanlari xaritasi","Сурхон масканлари харитаси","Карта достопримечательностей","Map of places to visit")}"><g class="map-g">']
        for i,t in enumerate(self.territories):
            d=self.geometry["paths"].get(t["id"],"")
            if d: parts.append(f'<path fill="{palette[i%len(palette)]}" stroke="#fff" d="{d}"/>')
        for rp in load("roads.json"):
            parts.append(f'<path class="illus-road" d="{rp}"/>')
        # pins: project lat/lon linearly onto viewBox using region bounds
        vb=[float(x) for x in self.geometry["viewBox"].split()]
        for m in self.monuments:
            if not m.get("lat"): continue
            x=323.45*m["lon"]-21499.2; y=-323.76*m["lat"]+12648.0
            ph=m.get("photo") or {}
            if ph.get("url"):
                parts.append(f'<a href="{self.url(lang,"yodgorliklar/"+m["slug"]+"/")}"><defs><clipPath id="cp-{m["slug"]}"><circle cx="{x:.0f}" cy="{y:.0f}" r="16"/></clipPath></defs><image href="{esc((commons_base(ph) + "?width=120") if commons_base(ph) else ph["url"])}" x="{x-16:.0f}" y="{y-16:.0f}" width="32" height="32" preserveAspectRatio="xMidYMid slice" loading="lazy" decoding="async" clip-path="url(#cp-{m["slug"]})"><title>{esc(mname(m,lang))}</title></image><circle class="illus-ring" cx="{x:.0f}" cy="{y:.0f}" r="16"/></a>')
            else:
                parts.append(f'<a href="{self.url(lang,"yodgorliklar/"+m["slug"]+"/")}"><circle class="illus-pin" cx="{x:.0f}" cy="{y:.0f}" r="7"><title>{esc(mname(m,lang))}</title></circle></a>')
            if m["slug"] in ("sangardak","darband","fayoztepa","zarautsoy","sulton-saodat","qoratepa","kampirtepa","dalvarzintepa","teshiktosh"):
                parts.append(f'<text class="illus-label" x="{x+10:.0f}" y="{y:.0f}">{esc(mname(m,lang)[:28])}</text>')
        for t in self.territories:
            ms=[m for m in self.mahallas if m["district_id"]==t["id"]]
            if not ms: continue
            cx=sum((m["bbox"][0]+m["bbox"][2])/2 for m in ms)/len(ms); cy=sum((m["bbox"][1]+m["bbox"][3])/2 for m in ms)/len(ms)
            parts.append(f'<text class="bw-label" x="{cx:.0f}" y="{cy:.0f}">{esc(t["name"][lang].split()[0])}</text>')
        parts.append("</g></svg>")
        return "".join(parts)

    def monuments_map(self, lang):
        import json as _j
        pts=[{"name":mname(m,lang),"lat":m["lat"],"lon":m["lon"],"url":self.url(lang,"yodgorliklar/"+m["slug"]+"/")} for m in self.monuments if m.get("lat")]
        return f"""<link rel="stylesheet" href="https://unpkg.com/leaflet@1.9.4/dist/leaflet.css">
<div id="mon-map-{lang}" class="district-map"></div>
<script src="https://unpkg.com/leaflet@1.9.4/dist/leaflet.js"></script>
<script>(function(){{var map=L.map('mon-map-{lang}',{{scrollWheelZoom:false,dragging:!L.Browser.mobile,tap:false}}).setView([37.9,67.4],8);
L.tileLayer('https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{{z}}/{{y}}/{{x}}',{{attribution:'Esri'}}).addTo(map);
var pts={_j.dumps(pts,ensure_ascii=False)};
pts.forEach(function(p){{L.circleMarker([p.lat,p.lon],{{radius:6,color:'#164E43',fillColor:'#B08D57',fillOpacity:.9}}).addTo(map).bindPopup('<a href="'+p.url+'">'+p.name+'</a>');}});
}})();</script>"""

    def monument_category(self, m):
        t = ((m.get("type") or "") + " " + (m.get("era") or "")).lower()
        if any(k in t for k in ["şarşara", "buloq", "suv ombori"]): return "suv"
        if any(k in t for k in ["ğor", "dara", "kanon"]): return "gor"
        if "muzey" in t or "hayvonot" in t: return "muzey"
        if any(k in t for k in ["ziyorat", "maqbara", "xonaqoh", "masjid", "madrasa"]): return "ziyorat"
        if any(k in t for k in ["tabiiy", "tabiat", "qöriqxona", "landşaft", "çöl", "toğ", "orol"]): return "tabiat"
        return "arxeologik"

    def monument_cards(self, lang, items):
        cards = ""
        for m in items:
            terr = self.tmap.get(m.get("district_id"), {})
            cards += (f'<article class="story-card" data-cat="{self.monument_category(m)}" '
                      f'data-district="{esc(m.get("district_id") or "")}" '
                      f'data-search="{esc(normalize(mname(m,lang) + " " + m["name_uz"] + " " + terr.get("name", {}).get(lang, "") + " " + terr.get("name", {}).get("uz", "")))}">'
                      f'{self.monument_img(m,lang)}'
                      f'<h2><a href="{self.url(lang, "yodgorliklar/" + m["slug"] + "/")}">{esc(mname(m,lang))}</a></h2>'
                      f'<p class="small">{esc(mfield(m,"era",lang))} · {esc(mfield(m,"centuries",lang))}</p>'
                      f'<p class="small"><strong>{self.L(lang, "Manzil", "Манзил", "Адрес", "Address")}:</strong> '
                      f'{esc(terr["name"][lang]) if terr else ""}</p></article>')
        return cards

    ACCESS = {"fayoztepa": "permit", "sangardak-sharsharasi": "permit",
              "qoratepa": "restricted", "paygambar-oroli": "closed",
              "zulkifl-maqbarasi": "closed", "surxon-davlat-qoriqxonasi": "closed",
              "xatak-gori": "danger"}
    def access_badge(self, lang, m):
        kind = self.ACCESS.get(m["slug"])
        if not kind:
            return ""
        text = {"permit": self.L(lang, "Çegara ruxsatnomasi kerak", "Чегара рухсатномаси керак", "Нужен пропуск в погранзону", "Border permit needed"),
                "restricted": self.L(lang, "Kiriş çeklangan", "Кириш чекланган", "Доступ ограничен", "Access restricted"),
                "closed": self.L(lang, "Erkin sayyohlik uçun yopiq", "Эркин сайёҳлик учун ёпиқ", "Закрыто для свободного посещения", "Not open to casual visitors"),
                "danger": self.L(lang, "Çiqiş xavfli", "Чиқиш хавфли", "Подниматься опасно", "Climbing is dangerous")}[kind]
        return f'<p class="centre"><em class="sc-permit">{esc(text)}</em></p>'

    def monument_page(self, lang, m):
        terr = self.tmap.get(m.get("district_id"), {})
        ph = m.get("photo") or {}
        credit = self.photo_credit(m, lang)
        srcs = "".join(f'<li><a href="{esc(x.get("url",""))}">{esc(x.get("title",""))}</a></li>' for x in m.get("sources", []))
        intro, *rest = mfield(m,"description",lang).split("\n\n")
        description = f'<p class="intro">{esc(intro)}</p>' + ''.join(f'<p>{esc(p)}</p>' for p in rest)
        coords = (f' · {m["lat"]:.5f}, {m["lon"]:.5f} · '
                  f'<a href="https://www.openstreetmap.org/?mlat={m["lat"]}&mlon={m["lon"]}#map=13/{m["lat"]}/{m["lon"]}">{self.L(lang,"Xaritada oçiş","Харитада очиш","Открыть карту","Open map")}</a>'
                  ) if m.get("lat") and m.get("lon") else ""
        body = f"""
<p class="centre eyebrow">{esc(terr["name"][lang]) if terr else ""} · {esc(mfield(m,"type",lang))}</p>
<h1 class="centre">{esc(mname(m,lang))}</h1>
<p class="centre lede">{esc(mfield(m,"era",lang))} · {esc(mfield(m,"centuries",lang))}</p>
{self.access_badge(lang, m)}
<div class="centre">{self.monument_img(m,lang, "story-hero")}
<p class="small centre"><strong>{self.L(lang, "Manzil", "Манзил", "Адрес", "Address")}:</strong> {esc(terr["name"][lang]) if terr else ""}, {self.L(lang, "Surxondaryo viloyati", "Сурхондарё вилояти", "Сурхандарьинская область", "Surkhandarya region")}{coords}</p>{credit}</div>
{description}
{f'<p class="fact"><strong>{self.L(lang,"Qiziqarli fakt","Қизиқарли факт","Интересный факт","Interesting fact")}:</strong> {esc(mfield(m,"fact",lang))}</p>' if m.get("fact_uz") else ""}
{f'<h2 class="centre">{self.L(lang,"Rivoyat","Ривоят","Предание","Tradition")}</h2><p>{esc(mfield(m,"tradition",lang))}</p>' if m.get("tradition_uz") else ""}
{f'<h2 class="centre">{esc(UI["sources"][lang])}</h2><ul>{srcs}</ul>' if srcs else ""}
{self.showcase.video_block(lang, m["slug"])}
{self.legends.related(lang, "site", m["slug"])}
{self.history.related(lang, "sites", m["slug"])}
{''.join(group.related(lang, "sites", m["slug"]) for group in self.readings)}
{self.related_monuments(lang, m)}"""
        self.page(lang, f"yodgorliklar/{m['slug']}/", mname(m,lang), body, current="yodgorliklar/")



    def related_monuments(self, lang, m):
        import math
        same_district = [x for x in self.monuments if x["slug"] != m["slug"] and x.get("district_id") == m.get("district_id")]
        same_cat = [x for x in self.monuments if x["slug"] != m["slug"] and self.monument_category(x) == self.monument_category(m)
                    and x not in same_district]
        nearby = []
        if m.get("lat") and m.get("lon"):
            def dist(x):
                return math.hypot(x["lat"] - m["lat"], x["lon"] - m["lon"]) if x.get("lat") and x.get("lon") else 9e9
            nearby = sorted([x for x in self.monuments if x["slug"] != m["slug"] and x.get("lat")], key=dist)[:4]
        people = [p for p in self.atlas if p.get("territory_id") == m.get("district_id")][:6]
        out = ""
        if m.get("museum_exhibits"):
            items="".join(f'<li>{esc(mfield(e,"name",lang))} ({esc(mfield(e,"period",lang))})</li>' for e in m["museum_exhibits"])
            out += f'<h2 class="centre">{self.L(lang,"Termiz arxeologiya muzeyida","Термиз археология музейида","В Термезском археологическом музее","At the Termiz Archaeological Museum")}</h2><ul>{items}</ul><p class="centre"><a href="https://arxeologiya-muzeyi.uz/exhibits">{self.L(lang,"Muzey sahifasida köriş","Музей саҳифасида кўриш","Сайт музея","Visit the museum website")} ↗</a></p>'
        if nearby:
            out += (f'<h2 class="centre">{self.L(lang, "Yaqin atrofdagi maskanlar", "Яқин атрофдаги масканлар", "Места рядом", "Nearby places")}</h2>'
                    f'<div class="story-grid">{self.monument_cards(lang, nearby)}</div>')
        rel = (same_district + same_cat)[:6]
        if rel:
            out += (f'<h2 class="centre">{self.L(lang, "Boğliq maskanlar", "Боғлиқ масканлар", "Связанные места", "Related places")}</h2>'
                    f'<div class="story-grid">{self.monument_cards(lang, rel)}</div>')
        if people:
            out += (f'<h2 class="centre">{self.L(lang, "Şu tumandan çiqqan siymolar", "Шу тумандан чиққан сиймолар", "Люди этого района", "People from this district")}</h2>'
                    f'<ul class="people">' + "".join(self.person_row(lang, p) for p in people) + "</ul>")
        return out

    def tourism(self, lang):
        import datetime as _dt
        cats = [("arxeologik", "Arxeologik yodgorliklar", "Археологик ёдгорликлар", "Археологические памятники", "Archaeological sites"),
                ("ziyorat", "Ziyoratgohlar", "Зиёратгоҳлар", "Святыни", "Shrines"),
                ("tabiat", "Tabiat maskanlari", "Табиат масканлари", "Природные места", "Nature"),
                ("suv", "Şarşara va buloqlar", "Шаршара ва булоқлар", "Водопады и источники", "Waterfalls & springs"),
                ("gor", "Ğorlar va daralar", "Ғорлар ва даралар", "Пещеры и ущелья", "Caves & gorges"),
                ("muzey", "Muzeylar", "Музейлар", "Музеи", "Museums")]
        from collections import Counter as _C
        counts = _C(self.monument_category(m) for m in self.monuments)
        tiles = "".join(
            f'<button type="button" class="cat-tile" data-cat="{cid}">{self.L(lang, uz, cy, ru, en)}'
            f'<span class="count">{counts.get(cid, 0)}</span></button>'
            for cid, uz, cy, ru, en in cats)
        featured_slugs = ["sangardak-sharsharasi", "darband-darasi-temir-darvoza", "fayoztepa",
                           "zarautsoy-qoyatosh-rasmlari"]
        featured = [m for slug in featured_slugs for m in self.monuments if m["slug"] == slug]
        pool = sorted(self.monuments, key=lambda m: m["slug"])
        today = pool[_dt.date.today().toordinal() % len(pool)] if pool else None
        terr_opts = "".join(f'<option value="{t["id"]}">{esc(t["name"][lang])}</option>' for t in self.territories)
        body = f"""
{self.showcase.travel(lang)}
<h2 class="centre sc-map-title">{self.L(lang, "Surxon vohasini kaşf eting", "Сурхон воҳасини кашф этинг", "Откройте Сурханскую долину", "Discover the Surkhan Valley")}</h2>
<p class="centre lede">{self.L(lang, "Qadimiy tamaddunlar, muqaddas qadamjolar va betakror tabiat maskanlari", "Қадимий тамаддунлар, муқаддас қадамжолар ва бетакрор табиат масканлари", "Древние цивилизации, святыни и уникальная природа", "Ancient civilisations, shrines and unique nature")}</p>
<div class="cat-tiles">{tiles}</div>{self.illustrated_map(lang)}
<h2 class="centre">{self.L(lang, "Vohaning betakror maskanlari", "Воҳанинг бетакрор масканлари", "Главные места долины", "Featured destinations")}</h2>
<div class="story-grid">{self.monument_cards(lang, featured)}</div>
<details class="sc-more-block"><summary>{self.L(lang, "Barça maskanlar", "Барча масканлар", "Все места", "All destinations")} ({len(self.monuments)})</summary>
<div class="story-grid" id="sight-grid">{self.monument_cards(lang, self.monuments)}</div></details>
<p class="empty centre" id="sight-none" hidden>—</p>"""
        self.page(lang, "sayyohlik/", self.L(lang, "Sayyohlik", "Сайёҳлик", "Туризм", "Sightseeing"), body, current="sayyohlik/")


    def century(self, lang, c):
        suffix = "th" if 11 <= c%100 <= 13 else {1:"st",2:"nd",3:"rd"}.get(c%10,"th")
        return self.L(lang, f"{c}-asr", f"{c}-аср", f"{c}-й век", f"{c}{suffix} century")

    def davrlar(self, lang):
        from collections import defaultdict
        bc=defaultdict(list)
        for p in self.atlas+self.historical:
            y=p.get("birth_year") or p.get("death_year")
            if y: bc[(y-1)//100+1].append(p)
        secs=""
        periods = {8:'kechuv', 9:'termiziylar', 10:'bozor', 11:'chagoniyon', 12:'kulol',
                   17:'pattakesar', 20:'viloyat', 21:'darband'}
        chapters = {chapter['slug']:chapter for chapter in self.history.chapters}
        for c in sorted(bc):
            context = ""
            if c in periods:
                chapter = chapters[periods[c]]
                context = (f'<p class="centre">{esc(chapter["lead"][lang])}<br>'
                           f'{self.history.link(lang,chapter,after=" →")}</p>')
            secs+=f'<section data-century="{c}"><h2 class="centre">{self.century(lang,c)}</h2>{context}<ul class="people">'+"".join(self.person_row(lang,q) for q in bc[c])+'</ul></section>'
        chips="".join(f'<button type="button" class="chip" onclick="document.querySelectorAll(\'[data-century]\').forEach(function(x){{x.style.display=(x.dataset.century==\'{c}\'||\'{c}\'==\'all\')?\'\':\'none\'}})">{self.century(lang,c)}</button>' for c in sorted(bc))
        title = self.L(lang,"Asrlar böyiça şaxslar","Асрлар бўйича шахслар","Люди по векам","People by century")
        back = f'<p class="centre"><a href="{self.url(lang,"tarix/")}">← {self.history.title(lang)}</a></p>'
        self.page(lang,"davrlar/",title,f'{back}<h1 class="centre">{title}</h1><p class="centre">{chips}</p>{secs}')

    def raqamlarda(self, lang):
        counts=self.counts_by_territory(); mx=max(counts.values()) if counts else 1
        bars="".join(f'<p><a href="{self.url(lang,"hudud/"+t["id"]+"/")}">{esc(t["name"][lang])}</a> <span style="display:inline-block;height:14px;background:#287664;width:{counts.get(t["id"],0)/mx*50:.0f}%"></span> {counts.get(t["id"],0)}</p>' for t in self.territories)
        terr_opts="".join(f'<option value="{t["id"]}">{esc(t["name"][lang])}</option>' for t in self.territories)
        occ_opts="".join(f'<option value="{o["id"]}">{esc(o["name"][lang])}</option>' for o in self.occupations)
        rows="".join(f'<li class="stat-row" data-terr="{p.get("territory_id") or ""}" data-occ="{p.get("occupation_id") or ""}"><a href="{self.url(lang,"shaxs/"+p["slug"]+"/")}">{esc(name_of(p,lang))}</a> · {esc(years(p))}</li>' for p in self.atlas)
        title=self.L(lang,"Surxon raqamlarda","Сурхон рақамларда","Сурхан в цифрах","Surkhan in numbers")
        body=f"""<h1 class="centre">{title}</h1>
<p class="centre small">{self.L(lang,"Raqamlar saytda e’lon qilingan tarjimai hollar sonini bildiradi.","Рақамлар сайтда эълон қилинган таржимаи ҳоллар сонини билдиради.","Числа отражают охват опубликованных биографий.","These figures describe the published collection.")}
{len(self.atlas)} {self.L(lang,"jami","жами","всего","total")} · {sum(counts.values())} {self.L(lang,"xaritada","харитада","на карте","mapped")} · {len(self.atlas)-sum(counts.values())} {self.L(lang,"tumani aniqlanmagan","тумани аниқланмаган","без привязки к району","without a confirmed district")}</p>
<h2 class="centre">{UI["territories"][lang]}</h2>{bars}
<h2 class="centre">{self.L(lang,"Filtr","Саралаш","Фильтры","Filters")}</h2>
<form class="filters" onsubmit="return false"><label>{self.L(lang,"Hudud","Ҳудуд","Территория","Area")}<select id="st-terr"><option value="">—</option>{terr_opts}</select></label>
<label>{self.L(lang,"Soha","Соҳа","Сфера","Field")}<select id="st-occ"><option value="">—</option>{occ_opts}</select></label></form>
<p class="centre" id="st-count"></p><ul class="people" id="st-list">{rows}</ul>
<script>(function(){{var t=document.getElementById('st-terr'),o=document.getElementById('st-occ');
function f(){{var n=0;document.querySelectorAll('.stat-row').forEach(function(r){{var ok=(!t.value||r.dataset.terr===t.value)&&(!o.value||r.dataset.occ===o.value);r.style.display=ok?'':'none';if(ok)n++;}});document.getElementById('st-count').textContent=n;}}
t.onchange=f;o.onchange=f;f();}})();</script>"""
        self.page(lang,"raqamlarda/",title,body)


    def routes(self, lang):
        routes=[(self.L(lang,"Termiziylar izidan","Термизийлар изидан","По следам термезских учёных","In the footsteps of the Termiz scholars"),["abu-isa-al-tirmidhi","al-hakim-al-tirmidhi","sayyid-rahmatulloh-termiziy"],["sulton-saodat-majmuasi"]),
        (self.L(lang,"Kuşonlar merosi","Кушонлар мероси","Наследие Кушан","Kushan heritage"),[],["fayoztepa","qoratepa","dalvarzintepa","kampirtepa","ayritom"]),
        (self.L(lang,"Boysun möjizalari","Бойсун мўъжизалари","Чудеса Бойсуна","Wonders of Boysun"),[],["teshiktosh-gori","zarautsoy-qoyatosh-rasmlari","machay-gori","toda-gori"]),
        (self.L(lang,"Qadimgi Baqtriya","Қадимий Бақтрия","Древняя Бактрия","Ancient Bactria"),[],["sopollitepa","xolchayon","bolaliktepa"])]
        secs=""
        for title,slugs,mslugs in routes:
            people=[p for p in self.atlas+self.historical if p["slug"] in slugs]
            mons=[m for m in self.monuments if m["slug"] in mslugs]
            secs+=f'<section><h2 class="centre">{esc(title)}</h2>'
            if people: secs+='<ul class="people">'+"".join(self.person_row(lang,q) for q in people)+'</ul>'
            if mons: secs+=f'<div class="story-grid">{self.monument_cards(lang,mons)}</div>'
            secs+='</section>'
        title = self.L(lang,"Mavzuli yönalişlar","Мавзули йўналишлар","Тематические маршруты","Themed routes")
        self.page(lang,"yonalishlar/",title,f'<h1 class="centre">{title}</h1>{secs}')

    def contribute(self, lang):
        terr_opts = "".join(f'<option>{esc(t["name"][lang])}</option>' for t in self.territories)
        occ_opts = "".join(f'<option>{esc(o["name"][lang])}</option>' for o in self.occupations)
        topics = [
         ("shaxs", self.L(lang,"Şaxs","Шахс","Личность","Person")),
         ("tarix", self.L(lang,"Tarixiy voqea yoki obida","Тарихий воқеа ёки обида","Историческое событие или памятник","Historical event or monument")),
         ("tabiat", self.L(lang,"Tabiat va diqqatga sazovor joylar","Табиат ва диққатга сазовор жойлар","Природа и достопримечательности","Nature and sights")),
         ("urf", self.L(lang,"Urf-odat va an'analar","Урф-одат ва анъаналар","Обычаи и традиции","Customs and traditions")),
         ("hikoya", self.L(lang,"Mahalliy hikoya yoki xotira","Маҳаллий ҳикоя ёки хотира","Местная история или воспоминание","Local story or memory")),
         ("tuzatish", self.L(lang,"Tuzatiş yoki qöşimça","Тузатиш ёки қўшимча","Исправление или дополнение","Correction or addition")),
        ]
        topic_opts = "".join(f'<option value="{v}">{esc(lbl)}</option>' for v, lbl in topics)
        body = f"""
<h1 class="centre">{self.L(lang,"Öz hissangizni qöşing","Ўз ҳиссангизни қўшинг","Внести вклад","Contribute")}</h1>
<p class="centre lede">{self.L(lang,"Surxon vohasining tarixi, taniqli insonlari, tabiati, qadimiy obidalari va urf-odatlari haqida bilganlaringizni biz bilan bölişing.","Сурхон воҳасининг тарихи, таниқли инсонлари, табиати, қадимий обидалари ва урф-одатлари ҳақида билганларингизни биз билан бўлишинг.","Поделитесь тем, что вы знаете об истории, известных людях, природе, древних памятниках и обычаях Сурханской долины.","Share what you know about the history, notable people, nature, ancient monuments and customs of the Surkhan Valley.")}</p>
<p>{self.L(lang,"Sizda qiziqarli ma'lumotlar, tarixiy suratlar yoki avloddan avlodga ötib kelayotgan hikoyalar bormi? Ular vohamizning boy merosini kelajak avlodlarga yetkazişda muhim ahamiyat kasb etişi mumkin. Taklif-mulohazalaringizni kutib qolamiz.","Сизда қизиқарли маълумотлар, тарихий суратлар ёки авлоддан авлодга ўтиб келаётган ҳикоялар борми? Улар воҳамизнинг бой меросини келажак авлодларга етказишда муҳим аҳамият касб этиши мумкин. Таклиф-мулоҳазаларингизни кутиб қоламиз.","У вас есть интересные сведения, исторические фотографии или истории, передающиеся из поколения в поколение? Они могут сыграть важную роль в передаче богатого наследия нашей долины будущим поколениям. Ждём ваших предложений и отзывов.","Do you have interesting information, historical photographs or stories passed down from generation to generation? They may play an important role in passing our valley's rich heritage to future generations. We look forward to your suggestions and feedback.")}</p>
<h2 class="centre">{self.L(lang,"Taklif-mulohazalaringizni kutib qolamiz:","Таклиф-мулоҳазаларингизни кутиб қоламиз:","Ждём ваших предложений и отзывов:","We look forward to your suggestions and feedback:")}</h2>
<form class="filters contrib" id="contrib-form">
<label>{self.L(lang,"Taklif turi","Таклиф тури","Тип предложения","Suggestion type")} *<select name="topic" id="contrib-topic">{topic_opts}</select></label>
<label>{self.L(lang,"Sarlavha / ism","Сарлавҳа / исм","Название / имя","Title / name")} *<input name="name" required></label>
<label>{self.L(lang,"Hudud","Ҳудуд","Территория","Territory")} *<select name="territory">{terr_opts}</select></label>
<label>{self.L(lang,"Qişloq / mahalla / joy","Қишлоқ / маҳалла / жой","Село / махалля / место","Village / mahalla / place")}<input name="settlement"></label>
<div id="bio-fields">
<label>{self.L(lang,"Tuğilgan yili","Туғилган йили","Год рождения","Birth year")}<input name="birth_year" inputmode="numeric"></label>
<label>{self.L(lang,"Soha","Соҳа","Сфера","Field")}<select name="field">{occ_opts}</select></label>
<label>{self.L(lang,"Tarjimai holi","Таржимаи ҳоли","Биография","Biography")} *<textarea name="biography" rows="6" required></textarea></label>
<label>{self.L(lang,"Asosiy yutuqlari","Асосий ютуқлари","Основные достижения","Main achievements")} *<textarea name="achievements" rows="3" required></textarea></label>
</div>
<div id="other-fields" hidden>
<label>{self.L(lang,"Tavsif","Тавсиф","Описание","Description")} *<textarea name="description" rows="6"></textarea></label>
</div>
<label>{self.L(lang,"Manbalar (havolalar)","Манбалар (ҳаволалар)","Источники (ссылки)","Sources (links)")} *<textarea name="sources" rows="3" required></textarea></label>
<label>{self.L(lang,"Ismingiz (ixtiyoriy)","Исмингиз (ихтиёрий)","Ваше имя (необязательно)","Your name (optional)")}<input name="suggester"></label>
<button type="button" id="contrib-email2">{self.L(lang,"Email orqali yuboriş","Электрон почта орқали юбориш","Отправить по электронной почте","Send by email")}</button>
</form>
<p class="small centre">{self.L(lang,"Tugma email dasturingizda tayyor xat oçadi. Oçilmasa, yozing:","Тугма электрон почта дастурингизда тайёр хат очади. Очилмаса, ёзинг:","Кнопка откроет готовое письмо в вашей почтовой программе. Если не открылось, напишите:","The button opens a ready email in your mail app. If it does not open, write to:")} <a href="mailto:sobirbek@gmail.com">sobirbek@gmail.com</a></p>
<script>(function(){{var topic=document.getElementById("contrib-topic"),bio=document.getElementById("bio-fields"),oth=document.getElementById("other-fields"),form=document.getElementById("contrib-form");
function sync(){{var isBio=topic.value==="shaxs";bio.hidden=!isBio;oth.hidden=isBio;
 bio.querySelectorAll("textarea").forEach(function(t){{t.required=isBio;}});
 oth.querySelectorAll("textarea").forEach(function(t){{t.required=!isBio;}});}}
topic.addEventListener("change",sync);sync();
document.getElementById("contrib-email2").addEventListener("click",function(){{
 if(!form.reportValidity())return;
 var d=new FormData(form),g=function(k){{return String(d.get(k)||"").trim();}};
 var label=topic.options[topic.selectedIndex].text;
 var lines=[label+": "+g("name"),g("territory")+(g("settlement")?", "+g("settlement"):"")];
 if(topic.value==="shaxs"){{lines.push((g("birth_year")?g("birth_year")+" · ":"")+g("field"),"",g("biography"),"",g("achievements"));}}
 else{{lines.push("",g("description"));}}
 lines.push("",g("sources"));if(g("suggester"))lines.push("",g("suggester"));
 location.href="mailto:sobirbek@gmail.com?subject="+encodeURIComponent(label+": "+g("name"))+"&body="+encodeURIComponent(lines.join("\n"));}});}})();</script>"""
        donate = f"""
<section style="background:linear-gradient(135deg,#164E43,#287664);color:#FAF9F6;border-radius:24px;padding:44px 28px;text-align:center;margin:36px 0;box-shadow:0 18px 40px rgba(22,78,67,.25)">
<div style="letter-spacing:4px;color:#E8C98A;font-size:12px">✦ SURXON VOHASI ✦</div>
<h2 style="color:#FAF9F6;font-size:30px;margin:14px 0 12px">{self.L(lang,"Surxon tarixini kelajak avlodlarga birga yetkazaylik!","Сурхон тарихини келажак авлодларга бирга етказайлик!","Передадим историю Сурхана будущим поколениям вместе!","Let us pass Surkhan's history to future generations together!")}</h2>
<p style="max-width:620px;margin:0 auto 12px;line-height:1.65;opacity:.94">{self.L(lang,"Har bir tarjimai hol, har bir surat va har bir hikoya ortida soatlab izlaniş, manbalarni örganiş va maşaqqatli mehnat mujassam.","Ҳар бир таржимаи ҳол, ҳар бир сурат ва ҳар бир ҳикоя ортида соатлаб изланиш, манбаларни ўрганиш ва машаққатли меҳнат мужассам.","За каждой биографией, каждой фотографией и каждой историей — часы поисков, изучения источников и кропотливого труда.","Behind every biography, every photograph and every story lie hours of searching, studying sources and painstaking work.")}</p>
<p style="max-width:620px;margin:0 auto 12px;line-height:1.65;opacity:.94">{self.L(lang,"«Surxon vohasi» — yurtimizga bölgan muhabbat va şaxsiy taşabbus asosida yaratilayotgan mustaqil raqamli ensiklopediya.","«Сурхон воҳаси» — юртимизга бўлган муҳаббат ва шахсий ташаббус асосида яратилаётган мустақил рақамли энциклопедия.","«Сурханская долина» — независимая цифровая энциклопедия, создаваемая из любви к родному краю и по личной инициативе.","Surkhan Valley is an independent digital encyclopedia created out of love for our homeland and personal initiative.")}</p>
<p style="max-width:620px;margin:0 auto;line-height:1.65;opacity:.94">{self.L(lang,"Agar uşbu mehnatni qadrlasangiz, loyihani moliyaviy qöllab-quvvatlang. Sizning kömagingiz hali örganilmagan tarix sahifalarini oçişga, unutilayotgan nomlarni tiklaşga va vohamizning boy merosini asrab qolişga xizmat qiladi.","Агар ушбу меҳнатни қадрласангиз, лойиҳани молиявий қўллаб-қувватланг. Сизнинг кўмагингиз ҳали ўрганилмаган тарих саҳифаларини очишга, унутилаётган номларни тиклашга ва воҳамизнинг бой меросини асраб қолишга хизмат қилади.","Если вы цените этот труд, поддержите проект финансово. Ваша помощь послужит открытию ещё не изученных страниц истории, восстановлению забываемых имён и сохранению богатого наследия нашей долины.","If you value this work, please support the project financially. Your help will open still-unstudied pages of history, restore names being forgotten, and preserve our valley's rich heritage.")}</p>
<div style="display:flex;gap:10px;justify-content:center;flex-wrap:wrap;margin:22px 0 6px">
<span style="background:rgba(255,255,255,.12);border-radius:999px;padding:6px 16px">{len(self.atlas)} {self.L(lang,"tarjimai hol","таржимаи ҳол","биографий","biographies")}</span>
<span style="background:rgba(255,255,255,.12);border-radius:999px;padding:6px 16px">{len(self.monuments)} {self.L(lang,"maskan","маскан","мест","sights")}</span>
<span style="background:rgba(255,255,255,.12);border-radius:999px;padding:6px 16px">{len(self.mahallas)} {self.L(lang,"mahalla","маҳалла","махалли","mahallas")}</span></div>
<div style="display:inline-block;background:rgba(255,255,255,.08);border:1px solid #B08D57;border-radius:18px;padding:24px 38px;margin-top:18px;max-width:100%;box-sizing:border-box">
<div style="font-family:monospace;font-size:clamp(17px,5vw,24px);letter-spacing:2px;white-space:nowrap">4067 0700 2780 3696</div>
<div style="margin-top:6px;opacity:.85">Shukurov S.</div>
<button type="button" id="donate-copy" style="background:#B08D57;color:#164E43;font-weight:bold;border:0;border-radius:999px;padding:12px 34px;margin-top:14px;cursor:pointer;font-size:16px">{self.L(lang,"Loyihani qöllab-quvvatlaş","Лойиҳани қўллаб-қувватлаш","Поддержать проект","Support the project")}</button>
<p class="small" style="opacity:.8;margin:10px 0 0">{self.L(lang,"Tugma karta raqamini nusxalaydi","Тугма карта рақамини нусхалайди","Кнопка копирует номер карты","The button copies the card number")}</p>
<p class="small" id="donate-msg" aria-live="polite" style="margin:6px 0 0"></p>
</div>
<p style="font-size:14px;opacity:.85;margin-top:18px"><em>{self.L(lang,"Bugungi hissangiz — ertangi avlodlarga qoladigan meros.","Бугунги ҳиссангиз — эртанги авлодларга қоладиган мерос.","Ваш сегодняшний вклад — наследие, которое останется будущим поколениям.","Your contribution today is a legacy for tomorrow's generations.")}</em></p>
</section>
<script>(function(){{var b=document.getElementById("donate-copy"),m=document.getElementById("donate-msg");
b.addEventListener("click",function(){{var done=function(){{m.textContent="{self.L(lang,"Karta raqami nusxalandi ✓","Карта рақами нусхаланди ✓","Номер карты скопирован ✓","Card number copied ✓")}";}};
var fail=function(){{m.textContent="4067070027803696";}};
if(navigator.clipboard&&navigator.clipboard.writeText){{navigator.clipboard.writeText("4067070027803696").then(done,fail);}}else{{fail();}}}});}})();</script>
"""
        self.page(lang, "hissa/", "Hissa qöşiş", body + donate)

    def nominate(self, lang):
        body = f"""
<h1 class="centre">{esc(UI['nominate'][lang])}</h1>
<p class="centre">{self.L(lang,"Şakl matn faylini qurilmangizda saqlaydi. Uni tahririyatga özingiz yuborişingiz mumkin.","Шакл матн файлини қурилмангизда сақлайди. Уни таҳририятга ўзингиз юборишингиз мумкин.","Форма создаёт текстовый файл на вашем устройстве. Вы можете отправить его в редакцию самостоятельно.","This form saves a text file on your device. You can send the file to the editors yourself.")}</p>
<form class="filters" id="nominate-form">
<label>{self.L(lang,"Ism","Исм","Имя","Name")}<input name="name" required></label>
<label>{self.L(lang,"Hudud","Ҳудуд","Территория","Area")}<select name="territory">{''.join(f'<option>{esc(t["name"][lang])}</option>' for t in self.territories)}</select></label>
<label>{self.L(lang,"Soha","Соҳа","Сфера","Field")}<input name="field"></label>
<label>{self.L(lang,"Manba havolasi","Манба ҳаволаси","Ссылка на источник","Source URL")}<input name="source" type="url"></label>
<label>{self.L(lang,"Izoh","Изоҳ","Примечание","Note")}<textarea name="note" rows="4"></textarea></label>
<button type="submit">{self.L(lang,"Faylni yuklab oliş","Файлни юклаб олиш","Скачать файл","Download file")}</button></form>"""
        self.page(lang, "nomzod/", UI["nominate"][lang], body, current="")

if __name__ == "__main__":
    Site().build()
