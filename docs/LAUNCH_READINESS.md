# Launch readiness — Surxon vohasi 2.0 (Phase 19, honest review, 2026-12-28)

Classification: **Public beta ready** (not production ready).

## Verified locally this round
- Phase 2: nav regrouped into Hududlar / Shaxslar / Tarix / Madaniyat / Sayohat dropdowns + Hissa qo'shish, single row, all existing URLs preserved (`xarita/`, `hududlar/`, `katalog/`, `tarixiy-siymolar/`, `sohalar/`, `yodgorliklar/`, `davrlar/`, `hikoyalar/`, `adabiy-meros/`, `sayyohlik/`, `yonalishlar/`, `hissa/`).
- Phase 4: design tokens in CSS + this system documented in `docs/DESIGN_SYSTEM.md`.
- Phase 15: mobile overflow fixes — `overflow-x:hidden`, fluid images/SVG, `minmax(min(…,100%),1fr)` grids, shrinkable search/filter inputs, scrollable tables, nav scrolls horizontally ≤900px, dropdown becomes fixed sheet ≤760px, single-column mahalla list ≤430px, shorter maps on phones.
- Build and regression tests pass (see report); counts unchanged: 338 atlas + 23 historical, 58 sights, 724 mahallas.

## Visitor journeys (desk check, not device lab)
Resident, student, researcher, tourist, Telegram phone visitor, contributor and supporter can each reach search, map, catalogue, monuments, stories, contribution email form and donation card from the homepage/nav in four languages.

## Known limitations — do not overclaim
- No real-device or Lighthouse run yet; performance/accessibility scores are **unmeasured**, targets (LCP ≤2.5s, CLS ≤0.1, INP ≤200ms, a11y/SEO ≥95) unverified.
- Webfonts not loaded; system fallbacks render.
- Bandixon has 0 published biographies, Qiziriq 3 — coverage, not talent; print sources still needed.
- 19/58 sights lack a verified freely licensed photo; 13/58 lack verified coordinates (never guessed).
- Mahalla population is allocated from district totals, not an official mahalla count.
- Single-source profiles are not yet labelled; living-person verification is ongoing.
- Custom domain `surxonvohasi.uz` not purchased/configured; GitHub Pages base path still required.
- Full multilingual audit (Phase 14) and timeline/statistics depth (Phases 6–7) remain partial.

## Before production
Device testing at 320/360/390/430/768/1024/1440/1920, Lighthouse run, OG image, About page, single-source labelling, Karakalpak/native review where applicable, domain decision by Sobir.
