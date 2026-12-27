# Editorial, corrections and privacy workflow (M10)

## Record states
`candidate → evidence_checked → approved` (published), with `disputed` and
`withdrawn` reachable from any state. Only `approved` records are generated
into public HTML/JSON/sitemap; withdrawing a record and rebuilding removes it
from all public output (verified by tests on the allowlist).

## Review
1. Identity check (same-name people stay distinct; pen names are aliases).
2. Birthplace evidence: explicit wording from a credible source; never inferred
   from surname/nisba/work/residence. Historical figures get a typed
   association (confirmed / probable / association / residence-activity /
   burial-memorial) and conflicting accounts are preserved.
3. Achievement evidence: documented contribution, not a job title alone.
4. Second pass for awards, contemporary employment (dated, never presented
   as current without fresh evidence) and historical district assignment.
   AI review is never labelled human approval.

## Corrections & withdrawal
- “Xatoni bildirish” / “Nomzod tavsiya qilish” currently produce a local draft
  file only; nothing is sent or collected until an approved private backend
  exists. Submissions must never go to public issues.
- On a substantiated correction: fix the record, keep provenance, rebuild,
  note the change in PROJECT_PROGRESS.md. On withdrawal: set
  `status:"withdrawn"`, rebuild, confirm absence from HTML, data.json and
  sitemap.
- No telephone numbers, guessed emails, personal addresses or minors' contact
  details are collected or published. Professional links only with documented
  permission; institutional profiles preferred.

## Rights
Portraits/manuscripts/photos only when rights-cleared and documented;
typographic fallback otherwise. No generated likenesses of real or historical
people. Literary texts linked to authorised sources, not reproduced without
permission.
