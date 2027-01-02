# Surxon vohasi 2.0 redesign — final acceptance report (2027-01-02, batch 3)

Local checkpoint, **not pushed** at time of writing. Remote reconciled: batch 2
live at `130eaf3`. Counts preserved throughout: **385 people (362 atlas + 23
historical), 64 sights, 52 stories, 219 scholars, 15 territories, 724 mahallas,
5,316 pages, 4 languages**. No content deleted; simplification is by
progressive disclosure (details/pagination/clamps), full text stays in DOM and
on linked pages.

## Before → after (360 px mobile, Playwright, fonts blocked, like-for-like)

| Page | Before (audit/batch 2) | After batch 3 | Target |
|---|---:|---:|---:|
| Home uz/ru/en | 6,065 / 6,354 / 6,173 (audit 11,857) | **5,031 / 5,334 / 5,168** | 4,500–6,000 ✓ |
| Tourism uz/ru/en | 7,457 / 7,708 / 7,326 (audit RU 39,880) | **4,778 / 5,092 / 4,797** | 3,500–5,500 ✓ |
| Boysun district | 17,139 audit → 3,936 batch 2 | **3,289** | 3,000–5,000 ✓ |
| Scholars | 18,202 audit → 3,758 batch 2 | 3,758 (batch 2) | 3,500–5,500 ✓ |
| Catalogue RU | 6,393 batch 2 start | **5,203** | paginated 24 ✓ |

No horizontal overflow at 360 px on measured pages. Screenshots:
`docs/screenshots/redesign-batch3/` (home mobile/desktop, tourism RU, catalogue RU).

## Batch 3 fixes

- **Home/tourism height:** footer 2-column mobile (was 1,161 px stacked),
  band/hero/tile/card compaction, story-card clamp extended beyond showcase,
  category tiles 3-col, tips compact (permit/closed-sites safety text stays
  visible), open route stops split 4+rest, film+reading in disclosure,
  featured destinations 5→4 (5th remains in all-64), explicit
  `details:not([open])>:not(summary){display:none}` guard.
- **Image performance:** responsive `srcset`/`sizes` via Commons
  `Special:FilePath?width=` on hero (640/960/1280), cards (320/640/960),
  avatars (100/200, `sizes=46px`), faces, story/monument heroes (priority,
  eager), album figures/covers; illustrated-map pins now `width=128` thumbs
  (was full 960 px local files, ~7 MB → ~0.14 MB simulated); lazy below fold,
  `decoding=async`, story-hero aspect-ratio. Local `src` retained with
  `onerror` fallback if Commons is unreachable. CI has no Pillow and the
  workflow file is owner-only, so committed/build-time derivatives were not
  used; Commons width params need no binaries. One catalogue portrait
  (evrazstep.ru source) has no Commons file and keeps local src only.
- **Russian catalogue names:** 359/385 people rendered Latin → **385/385
  Cyrillic** via `to_ru()` transliteration (stored `name.ru` wins; attested
  overrides Эльдор Шомуродов, Баходир Джалолов). No ЎҒҚҲ in Russian names,
  alphabetical order restored, search keeps Uzbek form in `data-search`.
- **English beta removed:** audit found page/UI/summary parity or better
  (385/385 summaries, median longer than Uzbek; 0 fallback notices).
  `English (beta)` → `English`. English person names now use Sh/Ch/Gh/O‘
  convention when no stored `name.en` (151 names fixed).
- Tests: `tests/run_tests.py` **0 failures**, incl. 9 new batch-3 checks
  (Russian/English names, beta, srcset, travel disclosures).

## Honest limitations

- Lighthouse batch 3 **unmeasured** (local run failed); batch 2 home was
  performance 62 / accessibility 100 / SEO 100, LCP 6.1 s, CLS 0.299.
  Srcset should cut image bytes sharply, but no score is claimed without
  measurement. Fonts blocked in height measurement (fallback font).
- English polish remaining: 268 birthplace-evidence blocks labelled Uzbek
  original, works titles unglossed (41 people), minor place-spelling drift.
- Russian names are transliteration where no attested form exists; a native
  review pass could still improve individual conventional forms.
- Source-quality backlog unchanged: ~100 single-source biographies need
  stronger references (editorial work, not redesign).
- No real-device or human user testing; visitor journeys are simulations.

## Scores (evidence-based, weighted per master prompt)

| Criterion | Weight | Score | Basis |
|---|---:|---:|---|
| Information architecture | 20% | 8/10 | 6-category nav, disclosure, targets met |
| Mobile usability | 20% | 8/10 | heights in target, no overflow; no real device |
| Content quality | 15% | 8/10 | native wording all batches; single-source tail |
| Visual design | 15% | 7/10 | coherent showcase; hero image-dependent |
| Scientific integrity | 10% | 9/10 | uncertainty/legends labelled, nothing fabricated |
| Multilingual quality | 10% | 8/10 | RU names + EN beta fixed; evidence blocks remain |
| Performance/accessibility | 10% | 6/10 | srcset/pins fixed, a11y 100 batch 2, perf unmeasured |

**Weighted: 7.8/10. Recommendation: public beta → launch candidate** once
batch 3 is pushed and verified live; production claim still needs a measured
Lighthouse run on the live site and one real-phone pass.
