# Surxon vohasi — PROJECT_PROGRESS

Updated: 2026-12-27. Owner programme: `~/workspace/user/files/Surxon_vohasi_Muse_AI_0_cqte.md`
plus mandatory addition M07.1 (Buyuk tarixiy siymolar, `/tarixiy-siymolar/`).

## State
- M00 baseline: clean start, no prior project/repo found 2026-12-27. New isolated
  directory `~/workspace/surxon-vohasi/`. No public deployment authorised yet —
  local preview + deployment decision report first.
- Private/public boundary: `research/` = unpublished research notes (never copied
  into `dist/`); `data/people.json` holds records with status; only
  `status:"approved"` records are generated into public HTML/JSON/sitemap
  (explicit allowlist in `src/build.py`). No contact data collected.
- Geography source (read-only reuse): Ochiq Tuman `data/boundary_source.geojson`
  + `data/district_names.json` — candidate research boundaries, not official;
  ODbL (OSM) + HDX COD-AB (CC BY-IGO) + pdlpad/SOATO (CC BY 4.0), attribution
  in site footer/About. Termiz city and Termiz district are separate polygons.
- School-level data excluded entirely (per spec).

## Milestones
- [x] M00 inventory/baseline (clean start)
- [x] M01 Pantheon review (research/pantheon-geography.md) + prototype built, screenshots in docs/screenshots/
- [x] M02 source inventory (docs/SOURCE_REGISTRY.md + research notes)
- [x] M03 geography: 15 territories officially reconfirmed (surxonstat 2026), admin centres,
      ablatives; Bandixon abolished 2010/re-established 2019 caution logged; geometry reused with attribution
- [x] M04 database/evidence/validation (allowlist build, 12 regression tests passing)
- [~] M05 pilot: 15 leads verified -> 6 evidence-checked published, 7 insufficient, 1 rejected
      (convicted official), Mirzo Kenjabek region-only; wave-2 replacement research running
      for 9 empty territories (women/non-officials first); target 30 sourced drafts not yet met
- [x] M06 working atlas: 216 pages, home/map/place/person/occupation/directory from generated data
- [~] M07 literary + international collections live from data (thin until wave 2);
      M07.1 historical: 13 published / 2 ancestral-only held as candidates, century timeline,
      Arabic names, Hijri dates, typed association; B&W Pantheon-style map (/xarita/) with 724 mahallas added 2026-12-27 per Sobir; territory pages carry district-level socio-economic (SIAT via Ochiq Tuman) + eco/climate (PM2.5 ACAG, Sentinel-2 vegetation, LST, water deficit, GHSL built-up) cards, mahalla pages (724x4) link to Ochiq Mahalla, values labelled district-level never mahalla
- [~] M08 4-language UI, cross-script search, shareable filter URLs; keyboard/mobile checked via
      screenshots; full WCAG audit pending
- [ ] M09 expansion (300/100 targets measured in docs/COVERAGE.md, not manufactured)
- [x] M10 corrections/privacy workflow documented; nomination = local draft only, no collection
- [ ] M11 release: NOT authorised yet; deployment decision with Sobir

## Counts at 2026-12-27
Atlas published 22 (21 district-assigned + 1 region-only; Bandixon/Qiziriq zero), historical 13,
candidates held 19, withdrawn 1. Women published: 4. Wave 3 running (Bandixon/Qiziriq + thin districts).
gov.uz extraction test blocked (403) - retry via approved route.

## Commands
- Build: `python3 src/build.py` → `dist/`
- Test: `python3 -m pytest tests/ -q` (or `python3 tests/run_tests.py`)
- Preview: `python3 -m http.server -d dist 8765`

## Next task
Repo Sobirbe/Surxonim-farzandlari pushed 2026-12-27 (37 atlas + 13 historical, English removed at owner request, Hissa qo'shish contribution section via GitHub issues). LIVE 2026-12-27 at https://sobirbe.github.io/Surxonim-farzandlari/ (workflow added via signed-in browser at Sobir's instruction, Pages source=GitHub Actions, first run failed on timing, second deploy verified 200 on home/xarita/tarixiy-siymolar/hissa/hudud/mahalla/ru/uz-cyrl). Hissa contact: GitHub issue, sobirbek@gmail.com (Sobir approved publishing), or text download. Bandixon still zero. 2026-12-27 later: 104 atlas + 13 historical live, Surxon hikoyalari (13 stories), Tarixiy yodgorliklar (23 monuments), 23 Commons photos, Hissa qo'shish. Wave 7 + historical expansion running.

## Phase 2.0 (2026-12-27)
- 2.1 audit: reports/data_integrity_audit.md + geographic_coverage.json. 168 = 165 mapped + 3 region-only; historical 24 separate.
- 2.2 design tokens: ivory/emerald/bronze palette in style.css.
- 2.3/2.4 choropleth map: emerald scale, name+count labels, legend, mahalla off by default, 3-column layout, district panel (occupations + people), hover/click, hash share.
- 2.5 homepage: search, supporting sentence, Bugungi siymo daily rotation.
- 2.6 district occupation bars. 2.7 Telegram/copy share.
- 2.11 localization: main chrome en/ru/cyrl; audit in research/localization-audit.md; content summaries mostly Uzbek (labelled fallback) — remaining.
- Is'hoq Abdulla: candidate, insufficient recognition.
- Remaining: full summary translation, universal search grouping, Surxondan dunyoga world map, performance/Lighthouse, automated source checks workflow (proposed file), 250 milestone research.

## 2026-12-28 afternoon
368 approved (345 atlas + 23 historical), 58 sights (39 photos), 37 stories. Illustrated pastel map with photo pins + highways; districts background-only there. Colour photos. Declutter: dropdowns/filters/counts/Bugungi siymo/maskans removed. Mahalla Leaflet maps (thin, zoom, satellite) + Aholi/Hududi; district Aholi/Hududi under map. Museum exhibit links on 15 monuments (facts+links only; permission draft for photos). Kun.uz sweep; Polvonzoda published; Töda ğori added. Interactive discovery: Davrlar (century filter), Surxon raqamlarda (district×profession filter), Yo'nalishlar routes, Zamondoshlari, homepage discovery tiles, catalogue breakdown. Wave 22 +12 (Angor/Oltinsoy/Qumqo'rg'on; Bandixon/Qiziriq/Muzrabot honest zero). Photos wave2 +13 people, +8 monuments. Monthly auto-update cron (5th, auto-approve, report after).

## 2026-12-28 — Localization and evidence
- Based on 9dbc15f. 342 atlas records (326 mapped) and 23 historical figures. All atlas summaries have EN and RU text. English marked beta.
- Four-language homepage, map, eras, statistics, routes, profile controls and association labels. Preserved profile paths across language changes. Fixed mahalla fetch and explicit mobile district links.
- Merged six repeated URLs, preserved bibliographic notes, added sources and marked four unavailable references. One-source cautions reflect listed links, not independent verification.
- Achievement translations in data/achievement_translations.json cover 20 full atlas profiles in EN/RU. Remaining 322 need editorial translations. Original text remains expandable. Continue birthplace, historical detail, story and place copy review, link replacement and claim verification.
- Local tests and Pages build (4,936 pages). Chromium checks at 320, 390, 768 and 1440 px.

## 2026-12-28 · Surxon tarixi
- Added 14 short readings in four editions at /tarix/, with a present-day district locator, sources, biography and monument links. /davrlar/ remains the century directory. Original monument introduction retained in data for reference.
- Next editorial work includes deeper Soviet and post-independence social history, district histories and source review. Map highlights show present-day associations only.

## 2026-12-28 · Regional history expansion
- Six further readings on pottery, evacuation, forced resettlement, district changes, the Afghan crossing and the Darband school. The 20 readings now connect all 15 modern territories in four editions.
- The 1943 table follows Yangiboyeva, p. 108. Its under-eight total (919) differs from the narrative (930, ages 1–8). Original archive leaf 45/1/118/21 has not been inspected. The discrepancy remains explicit.

## 2026-12-28 · Local histories
- Added /tarix/hudud/ and 15 place readings across four editions, linked to the history map, filter and district profiles. 20 regional chapters unchanged. Added 19 references.
- Treat each place reading as a short thematic introduction. Full district chronologies and direct archival verification of the wartime discrepancy remain future research.

## 2026-12-28 — Atlas and cultural localization
- Based on 7e6ffcc, including the district readings. EN and RU achievement coverage 342/342 atlas profiles (888 entries, 864 unique strings). All 23 historical profiles have localized contributions. Preserve original creative titles and source citations.
- Localized regional context, disputed dates, works, memorials and legacies. Localized notes on 22 place stories and metadata for 64 sites and 24 museum entries. Fixed six serialized evidence lists.
- Replaced four unavailable references and added supporting sources for two previously single-source profiles. 194 atlas entries still cite one URL. Continue primary-source review. Translated copy does not verify the underlying claims.
- 48 checks passed, 5,084 pages generated. Chromium at 320, 390, 768 and 1440 px. Retain English beta pending editorial review of wording, names and original evidence excerpts.

## 2026-12-28 · Place names
- Added /tarix/joy-nomlari/ in four editions with 21 entries, six sources, cross-script search and links from all 15 local histories and profiles. The collection is selective. Keep proposed origins distinct from word meanings and historical usage.
- 53 checks passed, 5,088 pages generated. Verified local links and tested dictionary search, filters, anchors and language switching in Chromium at 360 and 1,280 px.

## 2026-12-29 · Through travellers’ eyes
- Added five retellings at /tarix/sayyohlar/ in four editions. Links connect the stories to seven history chapters and four local histories. The Iron Gates comparison follows Burton and Iranica for 1404 and notes the conflicting date in the Washington introduction. 1937 dates Forbes’s book.
- 57 checks passed, 5,092 pages built. Checked sitemap, reciprocal chapter links, fragments across languages, source disclosures, and dictionary search at 360 and 1,280 px. Verified the readings work without JS.

## 2026-12-29 · The lost cities of Surkhandarya
- Added /tarix/yoqolgan-shaharlar/ in four editions. Five accounts connect Kampirtepa, Jondavlattepa, Dalvarzintepa, Budrach and Old Termez with their histories and available monument pages. Map links show current districts. The Alexandria identification remains open.
- Shared reading layout and source checks with the travellers section. 62 checks passed and 5,096 pages built. Chromium verified the four editions at 320, 360, 768 and 1,280 px, including keyboard map links, language switching and no-JS reading.

## 2026-12-29 · Everyday life in ancient Surkhandarya
- Added six readings at /tarix/kundalik-hayot/ with sources expanded by default and two optional questions. The bucket exercise illustrates capacity. No local price or daily income is inferred from coin or workshop finds.
- Verified citation links are present for 72 history entries per edition (28 have one reference). This counts references, not independent confirmation of every claim. 68 checks passed and 5,100 pages built. Chromium checked four languages at 320, 360, 768 and 1,280 px, source visibility, deep links, keyboard and no-JS reading.

## 2026-12-29 · Surkhandarya then and now
- /tarix/kecha-va-bugun/ has 84 credited Commons images, 14 district albums and Termez city in all four editions. The 2021/2026 Jarqo‘rg‘on views use a CSS comparison with full-frame links. Other angles stay separate.
- Keep unknown dates blank. The provisional 1907–1908 Denov dating comes from the file description, with no independent archival confirmation. Bandixon has one view so far.
- 72 checks, 5,164 pages. Verified local links, all images, credits, keyboard and no-script fallback in Chromium. Tested at 320, 360, 768 and 1,280 px.

## 2026-12-29 · Legends and evidence
- Six expandable questions at /hikoyalar/#afsona-va-haqiqat in all four editions. Reused Culture → Surkhan Stories, kept all 37 stories, linked from History, six monuments and the Guloyim story. No new menu item or page.
- Separate local tradition, documented evidence and disputed or unconfirmed conclusions. The Sayrob sources give approximate ages. The mausoleum date cannot identify a burial.
- 79 checks, 5,164 pages. Tested question links, language switching, keyboard access, no-script reading and 320–1,280 px layouts.

## 2026-12-29 · Events that changed Surkhandarya
- /tarix/#voqealar switches the history index to 14 events with sources and links to 11 chapters. /tarix/#boblar keeps the full 20 chapters. Topic links live under one disclosure, and Culture → Surkhan Stories stays separate.
- 85 checks, 5,164 pages. Tested both views in all four languages, 15 district/city selections, keyboard, language links, narrow labels at 320–360 px and browsing without scripts. Some original reference providers restrict automated access.

## 2026-12-29 · Expanded history readings
- Four editions. Expanded 15 local histories, 5 chapters, all 5 traveller and 5 lost-city entries, 3 place names and 7 monuments. Qirqqiz separates legend, architecture and competing dates. Albums and century lists now lead into local readings.
- /tarix/kundalik-hayot/#kasb-hunarlar covers soap, pottery and janda. /tarix/raqamlarda/ keeps historical evidence separate from SIAT series (1722, year columns 2010–25 plus 2026 population). The atlas biography counts remain separate.
- 93 checks, 5,168 pages, 2,288 distinct internal targets verified. Compared all five series with SIAT CSVs. Tested 10 pages per edition at 320 and 1,280 px, including keyboard charts, photo loading and article anchors.

## 2026-12-29 · Women in history and content audit
- /tarix/ayollar/ adds seven source-linked readings in four editions. Connected profiles, local histories, sites and regional statistics. Documented the two Izhor dates. Fixed the mobile menu position.
- reports/content_audit.md and reports/content_inventory.csv cover 558 editorial units. Refresh with python src/content_audit.py. Start repairs with the two incomplete Culture stories and six duplicated monument facts.
- 107 checks, 5,172 pages and 5,504 distinct static link targets. Verified menu, focus, anchors and backlinks at six widths and the no-script reading path.

## 2026-12-29 · Evidence and short readings
- Completed both Culture stories and expanded the ten shortest monument entries in four editions. Replaced the unsupported farming claim and explained the March 2022 coin subtotal.
- 106 of 109 Wikipedia-only units now include additional sources. Fourteen biographies link to exact PDF pages in Б. Қодиров (1990). See reports/content_audit.md for the three print checks still needed.
- 114 regression checks, 5,172 pages. Verified source rendering in four editions and tested both stories, Tavka and three profiles in Chromium at 320 and 1,280 px.

## 2026-12-30 · Surxondaryo olimlari
- Indexed 219 entries in the available 1990 scan under the directory and science section. Matched 22 existing profiles, enriched eight and added twelve. See [review and unresolved records](reports/scholars_review.md).
- 119 checks passed. Built 5,224 pages. Verified PDF links and profile backlinks across four editions, plus search, filters and name collisions at 320 and 1,280 px in Chromium.

## 2026-12-30 · Research since independence
- Added three biographies and expanded five with original papers or dissertation records. The science page features eight research questions, with links from the directory and profiles. PDF 177 now links to Toshtemir Ostonaqulov, bringing the 1990 scan to 35 linked entries and 184 unlinked.
- 122 regression checks, 5,236 pages. Tested the eight profiles, the research section and the book index in Chromium across four editions at 320 and 1,280 px.

## 2026-12-30 · Research selection expanded
- Added five scholars and expanded three profiles. The science section now features 16 studies, with eight more available on expansion. The book index links 37 of 219 entries and leaves 182 for later review.
- 125 checks passed, 5,256 pages built. Verified both indexes, keyboard expansion, all 16 profiles and their source links in four editions on 320 and 1,280 px screens.

## 2026-12-30 · Scholar portraits
- All 16 featured profiles and research cards have portrait access. Stored Chori Normurodov’s existing Commons image and Shapulat Shaydullayev’s figure locally with attribution. Fourteen photos remain at the source. No generated likenesses.
- Checked 129 tests and a 5,256-page build. Verified 16 portrait destinations, keyboard expansion, source credits and image decoding in each edition at 320 and 1,280 px.

## 2026-12-30 · Navigation, translations and link previews
- Replaced the clipped mobile header with an expandable menu and wrapping shortcuts. Localized international entries, catalogue periods, map labels and image alternatives. Corrected the Said Otaliq credit to Betta27’s original file.
- Selected 34 credited album photos for sharing. Pages without a selected photo use Darband Gorge.
- 139 checks passed. Verified 5,256 canonical URLs and preview images, zero missing internal targets or fragments, and History navigation in four languages at 320, 360, 390, 768, 1,081 and 1,280 px.
