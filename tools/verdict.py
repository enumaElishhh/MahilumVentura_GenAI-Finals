
"""Conservative fishing verdict logic for Lawod."""

from tools.fishing import (
    catch_size,
    closed_season,
    fish,
    load,
    protected_species,
)

# Normalize the names of destructive methods.
ILLEGAL_GEAR = [
    "dynamite",
    "blast fishing",
    "explosive",
    "cyanide",
    "poison fishing",
    "electric fishing",
    "muroami",
    "fine mesh",
    "finemesh",
]

# Gear names explicitly present in the project's closure records.
FMA9_RESTRICTED = [
    "ringnet",
    "bagnet",
    "driftgillnet",
    "encirclinggillnet",
    "purseseine",
    "scoopnet",
]

ZAMBOANGA_RESTRICTED = [
    "purseseine",
    "ringnet",
    "bagnet",
    "scoopnet",
]


def squash(text: str) -> str:
    """Remove spaces and punctuation for gear matching."""
    return "".join(
        character
        for character in text.lower()
        if character.isalnum()
    )


def answer(verdict: str, reason: str, **extra):
    """Return a consistent verdict structure."""
    return {
        "verdict": verdict,
        "reason": reason,
        **extra,
    }


def can_i_catch(
    species: str,
    area: str = "",
    gear: str = "",
    length_cm: float = 0,
):
    """
    Evaluate a fishing question using the available records.

    YES is deliberately not returned because the current
    knowledge base cannot establish every legal requirement.
    """

    if not species.strip():
        return answer(
            "ASK",
            "What fish or marine animal are you planning to catch?"
        )

    name = fish(species)
    tool = squash(gear)

    # 1. Check destructive fishing methods.
    normalized_gear = squash(gear)

    if any(
        squash(method) in normalized_gear
        for method in ILLEGAL_GEAR
    ):
        return answer(
            "NO",
            "The specified fishing method is prohibited "
            "under Philippine fisheries regulations."
        )

    # 2. Check protected species.
    protected = protected_species(species)

    if protected["status"] == "listed":
        return answer(
            "NO",
            (
                f"{protected['animal']} appears in the "
                f"protected-species records under {protected['law']}."
            ),
            source=protected["source"],
        )

    # 3. Require location before checking local closures.
    if not area.strip():
        return answer(
            "ASK",
            "Which specific fishing area or municipality are you in?"
        )

    # 4. Check whether the species exists in the datasets.
    closure_data = load("closures.json")
    size_data = load("sizes.json")

    known_species = (
        any(name in zone["species"] for zone in closure_data)
        or name in size_data
    )

    if not known_species:
        return answer(
            "UNKNOWN",
            (
                "This species is not covered by my available "
                "records. Verify its status with BFAR before "
                "catching or keeping it."
            ),
        )

    # 5. Check the closure for the requested species and area.
    closure = closed_season(species, area)

    if closure["status"] != "found":
        return answer(
            "UNKNOWN",
            (
                closure["detail"]
                + " Missing records do not mean fishing is allowed. "
                "Please verify with BFAR or your municipal "
                "agriculture office."
            ),
        )

    # 6. Identify active closures.
    active_records = [
        record
        for record in closure["records"]
        if record["closed_on_date"]
    ]

    for record in active_records:
        location = record["area"]
        location_key = location.lower()

        reason = (
            f"A recorded closed season is active in {location}. "
            f"Period: {record['period']}. "
            f"Reference: {record['order']}."
        )

        if location.startswith("FMA 9"):
            restricted_gear = FMA9_RESTRICTED

        elif location.startswith("Zamboanga"):
            restricted_gear = ZAMBOANGA_RESTRICTED

        else:
            restricted_gear = []

        # A recognized restricted gear during the closure.
        if tool and any(
            squash(item) in tool
            for item in restricted_gear
        ):
            return answer(
                "NO",
                reason + " The specified gear is included "
                "in the recorded restrictions.",
                source=record["source"],
            )

        # The available records do not prove that other gear
        # is exempt. Do not automatically approve it.
        if not gear.strip():
            return answer(
                "ASK",
                reason + " What exact fishing gear are you using?",
                source=record["source"],
            )

        return answer(
            "UNKNOWN",
            reason + " I cannot confirm whether your fishing "
            "gear is exempt. Verify with BFAR before fishing.",
            source=record["source"],
        )

    # 7. Check the biological maturity reference.
    size_note = ""

    if length_cm > 0:
        size = catch_size(species, length_cm)

        if size["status"] == "found":
            if size["below_reference"]:
                size_note = (
                    f"The fish is below the {size['reference_cm']} cm "
                    "biological maturity reference. This is not "
                    "automatically a legal minimum size."
                )
            else:
                size_note = (
                    "The fish is at or above the recorded biological "
                    "maturity reference. This does not prove that "
                    "keeping it is legal."
                )

    # 8. No automatic YES.
    return answer(
        "UNKNOWN",
        (
            "No active closed season was found in the available "
            "records for this species and location. However, "
            "the records do not establish that all local rules, "
            "permits, and gear requirements are satisfied. "
            "Verify with BFAR or your municipal agriculture office."
        ),
        size_note=size_note,
        source="Lawod knowledge base",
    )
