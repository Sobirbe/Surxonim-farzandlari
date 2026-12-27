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
Wave-3 integration, then Sobir's
deployment decision (GitHub Pages new repo vs keep local until ~30 profiles).
