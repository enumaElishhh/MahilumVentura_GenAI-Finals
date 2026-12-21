"""Three read-only tools for the fishing guide."""
import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "knowledge"
NAMES = {"tamban": "sardine", "sardines": "sardine", "round scad": "galunggong", "alumahan": "mackerel",
         "mackerels": "mackerel", "herrings": "herring", "matambaka": "big-eyed scad"}


def load(name):
    return json.loads((DATA / name).read_text(encoding="utf-8"))


def fish(name):
    name = name.strip().lower()
    return NAMES.get(name, name)


def closed_season(species: str, area: str, on_date: str = ""):
    day = date.fromisoformat(on_date) if on_date else datetime.now(timezone(timedelta(hours=8))).date()
    zones = [z for z in load("closures.json") if any(a in area.lower() for a in z["aliases"])]
    zones = [z for z in zones if fish(species) in z["species"]]
    if not zones:
        return {"status": "not_covered", "detail": "No closed season on record for this species and area."}
    md = day.strftime("%m-%d")
    out = []
    for z in zones:
        s, e = z["start"], z["end"]
        closed = s <= md <= e if s <= e else md >= s or md <= e
        out.append({"area": z["name"], "closed_on_date": closed, "period": f"{s} to {e} (MM-DD)",
                    "order": z["order"], "scope": z["scope"], "source": z["source"]})
    return {"status": "found", "date": day.isoformat(), "records": out}


def catch_size(species: str, length_cm: float):
    ref = load("sizes.json").get(fish(species))
    if ref is None:
        return {"status": "not_covered"}
    return {"status": "found", "below_reference": length_cm < ref["cm"], "reference_cm": ref["cm"],
            "basis": ref["basis"], "source": ref["source"],
            "warning": "A maturity reference from one study area, not a legal size limit."}


def protected_species(animal: str):
    text = animal.strip().lower()
    for name, info in load("protected.json").items():
        if any(k in text for k in [name, *info["aliases"]]):
            return {"status": "listed", "animal": name, "law": info["law"], "source": info["source"],
                    "advice": "Do not catch or keep it. Release safely and report to BFAR or DENR."}
    return {"status": "not_in_list", "detail": "The list is incomplete."}