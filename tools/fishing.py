
"""Read-only fishing information tools for Lawod."""

import json
import re
from datetime import date, datetime, timedelta, timezone
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "knowledge"

# Common names and local names mapped to dataset names.
NAMES = {
    "tamban": "sardine",
    "sardines": "sardine",
    "sardine": "sardine",
    "round scad": "galunggong",
    "roundscad": "galunggong",
    "galunggong": "galunggong",
    "alumahan": "mackerel",
    "mackerels": "mackerel",
    "mackerel": "mackerel",
    "herrings": "herring",
    "herring": "herring",
    "matambaka": "big-eyed scad",
}


def normalize(text: str) -> str:
    """Normalize text for matching."""
    return re.sub(r"[^a-z0-9]+", " ", str(text).lower()).strip()


def load(name: str):
    """Load a JSON knowledge file."""
    path = DATA / name

    if not path.exists():
        raise FileNotFoundError(f"Knowledge file not found: {name}")

    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def fish(name: str) -> str:
    """Convert common fish names to their dataset names."""
    cleaned = normalize(name)
    return NAMES.get(cleaned, cleaned)


def closed_season(species: str, area: str, on_date: str = ""):
    """
    Check whether a recorded closed season applies.

    A missing record is not proof that fishing is permitted.
    """

    if not species.strip():
        return {
            "status": "invalid_input",
            "detail": "A species name is required."
        }

    if not area.strip():
        return {
            "status": "missing_area",
            "detail": "A fishing area is required."
        }

    try:
        if on_date:
            day = date.fromisoformat(on_date)
        else:
            day = datetime.now(
                timezone(timedelta(hours=8))
            ).date()
    except ValueError:
        return {
            "status": "invalid_date",
            "detail": "Date must use YYYY-MM-DD."
        }

    target_species = fish(species)
    target_area = normalize(area)

    zones = load("closures.json")

    # Match a location using complete normalized aliases.
    matched_zones = []

    for zone in zones:
        aliases = [normalize(alias) for alias in zone["aliases"]]

        if any(
            alias and (
                alias == target_area
                or alias in target_area
                or target_area in alias
            )
            for alias in aliases
        ):
            matched_zones.append(zone)

    if not matched_zones:
        return {
            "status": "not_covered",
            "detail": (
                "The specified location is not covered "
                "by the available closure records."
            )
        }

    # A known location does not automatically mean that
    # every species has a recorded closed season there.
    applicable_zones = [
        zone for zone in matched_zones
        if target_species in zone["species"]
    ]

    if not applicable_zones:
        return {
            "status": "not_covered",
            "detail": (
                "No closed-season record for this species "
                "was found in the matched location."
            )
        }

    md = day.strftime("%m-%d")
    records = []

    for zone in applicable_zones:
        start = zone["start"]
        end = zone["end"]

        # Supports both normal and year-crossing seasons.
        if start <= end:
            is_closed = start <= md <= end
        else:
            is_closed = md >= start or md <= end

        records.append({
            "area": zone["name"],
            "closed_on_date": is_closed,
            "period": f"{start} to {end} (MM-DD)",
            "order": zone["order"],
            "scope": zone["scope"],
            "source": zone["source"],
        })

    return {
        "status": "found",
        "species": target_species,
        "area": area,
        "date": day.isoformat(),
        "records": records,
    }


def catch_size(species: str, length_cm: float):
    """Compare fish length against a biological maturity reference."""

    if length_cm <= 0:
        return {
            "status": "invalid_input",
            "detail": "Fish length must be greater than zero."
        }

    references = load("sizes.json")
    reference = references.get(fish(species))

    if reference is None:
        return {
            "status": "not_covered",
            "detail": "No maturity reference is available."
        }

    return {
        "status": "found",
        "below_reference": length_cm < reference["cm"],
        "reference_cm": reference["cm"],
        "basis": reference["basis"],
        "source": reference["source"],
        "warning": (
            "This is a biological maturity reference, "
            "not automatically a legal minimum size."
        ),
    }


def protected_species(animal: str):
    """Check whether an animal appears in the protected-species list."""

    target = normalize(animal)

    if not target:
        return {
            "status": "invalid_input",
            "detail": "An animal name is required."
        }

    records = load("protected.json")

    for name, info in records.items():
        candidates = [
            normalize(name),
            *[normalize(alias) for alias in info["aliases"]]
        ]

        if any(
            candidate and (
                candidate == target
                or candidate in target
                or target in candidate
            )
            for candidate in candidates
        ):
            return {
                "status": "listed",
                "animal": name,
                "law": info["law"],
                "source": info["source"],
                "advice": (
                    "Do not catch or keep this animal. "
                    "Follow the applicable reporting guidance."
                ),
            }

    return {
        "status": "not_in_list",
        "detail": (
            "This animal was not found in the available list. "
            "The list is incomplete, so this does not prove "
            "that the animal is unprotected."
        ),
    }
