#!/usr/bin/env python3
"""Regression tests (spec M11 cases that apply to data/build)."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from build import validate, normalize, Site  # noqa: E402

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
check("only approved published", all(p.get("status") == "approved" for p in site.people))
check("no school-level fields", not any(any("school" in k or "maktab" in k for k in p) for p in people))

print(f"\n{len(failures)} failures")
sys.exit(1 if failures else 0)
