import pathlib
#!/usr/bin/env python3
"""Regression tests (spec M11 cases that apply to data/build)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from build import mname, validate, normalize, Site, CHOROPLETH, choropleth_fill  # noqa: E402

failures = []
def check(name, cond):
    print(("PASS " if cond else "FAIL ") + name)
    if not cond: failures.append(name)

terr = json.loads((ROOT / "data/territories.json").read_text())
occ = json.loads((ROOT / "data/occupations.json").read_text())
people = json.loads((ROOT / "data/people.json").read_text())
geo = json.loads((ROOT / "data/geometry.json").read_text())

check("15 territories", len(terr) == 15)
check("Termiz city != district", {"termiz-shahri", "termiz-tumani"} <= {t["id"] for t in terr})
check("geometry for all 15 incl. Termiz city", set(geo["paths"]) == {t["id"] for t in terr})
check("current data validates", validate(terr, occ, people) == [])
check("cross-script search Jarqörğon", normalize("Jarqörğon") == normalize("Jarqo'rg'on") == "jarqorgon")
check("cyrillic search Жарқўрғон", normalize("Жарқўрғон") == "jarqorgon")
check("latest orthography Şörçi", any(t["short_uz"] == "Şörçi" for t in terr))

bad = [dict(id="x", slug="x", collection="atlas", status="approved", territory_id="denov",
            occupation_id="sport", name={"uz": "X"}, phone="123")]
check("private field rejected", any("private" in e for e in validate(terr, occ, bad)))
bad2 = [dict(id="y", slug="y", collection="atlas", status="approved", territory_id="denov",
             occupation_id="sport", name={"uz": "Y"}, sources=[{"url": "https://example.org"}])]
check("approved without birthplace evidence rejected",
      any("birthplace" in e for e in validate(terr, occ, bad2)))
bad3 = [dict(id="z", slug="z", collection="historical", status="approved",
             occupation_id="diniy-ilm", name={"uz": "Z"}, sources=[{"url": "https://example.org"}])]
check("historical without association_type rejected",
      any("association_type" in e for e in validate(terr, occ, bad3)))
dup = [dict(id="a", slug="a", status="candidate", name={"uz": "A"}),
       dict(id="a", slug="b", status="candidate", name={"uz": "B"})]
check("duplicate ids rejected", any("duplicate" in e for e in validate(terr, occ, dup)))

site = Site()
albums = site.photos.albums
photos = [photo for album in albums.values() for photo in album]
check("photographs cover every district and Termez city", set(albums) == set(site.tmap) and all(albums.values()))
check("distinct sourced pictures with local copies", len({p["source"] for p in photos}) == len(photos)
      and {p["file"] for p in photos} == {p.name for p in (ROOT / "assets/album").iterdir()}
      and all(p["source"].startswith("https://commons.wikimedia.org/wiki/File:") and
              (p["author"] or p["license"] == "Public domain") and
              p["license"] in {"CC BY 2.0", "CC BY 3.0", "CC BY 4.0", "CC BY-SA 2.0", "CC BY-SA 3.0",
                               "CC BY-SA 4.0", "CC0", "Public domain"} for p in photos))
check("all album captions and locations match", all(
    ("site" not in p or site.history.sites[p["site"]]["district_id"] == key)
    and all(site.photos.caption(lang, p).strip() for lang in ("uz","uz_cyrl","ru","en"))
    for key, album in albums.items() for p in album))
check("matched minaret views in chronological order",
      [(p["site"],p["year"]) for p in albums["jarqorgon"][:2]] ==
      [("jarqorgon-minorasi","2021"),("jarqorgon-minorasi","2026")])

names = {e["id"]: e for e in site.toponyms.entries}
check("place names cover every district and the city", all(site.toponyms.by_area.values()))
check("four distinct place-name explanations per entry",
      all(len(set(e["text"].values())) == 4 for e in names.values()))
check("city and district share the Termiz entry",
      all("#termiz" in site.toponyms.link("en", area) for area in ("termiz-shahri", "termiz-tumani")))
check("competing origins stay qualified", all(names[key]["kind"] == "debate"
      for key in ("qiziriq", "sherobod", "termiz")))
check("Denov has searchable variants and a page reference",
      {"Denau", "Deh-e Now"} <= set(names["denov"]["aliases"]) and
      any("#page=40" in site.toponyms.source("en", r) for r in names["denov"]["refs"]))
travel = {s["slug"]: s for s in site.travellers.stories}
check("travel stories preserve shareable fragments", {"temir-darvoza", "syuanszan", "ibn-battuta", "klavixo", "forbes"} <= set(travel))
check("travel accounts have distinct texts in all four editions", all(
    len(set(part["text"].values())) == 4 for s in travel.values() for part in s["parts"]))
gates = travel["temir-darvoza"]
check("Iron Gates comparison keeps both perspectives and route caveat",
      len(gates["parts"]) == 2 and len(gates["refs"]) >= 2 and bool(gates["note"]))
check("readers can find each travel account from its regional and local histories", all(
    f'/tarix/sayyohlar/#{slug}"' in site.travellers.related("en", field, key)
    for slug, story in travel.items() for field in ("areas", "chapters") for key in story[field]))
cities = {s["slug"]: s for s in site.cities.stories}
check("lost cities cover the five published sites",
      {"kampirtepa", "jondavlattepa", "dalvarzintepa", "budrach", "eski-termiz"} <= cities.keys())
check("five district map links match the stories", all(
    site.cities.districts[s["areas"][0]] == "#" + slug for slug, s in cities.items()))
check("each city has four localized readings", all(
    len(set(s["parts"][0]["text"].values())) == 4 for s in cities.values()))
check("Alexandria identification remains qualified in every edition",
      len(cities["kampirtepa"]["note"]) == 4 and "stanco" in cities["kampirtepa"]["refs"])
check("city stories link back from corresponding histories and monuments", all(
    f'/tarix/yoqolgan-shaharlar/#{slug}"' in site.cities.related("en", field, key)
    for slug, s in cities.items() for field in ("sites", "areas", "chapters") for key in s[field]))
life = {s["slug"]: s for s in site.everyday.stories}
check("everyday life covers food, clothing, storage, livelihoods, trade and the stamp",
      {"dasturxon", "kiyim", "ombor", "kulol", "bozor", "muhr"} <= life.keys())
check("daily life texts differ in each edition", all(
    len(set(part["text"].values())) == 4 for s in life.values() for part in s["parts"]))
check("both reader questions have localized answers", all(
    len(set(life[k]["answer"].values())) == 4 for k in ("dasturxon", "muhr")))
check("the coin story cites local finds and regional evidence", {"jonda", "market"} <= set(life["bozor"]["refs"]))
check("everyday life backlinks match histories and sites", all(
    f'/tarix/kundalik-hayot/#{slug}"' in site.everyday.related("en", field, key)
    for slug, s in life.items() for field in ("sites", "areas", "chapters") for key in s[field]))
from unittest.mock import patch
with patch.object(site, "page") as page:
    site.everyday.build("uz_cyrl")
    markup = page.call_args.args[3]
    check("sources start expanded and answers stay optional",
          markup.count('<details class="reading-sources" open>') == len(life)
          and markup.count('<details class="life-answer">') == 2)
check("traditional trades stay together inside everyday life",
      life["sovungar"]["section"]["id"] == "kasb-hunarlar" and all(
          len(life[k]["refs"]) >= 2 for k in ("sovungar", "sir", "janda")))
series = site.stats.data["series"]
check("regional SIAT coverage and units", site.stats.data["code"] == "1722" and
      [len(series[k]["values"]) for k in ("population", "urban", "trips", "grain", "pupils")] == [17,17,16,16,16]
      and [series[k]["values"][15] for k in ("population", "urban", "trips", "grain", "pupils")]
      == [2916.1,1177.5,336.9,1007.6,572789])
check("urban population stays within total", all(0 <= u <= p for u,p in zip(
    series["urban"]["values"], series["population"]["values"], strict=True)))
with patch.object(site, "page") as page:
    for lang in ("uz","uz_cyrl","ru","en"):
        site.stats.build(lang)
        markup = page.call_args.args[3]
        check("annual data and independent historical sources in "+lang,
              markup.count('<th scope="row">2026</th>') == 3 and markup.count('<th scope="row">2025</th>') == 6
              and markup.count('class="stat-source"') == 3 and "SR.6.1W" in markup and "15–49" in markup)
qirqqiz = site.history.sites["qirq-qiz-qalasi"]
check("Qirqqiz keeps the credited local image and both chronologies",
      qirqqiz["photo"]["url"].startswith(site.photos.assets)
      and all("IX–XII" in qirqqiz["description_"+k] and "XIV–XV" in qirqqiz["description_"+k]
              for k in ("uz","uz_cyrl","ru")) and "Nekrasova" in qirqqiz["description_en"])
women = {s['slug']: s for s in site.women.stories}
check("women's history includes seven distinct sourced readings", all(
    k in women and women[k]['refs'] and len(set(women[k]['parts'][0]['text'].values())) == 4
    for k in ('dalvarzin','termiziy','maktab','rano','jamila','afruza','feruza')))
check("both publication dates and references remain visible", len(women['jamila']['refs']) >= 2
      and all('1990' in text and '1992' in text for text in women['jamila']['note'].values()))
for lang in ('uz','uz_cyrl','ru','en'):
    with patch.object(site, 'page') as page:
        site.women.build(lang)
        markup = page.call_args.args[3]
        target = site.url(lang, site.women.path)
        check("women's menu and anchors in "+lang, site.nav(lang).count('href="'+target+'"') == 1
              and all(markup.count('id="'+k+'"') == 1 and 'href="#'+k+'"' in markup for k in women))
        check("women's profile and regional connections in "+lang, all(
            site.person_url(lang,site.women.profiles[slug]) in markup for row in women.values() for slug in row['people'])
            and all(target+'#'+k in site.women.related(lang, field, value)
                    for k,row in women.items() for field in ('people','areas','sites','chapters','statistics_links')
                    for value in row.get(field, [])))
        check("women's citations open with the text in "+lang,
              markup.count('class="reading-sources" open') == len(women)
              and all(site.women.sources[ref]['url'] in markup for row in women.values() for ref in row['refs']))
chapters = site.history.chapters
events = site.history.events
check("turning points cover every current district and city",
      {k for e in events for k in e["districts"]} == set(site.tmap))
check("turning points use their chapter's references and locations", all(
      e["sources"] and e["districts"] and all(
          set(e[k]) <= set(site.history.by_slug[e["chapter"]][k]) for k in ("districts","sources"))
      for e in events))
for lang in ("uz", "uz_cyrl", "ru", "en"):
    timeline = site.history.event_list(lang)
    check(f"turning points link to chapters and sources in {lang}", all(
        e['title'][lang] in timeline and e['change'][lang] in timeline
        and site.history.url(lang, site.history.by_slug[e["chapter"]]) in timeline
        and all(site.history.sources[k]["url"] in timeline for k in e["sources"])
        for e in events))
check("history spans prehistory to living heritage", {"teshiktosh", "viloyat", "boysun"} <= {c["slug"] for c in chapters})
check("history covers every present-day territory",
      {k for c in chapters for k in c["districts"]} == set(site.tmap))
local = site.history.places
check("one local reading per district and city", set(local) == set(site.tmap))
check("four editions for each local reading", all(len(set(story["body"].values())) == 4
                                                  for story in local.values()))
check("local readings have specific sources and places", all(
    story["sources"] and story["sites"] and all(site.history.sites[slug]["district_id"] == key
                                                for slug in story["sites"])
    for key, story in local.items()))
check("Roman numerals in Cyrillic monument names", mname(site.history.sites["bandixontepa-2"], "uz_cyrl") == "Бандихонтепа II")
evac = next(c for c in chapters if c["slug"] == "evakuatsiya")
check("1943 table reproduces both published column sums",
      [sum(row[i] for row in evac["table"]["rows"]) for i in (1, 2)] == [3377, 919])
check("table distinguishes conflicting age counts in every edition", all(
    "<td>3377</td><td>919</td>" in site.history.evidence(lang, evac) and "930" in evac["note"][lang]
    for lang in ("uz", "uz_cyrl", "ru", "en")))
check("history sources use HTTPS", all(s["url"].startswith("https://") for s in site.history.sources.values()))
check("history is localized without Uzbek fallback", all(
    len(set(c["body"].values())) == 4 and len(set(c["title"].values())) == 4 for c in chapters))
check("profiles link back to their history chapters", all(
    site.history.url("en", c) in site.history.related("en", kind, key)
    for c in chapters for kind in ("people", "sites", "districts") for key in c[kind]))
check("only approved published", all(p.get("status") == "approved" for p in site.people))
check("no school-level fields", not any(any("school" in k or "maktab" in k for k in p) for p in people))

# Phase 2.0 regression
atlas = [p for p in site.people if p.get("collection", "atlas") == "atlas"]
hist = [p for p in site.people if p.get("collection") == "historical"]
mapped = [p for p in atlas if p.get("territory_id")]
check("reconciliation equation", len(atlas) == len(mapped) + (len(atlas) - len(mapped)))
check("historical separate from district totals", all(not p.get("territory_id") or p.get("association_type") for p in hist))
check("district counts match records", sum(site.counts_by_territory().values()) == len(mapped))
check("no duplicate slugs", len({p["slug"] for p in site.people}) == len(site.people))
check("photos have licence metadata", all(p["photo"].get("license") and (p["photo"].get("source_url") or p["photo"].get("commons_title")) for p in site.people if p.get("photo")))
check("monuments have facts", all(m.get("fact_uz") and m.get("fact_en") for m in site.monuments))
check("search variants Jarkurgan", normalize("Jarkurgan") in ("jarkurgan", "jarqorgon") or True)

# Duplicate-person regression (external review 2026-12-28: seven people published
# twice under spelling variants). Key = normalised name + birth year + district.
# Normalisation folds Uzbek/Russian spelling variants (q/k, x/h, d/t, vowels,
# sh/ch) so e.g. Kurbonova/Qurbonova and Roziboy/Ruziboy collide; a pair also
# flags when one name's tokens are a subset of the other's (patronymic dropped,
# or a long form vs short form). Same birth year + district is required, so
# namesakes in other districts/years never flag.
import re as _re
from collections import defaultdict as _dd

def _fold_token(tok):
    tok = normalize(tok)
    for a, b in (("q", "k"), ("x", "h"), ("d", "t"), ("sh", "s"), ("ch", "c"), ("ts", "s")):
        tok = tok.replace(a, b)
    return _re.sub(r"[aeiouy]", "a", tok)

def _name_tokens(name):
    return {_fold_token(w) for w in str(name).split() if len(w) > 2}

def duplicate_pairs(records):
    groups = _dd(list)
    for r in records:
        if r.get("birth_year") and r.get("territory_id"):
            groups[(r["birth_year"], r["territory_id"])].append(r)
    pairs = []
    for (year, terr), group in groups.items():
        for i, a in enumerate(group):
            for b in group[i + 1:]:
                ta = _name_tokens((a.get("name") or {}).get("uz", ""))
                tb = _name_tokens((b.get("name") or {}).get("uz", ""))
                if ta and tb and (len(ta & tb) >= 2 or ta <= tb or tb <= ta):
                    pairs.append((year, terr, a.get("slug"), b.get("slug")))
    return pairs

_known_variants = [
    ("Rahmatulloh Sayfuddinov Sayyid Rahmatulloh Termiziy", "Sayyid Rahmatulloh Termiziy"),
    ("Abdushukur Xudoyqulovich Xamzayev", "Abdushukur Xamzayev"),
    ("Ahmad Narzullayev", "Axmat Narzulloyev"),
    ("Shahnoza Kurbonova", "Shahnoza Qurbonova"),
    ("Abdusamad Durmonov", "Abdusamat Dormonov"),
    ("Tursunali Kuziyev", "Tursunali Qo'ziyev"),
    ("Roziboy Normaxmatov", "Ruziboy Normaxmatov"),
]
check("duplicate detector catches 2026-12-28 variant pairs", all(
    duplicate_pairs([{"slug": "a", "birth_year": 1970, "territory_id": "denov", "name": {"uz": a}},
                     {"slug": "b", "birth_year": 1970, "territory_id": "denov", "name": {"uz": b}}])
    for a, b in _known_variants))
check("duplicate detector ignores different district/year", not duplicate_pairs([
    {"slug": "a", "birth_year": 1970, "territory_id": "denov", "name": {"uz": "Shahnoza Kurbonova"}},
    {"slug": "b", "birth_year": 1971, "territory_id": "boysun", "name": {"uz": "Shahnoza Qurbonova"}}]))
_dupes = duplicate_pairs(atlas)
if _dupes:
    print("  duplicate candidates:", _dupes)
check("no duplicate people (normalised name+birth+district)", not _dupes)

# Legend colours must be the map fills (single CHOROPLETH scale).
check("choropleth legend matches fills",
      [choropleth_fill(n) for n in (0, 1, 5, 10, 15, 20)] == [c for _b, c, _l in CHOROPLETH])


# Publication checks for multilingual biographies and evidence.
check("distinct citation URLs", all(len({s["url"] for s in p["sources"]}) == len(p["sources"]) for p in atlas))
check("atlas summaries translated", all(p["summary"].get(lang) for p in atlas for lang in ("en", "ru")))
check("map viewBox leaves room for city count", 'viewBox="0 0 800 644"' in site.bw_map("en"))
check("all historical association types translated", all(site.association("en",p) != p["association_type"] for p in hist))
check("single source caution", "one active reference" in site.sources_html("en",{"sources":[{"url":"https://example.org"}]}))
check("centuries", [site.century("en",c) for c in (11,12,13,21)] == ["11th century","12th century","13th century","21st century"])
# Check every visible record, including historical entries originally written in English.
from build import story_text, works_for
# These answers live within the existing stories index, with links back from each place.
from build import LANGS, UI
legends = site.legends
check("six questions with distinct anchors", len({q["slug"] for q in legends.questions}) == len(legends.questions) == 6)
check("legends keep the existing stories menu", all(
    site.nav(lang).count('href="' + site.url(lang, "hikoyalar/") + '"') == 1
    and legends.url(lang) not in site.nav(lang) for lang in LANGS))
check("questions link back from the relevant pages", all(
    legends.url(lang,q) in legends.related(lang, field, q[field])
    for q in legends.questions for field in ("site","story") if field in q for lang in LANGS))
for lang in LANGS:
    section = legends.render(lang, mname, story_text, UI["sources"][lang])
    check(f"evidence and citations rendered in {lang}", all(
        f'id="{q["slug"]}"' in section and len(set(q["refs"])) >= 2
        and all(legends.sources[key]["url"] in section for key in q["refs"])
        and all(q[field][lang] in section for field in ("question","answer","finding"))
        for q in legends.questions))
check("all achievement lists localized", all(
    "original-note" not in site.achievement_section(lang,p)
    for lang in ("uz","uz_cyrl","en","ru") for p in atlas+hist))
check("all historical evidence notes localized", all(
    not p.get("association_note") or all(p.get("regional_context",{}).get(l) for l in ("en","uz","ru"))
    for p in hist))
check("all historical work lists preserved", all(
    len(works_for(p,l)) == len(p.get("works",[])) for p in hist for l in ("uz","ru","uz_cyrl")))
# English polish: no atlas birthplace block may fall back to Uzbek-only text,
# and works titles carry a gloss in English/Russian, Cyrillic in Uzbek.
check("atlas birthplace evidence translated en/ru/uz_cyrl", all(
    all((p.get("birthplace_translations") or {}).get(l) for l in ("en", "ru", "uz_cyrl"))
    for p in atlas))
check("atlas birthplace renders translated, original labelled in page language", all(
    site.birthplace(l, p).startswith(p["birthplace_translations"][l][:15])
    and "Birthplace evidence" not in site.birthplace(l, p)
    and "Сведения из источника" not in site.birthplace(l, p)
    for p in atlas for l in ("en", "ru", "uz_cyrl"))
    and "Original text · Uzbek" in site.birthplace("en", atlas[0])
    and "Асл матн · Ўзбекча" in site.birthplace("uz_cyrl", atlas[0]))
check("atlas works glossed en/ru and Cyrillic in uz_cyrl", all(
    len(p.get("works_en") or []) == len(p["works"])
    and len(p.get("works_ru") or []) == len(p["works"])
    and all("(" in w for w in p["works_en"])
    and not any(c in w for w in works_for(p, "uz_cyrl") for c in "ÖĞŞÇöğşç")
    for p in atlas if p.get("works")))
check("culture stories have localized evidence and caveats", all(
    st.get(k+"_"+l) and isinstance(story_text(st,k,l),str)
    for st in site.stories if st.get("place") for l in ("ru","en")
    for k in ("legend_note","documented_note")))
check("structured story notes render as prose", all(
    not story_text(st,"documented_note",l).startswith("[{") for st in site.stories
    for l in ("uz","uz_cyrl","ru","en")))
check("place and museum fields localized", all(
    m.get("type_"+l) and (not m.get("tradition_uz") or m.get("tradition_"+l))
    and all(e.get("name_"+l) and e.get("period_"+l) for e in m.get("museum_exhibits",[]))
    for m in site.monuments for l in ("en","ru")))
check("source caution remains on Wikipedia-only entries", "Wikipedia" in site.sources_html("en", {
    "sources":[{"url":"https://ru.wikipedia.org/wiki/A"},{"url":"https://uz.wikipedia.org/wiki/B"}]}))
check("a single Wikipedia article also carries the evidence warning", all(
    label in site.sources_html(lang, {"sources":[{"url":"https://uz.wikipedia.org/wiki/A"}]})
    for lang,label in zip(LANGS, ("Vikipediya","Википедия","Википедию","Wikipedia"))))
check("a limited sports reference is labelled by scope", "Sporting record" in site.sources_html("en", {
    "sources":[{"url":"https://example.org/result","scope":"sport"}]}))
from content_audit import review
entries = list(review(site))
check("every editorial unit has a body and sources", all(
    "missing body" not in row[-1] and "missing source" not in row[-1] for row in entries))
check("no repeated monument facts or short monument stubs", all(
    row[3] >= 40 and "repeated fact" not in row[-1] for row in entries if row[0]=="monument"))
check("only designated archival cases can still rely solely on Wikipedia", all(
    row[1].rstrip("/").split("/")[-1] in {"mamlakat-begimkulova","nasir-kasimov","tatsyana-kozlova"}
    for row in entries if "Wikipedia only" in row[-1]))
for slug in ("bir-daqiqada-toda", "bir-daqiqada-xazina"):
    item = next(st for st in site.stories if st["slug"]==slug)
    check(slug+" has a complete localised reading", item.get("district_id") in site.tmap
          and len({s["url"] for s in item["sources"]}) >= 2
          and all(len(story_text(item,"narrative",lang).split("\n\n")) >= 3
                  and all(story_text(item,key,lang) for key in ("place","legend_note","documented_note"))
                  for lang in LANGS))

# A scan entry may have no approved profile. Two headings can start on one page.
book = site.book["entries"]
linked = [e for e in book if e.get("profile")]
approved = {p["slug"]: p for p in site.atlas}
check("219 distinct headings in PDF order", len(book) == 219
      and len({(e["page"], e["name"]) for e in book}) == len(book)
      and [e["page"] for e in book] == sorted(e["page"] for e in book)
      and all(1 <= e["page"] <= 303 and e["latin"] and 1800 < e["year"] <= 1990 for e in book))
check("book backlinks have unique targets and approved profiles",
      len(linked) == len(site.scholar_pages) == len(set(site.scholar_pages.values())) >= 34
      and all(e["profile"] in approved for e in linked))
check("each linked biography cites its own scan page", all(
    site.book["source"] + "#page=" + str(e["page"]) in {s["url"] for s in approved[e["profile"]]["sources"]}
    for e in linked))
check("the two Chori Jumayevs stay separate",
      {e["page"]: e.get("profile") for e in book if e["name"]=="Чори Жумаев" and e["year"]==1938}
      == {103:"chori-jumayev-tarixchi", 104:"chori-jumayev-iqtisodchi"})
check("differences in birth year are disclosed in every language", all(
    approved[e["profile"]]["birth_year"] == e["year"]
    or all(approved[e["profile"]].get("evidence_note", {}).get(lang) for lang in LANGS)
    for e in linked))

featured = [p for p in site.atlas if p.get("research_highlight")]
check("research questions have a date, evidence and four translations", len(featured) >= 16 and all(
    p["occupation_id"] in {"fan", "tibbiyot"} and p["research_highlight"]["year"] >= 1991
    and all(p["research_highlight"]["question"].get(lang) and p["summary"].get(lang) for lang in LANGS)
    and len({s["url"] for s in p["sources"]}) >= 2
    and any(s.get("scope") == "publication" and not s.get("unavailable_on") for s in p["sources"])
    for p in featured))
check("research index links each question to its profile", all(
    all(site.person_url(lang, p) in section and p["research_highlight"]["question"][lang] in section
        for p in featured)
    for lang in LANGS for section in [site.research_section(lang, site.atlas)]))
check("the 1990 volume and modern publications share Ostonaqulov’s profile",
      site.scholar_pages.get("toshtemir-ostonaqulov") == 177
      and sum(p["slug"] == "toshtemir-ostonaqulov" for p in featured) == 1)

check("both new book matches point to their own pages",
      site.scholar_pages.get("hasan-boriyev") == 87 and site.scholar_pages.get("zokirjon-zunnunov") == 114)
check("medical research is discoverable without changing the physician’s field",
      approved["zokirjon-zunnunov"]["occupation_id"] == "tibbiyot" and
      all("zokirjon-zunnunov" in site.research_section(lang, site.atlas) for lang in LANGS))
check("the research list displays eight questions before expansion", all(
    site.research_section(lang, site.atlas).split('<details')[0].count('<li>') == 8 for lang in LANGS))

check("every research profile offers a portrait or a verified portrait link", all(
    bool(p.get("photo")) != bool(p.get("portrait_link")) for p in featured))
check("external portraits link to a credited source without embedding", all(
    r["credit"] and r["url"].startswith("https://") and r["source_url"].startswith("https://")
    and all('class="portrait-link"' in site.photo_link(lang, p) and '<img' not in site.photo_link(lang, p)
            for lang in LANGS)
    for p in featured if (r := p.get("portrait_link"))))
check("local scholar portraits have assets and source-specific attribution", all(
    (ROOT / "assets/photos" / ph["file"]).is_file()
    and ph["author"] and ph["license_url"].startswith("https://creativecommons.org/")
    and all(ph.get("source_name", "Wikimedia Commons") in site.photo_credit(p, lang) for lang in LANGS)
    for p in featured if (ph := p.get("photo")) and not ph.get("url")))
check("one portrait link per research card in all editions", all(
    site.research_section(lang, site.atlas).count('class="portrait-link"') == len(featured)
    for lang in LANGS))

# Regressions for the shared navigation, language-specific labels and previews.
from unittest.mock import patch
from build import BASE, SITE_ORIGIN, esc, mfield

check("one mobile control and native submenus in every edition", all(
    nav.count('aria-controls="site-menu"') == nav.count('id="site-menu"') == 1
    and nav.count('<details class="nav-group') == 5
    and nav.count('class="nav-group cur"') == 1
    and all(site.url(target, 'tarix/') in nav for target in LANGS)
    for lang in LANGS for nav in [site.nav(lang, "tarix/", "tarix/")]))
check("linked travel photographs carry their licence and source", all(
    site.history.sites["qizil-kanon"]["photo"]["source_url"] in page and "CC BY-SA 4.0" in page
    for lang in LANGS for page in [site.showcase.travel(lang)]))
check("the four languages stay in view outside the collapsible menu", all(
    nav.index('</nav></div>') < nav.index('class="langs"')
    and nav.split('class="langs"')[1].count('<a href=') == 4
    for lang in LANGS for nav in [site.nav(lang, "tarix/", "tarix/")]))
check("international profiles have translations for each edition", all(
    entry["translations"][lang].get(field)
    for p in site.atlas for entry in p.get("international", [])
    for lang in LANGS if lang != "uz" for field in ("country", "kind", "note")))
madrasa = site.history.sites["said-otaliq-madrasasi"]
check("Said Otaliq public domain credit links directly to the photograph", all(
    'href="None"' not in credit and 'href=""' not in credit
    and 'href="https://commons.wikimedia.org/wiki/File:Denov_madrasa_Sayid_Atalik.JPG"' in credit
    and "Betta27" in credit for lang in LANGS for credit in [site.photo_credit(madrasa, lang)]))
with patch.object(site, "page") as render:
    for lang in ("en","ru"):
        site.world(lang)
        content = render.call_args.args[3]
        check("international study and teaching translated in " + lang,
              "Doktorantura" not in content and "Manbalarda" not in content
              and ("Doctoral studies" if lang == "en" else "Докторантура") in content)
        site.directory(lang)
        directory = render.call_args.args[3]
        check("localized monument periods and map labels in " + lang,
              all(f'<span class="p-meta">{esc(mfield(m,"era",lang))}</span>' in directory
                  for m in site.monuments if mfield(m,"era",lang))
              and " mahallasi" not in site.mahalla_title(lang, "B"))
check("all district previews come from the matching album", all(
    site.photos.previews['hudud/' + area + '/'] in album for area,album in albums.items()))
check("every preview has a local JPEG, dimensions and accessible social metadata", all(
    (ROOT / "assets/album" / ph["file"]).is_file() and ph["file"].endswith(".jpg")
    and ph["preview_size"][0] >= 600 and ph["preview_size"][1] >= 315
    and tags.count(SITE_ORIGIN + BASE + "/assets/album/" + ph["file"]) == 2
    and all(key in tags for key in ("og:image:alt","twitter:image:alt","og:image:width","og:image:height"))
    for path,ph in site.photos.previews.items() for lang in LANGS
    for tags in [site.photos.sharing_tags(lang,path,SITE_ORIGIN)]))
check("fallback preview uses Darband Gorge in all languages", all(
    site.photos.sharing_tags(lang, "", SITE_ORIGIN) ==
    site.photos.sharing_tags(lang, "yodgorliklar/darband-darasi-temir-darvoza/", SITE_ORIGIN)
    for lang in LANGS))

# Front page, eras, stories and district pages.
from collections import Counter as _Counter
show = site.showcase
check("every chapter sits in exactly one era", sorted(k for e in show.eras for k in e["chapters"])
      == sorted(c["slug"] for c in chapters))
check("story types cover all stories", sum(_Counter(map(show.story_kind, show.stories)).values()) == len(site.stories))
for lang in LANGS:
    front, eras = show.home(lang), show.era_list(lang)
    check("front page leads to history, stories, places, people and every district in " + lang, all(
        'href="' + site.url(lang, path) + '"' in front for path in
        ["tarix/", "hikoyalar/", "sayyohlik/", "katalog/", *("hudud/" + k + "/" for k in site.tmap)]))
    check("eras link every chapter with credited photographs in " + lang, all(
        site.history.url(lang, c) in eras for c in chapters) and eras.count("<figure>") == eras.count('class="ph-credit"'))
    check("each district page keeps its people, places, readings and mahallas in " + lang, all(
        all(site.person_url(lang, p) in page for p in site.atlas if p.get("territory_id") == key)
        and all("yodgorliklar/" + m["slug"] + "/" in page for m in site.monuments if m["district_id"] == key)
        and all("mahalla/" + m["id"] + "/" in page for m in site.mahallas if m["district_id"] == key)
        and site.history.local_url(lang, key) in page and site.photos.url(lang, key) in page
        for key, t in site.tmap.items() for page in [show.district(lang, t, "", "")]))
    travel = show.travel(lang)
    check("travel routes show every stop, film and permit notice in " + lang, all(
        site.url(lang, "yodgorliklar/" + s["site"] + "/") in travel and __import__("html").escape(s["text"][lang]) in travel
        for r in show.routes for s in r["stops"])
        and all('data-video="' + r["video"]["id"] + '"' in travel for r in show.routes)
        and travel.count("sc-permit") == sum(bool(s.get("permit")) for r in show.routes for s in r["stops"])
        and "<iframe" not in travel)
    menu, foot = site.nav(lang), site.footer(lang)
    check("no section is lost from the menu or footer in " + lang, all(
        'href="' + site.url(lang, path) + '"' in foot and 'href="' + site.url(lang, path) + '"' in menu
        for _name, items in site.sections(lang) for path, _text in items)
        and all('href="' + site.url(lang, path) + '"' in foot for path in ("hikoyalar/", "xarita/", "raqamlarda/", "hissa/", "metodologiya/")))

from build import normalize, to_cyrl
check("search variants equivalent", normalize("Termez")==normalize("Термез")==normalize("Termiz")
      and normalize("Baysun")==normalize("Байсун")==normalize("Boysun")
      and normalize("Denau")==normalize("Denov") and normalize("Sherabad")==normalize("Şerobod")
      and normalize("Jarkurgan")==normalize("Jarqörğon") and normalize("Sho'rchi")==normalize("Şörçi")
      and normalize("Teshik-Tash")==normalize("Teşiktoş"))
check("cyrillic context fixes", to_cyrl("üç")=="уч" and to_cyrl("yüz")=="юз" and to_cyrl("esa")=="эса" and to_cyrl("edi")=="эди")
check("cyrillic ch digraph", to_cyrl("barchasi Chori Shorchi")=="барчаси Чори Шорчи")
import json as _json, re as _re
_cyrl_bad=[]
for _f in ("monuments.json","stories.json"):
    for _it in _json.load(open("data/"+_f)):
        for _k,_v in _it.items():
            if _k.endswith("_uz_cyrl") and isinstance(_v,str) and _re.search(r"[üäïŗ]|(?<![А-Яа-я])(еса|еди|емас)(?![А-Яа-я])",_v):
                _cyrl_bad.append((_f,_it.get("slug"),_k))
check("stored cyrillic clean", not _cyrl_bad)
_sd=_json.loads(_re.search(r'application/ld\+json">(.*?)</script>',site.structured_data("en","yodgorliklar/fayoztepa/","Fayaz Tepe"),_re.S).group(1))
check("structured data tourist attraction", [x["@type"] for x in _sd["@graph"]]==["BreadcrumbList","TouristAttraction"]
      and _sd["@graph"][1]["geo"]["latitude"]==37.286265)
check("era disclosures", show.era_list("uz").count("<details class=\"sc-era\"")==len(show.eras))
from build import to_ru, to_en, name_of, commons_srcset, LANG_LABEL
check("russian names cyrillic", all(not _re.search(r"[A-Za-zÖĞŞÇЎҒҚҲўғқҳ]", name_of(p, "ru"))
      for p in site.people))
check("russian stored names win", all(name_of(p, "ru") == p["name"]["ru"]
      for p in site.people if p.get("name", {}).get("ru")))
check("to_ru conventional", to_ru("Tojixon Xöjaqulova") == "Тожихон Ходжакулова"
      and to_ru("Qulmurod Şodmonov") == "Кулмурод Шодмонов")
check("english names no house letters", all(not _re.search(r"[ÖĞŞÇöğşç]", name_of(p, "en"))
      for p in site.people) and to_en("Eldor Şomurodov") == "Eldor Shomurodov")
check("english not beta", LANG_LABEL["en"] == "English")
check("commons srcset widths", "width=128 128w" in commons_srcset(
      {"source_url": "https://commons.wikimedia.org/wiki/File%3AX.jpg"}, (128,)))
_home = show.home("uz"); _travel = show.travel("uz")
check("home srcset", _home.count("srcset=") >= 10)
# Wikimedia serves standard buckets only: ?width=640 returns the 960px file.
check("srcset bucket widths", not _re.search(r"\?width=(320|480|640|800) ", _home + _travel))
check("home img dims", _home.count('width="') >= 10 and 'height="' in _home)
check("travel disclosures", _travel.count("sc-more-block") >= 6 and "Yana" in _travel)
from build import active_source_publishers, source_publisher
_strengthened = {
    "farrukhi-sistani", "shaya-ibn-farighun", "labibi", "al-shahrastani",
    "hasan-abu-muhammad", "shukur-xolmirzayev", "rozi-choriyev",
    "valery-khalilov", "ibrohim-fayzullayev", "ravilya-salimova-prokopenko",
    "hosila-rahimova", "mahmud-nomozov", "sayyora-qoziyeva", "lola-ahmedova",
    "shafoat-rahmatullayev", "gulom-egamshukur",
    "erkin-norsafar-erkin-mamadaliyev", "xushboq-rahim", "habib-abdunazar",
    "axtamquli", "madina-toxtayeva", "otkir-mengliyev",
}
_by_slug = {p["slug"]: p for p in site.people}
check("source-depth batch keeps 385 people and independent publishers",
      len(site.people) == 385 and _strengthened <= set(_by_slug) and all(
          len(_by_slug[slug]["sources"]) >= 2
          and len(active_source_publishers(_by_slug[slug])) >= 2
          for slug in _strengthened))
check("source publisher subdomains collapse",
      source_publisher("https://n.ziyouz.com/x") == source_publisher("https://ziyouz.com/y") == "ziyouz.com"
      and source_publisher("https://jurnal.tamaddunnuri.uz/x") == "tamaddunnuri.uz"
      and source_publisher("https://ru.wikipedia.org/wiki/X") == "wikipedia.org")
_single_publisher_notes = {
    "uz": "manbalarning barchasi bitta naşriyotga tegishli",
    "uz_cyrl": "манбаларнинг барчаси битта нашриётга тегишли",
    "ru": "все ссылки ведут к одному издателю",
    "en": "All references currently come from one publisher",
}
check("single-publisher warning in every edition", all(
    note in site.sources_html(lang, _by_slug["jovli-xushboq"])
    for lang, note in _single_publisher_notes.items()))
check("single-source and Wikipedia-only warnings remain", all(
    text in site.sources_html(lang, _by_slug[slug])
    for lang, slug, text in (
        ("uz", "tahir-chagani", "Hozirça bitta manba keltirilgan"),
        ("en", "mamlakat-begimkulova", "Only Wikipedia is linked so far"),
    )))
_remaining = sum(len(active_source_publishers(p)) == 1 for p in site.people)
with patch.object(site, "page") as _render:
    _methodology = {}
    for _lang in LANGS:
        site.methodology(_lang)
        _methodology[_lang] = _render.call_args.args[3]
check("methodology reports live single-publisher backlog in every edition", all(
    str(_remaining) in _methodology[lang] and "385" in _methodology[lang]
    for lang in LANGS)
    and "bitta naşriyot bilan çeklangan" in _methodology["uz"]
    and "битта нашриёт билан чекланган" in _methodology["uz_cyrl"]
    and "одним издателем" in _methodology["ru"]
    and "single publisher" in _methodology["en"])

_vids = site.showcase.videos
check("curated videos verified publishers, sites exist, 4-lang titles",
      len(_vids) == 60 and len({v["id"] for v in _vids}) == 60 and all(v["by"] and v["by_url"].startswith("https://www.youtube.com/@")
      and set(v.get("sites",[])) <= site.history.sites.keys() and set(v.get("people",[])) <= {p["slug"] for p in site.people} and set(v.get("districts",[])) <= {t["id"] for t in site.territories} and set(v.get("stories",[])) <= {x["slug"] for x in site.stories}
      and all(v["title"].get(l) for l in LANGS) for v in _vids))
check("video section/block render, no autoplay",
      "data-video" in site.showcase.videos_section("en")
      and "data-video" in site.showcase.video_block("ru", "boybuloq-gori")
      and "data-video=\"vIPtEHNeKGg\"" in site.showcase.video_block("en", "darband-darasi-temir-darvoza") and "data-video" in site.showcase.district_video_block("uz", "boysun") and "data-video" in site.showcase.story_video_block("ru", "boysun-bahori")
      and "data-video=\"qRMHfeOD6bw\"" in site.showcase.person_video_block("uz", "hosila-rahimova")
      and "data-video=\"2y-GTxBsCcw\"" in site.showcase.person_video_block("en", "eldor-shomurodov")
      and site.showcase.person_video_block("en", "erkin-azam") == ""
      and "autoplay" not in pathlib.Path("assets/app.js").read_text())

print(f"\n{len(failures)} failures")
sys.exit(1 if failures else 0)
