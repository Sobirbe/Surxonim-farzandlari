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

## 2.0 programme (2026-12-28)
Homepage headline "Surxon vohasini kashf eting" + subtitle 4 langs. Phases 12-13 live: contribution categories email-only, methodology expanded 4 langs, donation approved wording. Counts 338+23, 58 sights, 37 stories. Duplicates merged (7). Map click-select. Monument names/descriptions ru/en/cyrl.

## Redesign 2027-01-02 (batch 1, local checkpoint, not pushed)
- Reconciled remote head 94cf715 (Tiemen); counts 385 people (362+23), 64 sights, 52 stories, 724 mahallas, 15 territories, 5,316 pages.
- Nav IA max 6: Tarix, Şaxslar, Maskanlar, Madaniyat (incl. Hikoyalar), Sayyohlik, Hududlar.
- Homepage: six interest tiles, stories lead+3; district rest-people/sites/photos in progressive disclosure; tourism all-destinations collapsed.
- Directory/scholars pagination 24 + Show more; search synonyms Termez/Baysun/Denau/Sherabad/Jarkurgan/Teshik-Tash etc (build+JS, regression tests).
- Cyrillic to_cyrl context fixes üч→уч, yüz→юз, esa→эса, edi→эди (tests).
- Per-page OG image for people/monuments with verified photo; skip link, focus-visible, reduced-motion.
- Tests 0 failures. Pending: baseline/after heights+screenshots, visitor journeys, Lighthouse (unmeasured).

## Redesign 2027-01-02 (batch 2, local checkpoint, not pushed)
- Remote head 2954964 (batch 1 live). Counts preserved: 385 people (362+23), 64 sights, 52 stories, 724 mahallas, 5,316 pages.
- Mobile 360px heights before→after: home 10,365→6,065; Boysun 5,781→3,936; catalogue 6,393→5,202; scholars 3,788→3,758; tourism RU 9,875→7,674; history 17,947→6,421; stories 17,908→4,254; heritage 1,910→2,153 (filters added).
- Era/chapter/event/story progressive disclosure (details, hash-open), mobile 2-col compact cards, summary clamps.
- Catalogue counter: showing N · people 385/385 · places 79/79 (was people:464/464).
- Stored Cyrillic token repair monuments+stories: 116 fields; to_cyrl ch-digraph fix; tradition via mfield. Sobir dictated Cyrillic in build.py untouched by script.
- SEO JSON-LD: WebSite+SearchAction, BreadcrumbList, Person, TouristAttraction+geo, ItemList; all pages parse. Heritage landing search/category/district filters. Language switch preserves query+hash.
- Tests 0 failures incl. new cyrillic/structured-data/era checks. Screenshots docs/screenshots/redesign-batch2/.
- Push set: src/build.py src/showcase.py src/history.py assets/style.css assets/app.js data/monuments.json data/stories.json tests/run_tests.py PROJECT_PROGRESS.md (staging synced; history.py exists on remote, was missing from staging).
- Lighthouse (local, throttled mobile, home): performance 62, accessibility 100, best-practices 96, SEO 100; LCP 6.1s, CLS 0.299, total 2,007 KiB (images dominate; responsive derivatives need binary-upload route). Hero fetchpriority + aspect-ratio added, score unchanged in simulation.
- Internal link check: 0 broken. Journey spot-checks pass (Termez day route+permit+closed sites EN, Boysun people/mahallas, Buddhist history, RU search data, scholars 219+PDF).

## Redesign 2027-01-02 (batch 3, local checkpoint, not pushed)
- Remote reconciled: batch 2 live 130eaf3. Counts preserved 385/64/52/724/15, 5,316 pages.
- Mobile 360px: home uz/ru/en 5,031/5,334/5,168; tourism 4,778/5,092/4,797; Boysun 3,289 — all in target.
- Footer 2-col mobile, compaction package, travel stops 4+rest + film disclosure, featured 4, details guard.
- Images: Commons srcset/sizes (hero/cards/avatars/heroes/album), map pins width=128, lazy/decoding, local onerror fallback. No Pillow in CI, workflow owner-only.
- Russian names 385/385 Cyrillic via to_ru (stored wins, 2 attested overrides); English beta removed after parity audit; EN name convention Sh/Ch/Gh.
- Tests 0 failures (+9 checks). Screenshots docs/screenshots/redesign-batch3/. Report docs/REDESIGN_ACCEPTANCE.md (7.8/10, launch candidate after live verify; Lighthouse batch3 unmeasured).
- Push set: src/build.py src/showcase.py src/photos.py assets/style.css tests/run_tests.py PROJECT_PROGRESS.md docs/REDESIGN_ACCEPTANCE.md (screenshots are binaries — exclude or browser-upload).
