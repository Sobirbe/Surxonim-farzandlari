# Benchmarking — Surxon vohasi 2.0

Desk review, 2026-12-28. Sites named in the 2.0 master prompt were reviewed for
patterns only; no text, design, code or assets are copied. Notes below are our
own observations and the decisions they support for this project.

## What each reference does well, and what we take from it

| Reference | Strength observed | Decision for Surxon vohasi |
|---|---|---|
| New Georgia Encyclopedia (georgiaencyclopedia.org) | State encyclopedia organised into a small set of broad topics (people, places, history & archaeology, arts & culture, geography & environment) with overview articles above individual entries. | Keep few top-level sections; every district/topic gets a short overview before record lists, so a first-time visitor is not dropped into a raw catalogue. |
| Te Ara (teara.govt.nz) | National encyclopedia integrating places, peoples, culture, nature and history in one search and editorial voice, entries written for general readers. | One universal search across people, places, monuments, stories; plain-language summaries first, detail and sources below. |
| Pantheon (pantheon.world) | Biographies explored through place / person / occupation: profiles for locations, occupations and eras, visualisations generated from records. Its FAQ states method and limits (Wikipedia-presence threshold, present-day boundaries). | Keep the triangle and generated counts; do not adopt a popularity index or ranking. State method/coverage limits beside visualisations — counts describe the published collection, never district talent. |
| Google Arts & Culture (artsandculture.google.com) | Visual storytelling: large photography, curated stories leading from one object to related material. | Photo-led story/route pages ending in related people/places. Only rights-cleared, credited images. |
| Atlas Obscura (atlasobscura.com) | Place discovery around a map and short entries for lesser-known sites, community contributions. | Map-first sight discovery, short entries for obscure sites; contributions by email with editorial check, not open publishing. |
| VisitScotland (visitscotland.com) | Tourism layer separated from reference content: destinations, routes, practical visitor framing. | Sayyohlik/routes as discovery layer over the encyclopedia; never invent practical details (hours, fees, roads) not verified. |
| Europeana (europeana.eu) | One search across many institutions, multilingual interface, thematic collections, rights statement per item. | Multilingual cross-script search; per-photo licence/credit; routes as curated collections. |
| Britannica (britannica.com) | Editorial architecture: concise lead, structured body, related topics, distinct article types. | Lead summary, structured sections, related content, sources once. |
| National Geographic (nationalgeographic.com) | Photography-led design, strong typographic hierarchy, restrained layout. | Serif display headings, controlled whitespace, consistent image proportions, colour photography. |
| UNESCO World Heritage (whc.unesco.org) | Documentation discipline: identification, description, justification, maps; Tentative List distinguished from inscription. | Monument pages separate documented fact, tradition/legend, uncertainty; Tentative List entries labelled tentative, never as inscribed. |

## Cross-cutting lessons

1. Search is the front door: one prominent search over all record types, working across Uzbek Latin/Cyrillic, Russian, English spellings (Termiz/Termez, Boysun/Baysun, Termiziy/Tirmidhi).
2. Overviews before lists (Georgia, Te Ara, Britannica): district/era pages need a short narrative lead.
3. Method stated where numbers appear (Pantheon FAQ model): coverage caveat beside legend/charts.
4. Rights per item (Europeana): author, licence, source link on every photo; link rather than embed when rights unclear.
5. No empty sections: new nav categories appear only with sourced content.
6. Mobile/accessibility baseline: readable map labels, touch targets, keyboard focus, reduced motion, list alternatives to charts/maps.

## Deliberately not copied

- Popularity rankings / fame indexes (Pantheon HPI) — incompatible with coverage-not-talent.
- Open community publishing — contributions stay editorially checked.
- Booking/commerce tourism features — out of scope, unverifiable for most sites.
- Any proprietary text, photography, logos or layouts.
