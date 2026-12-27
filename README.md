# Surxon vohasi

Uzbek biographical atlas of Surxondaryo: “Mening tumanimdan kimlar chiqqan?”
Pantheon-inspired place → person → field exploration across the region's
15 territories (14 districts + Termiz city), plus **Buyuk tarixiy siymolar**
(`/tarixiy-siymolar/`), a first-class section for great historical figures
of the Surxon valley sharing the same biographical database.

## Build / test / preview
```bash
python3 src/build.py            # → dist/ (approved records only)
python3 tests/run_tests.py
python3 -m http.server -d dist 8765
```
No dependencies beyond Python 3. Output is plain static HTML/CSS/JS.

## Data & evidence rules
- `data/people.json` — one central database; `collection: "atlas" | "historical"`,
  `status: candidate | evidence_checked | disputed | approved | withdrawn`.
  Only `approved` records are generated into `dist/` (allowlist in `src/build.py`).
- Birthplace is never inferred from surname, nisba, work or residence.
  Historical association is typed: confirmed / probable / association /
  residence-activity / burial-memorial.
- Unknowns stay blank. Counts are published biographies, never a district ranking.
- `research/` holds unpublished notes and is never copied to `dist/`.
- No school-level data. No contact collection; the nomination form only
  downloads a local draft file and says so.
- Boundaries: candidate research geometry from Ochiq Tuman
  (OSM ODbL + HDX COD-AB CC BY-IGO + pdlpad/SOATO CC BY 4.0), not official.
- Languages: Uzbek Latin (latest orthography Ö Ğ Ş Ç, search accepts old
  spellings and Cyrillic), Uzbek Cyrillic, Russian, English UI.

## Deployment
Not yet authorised. Static `dist/` can go to GitHub Pages / any static host;
see PROJECT_PROGRESS.md for state and the pending deployment decision.
Rollback = redeploy previous `dist/` build; data refresh failures keep the
last valid dataset because generation is local and validated before writing.
