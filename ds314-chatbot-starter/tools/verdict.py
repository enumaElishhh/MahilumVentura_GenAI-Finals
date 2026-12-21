"""Python decides the answer to "can I catch it?" so the model does not hedge."""
from tools.fishing import catch_size, closed_season, fish, load, protected_species

ILLEGAL = ["dynamite", "blast", "explosive", "cyanide", "poison", "electr", "muroami", "finemesh"]
SAFE_GEAR = ["hookandline", "handline", "bingwit", "pasol", "longline", "fishtrap", "bubu", "bottomsetgillnet"]
SIX = ["ringnet", "bagnet", "driftgillnet", "encirclinggillnet", "purseseine", "scoopnet"]
BANNED = {"FMA 9": SIX, "Zamboanga": ["purseseine", "ringnet", "bagnet", "scoopnet"]}
COMMERCIAL_ONLY = ["Visayan", "Davao"]


def squash(text):
    return "".join(c for c in text.lower() if c.isalnum())


def answer(verdict, reason, **extra):
    return {"verdict": verdict, "reason": reason, **extra}


def can_i_catch(species: str, area: str = "", gear: str = "", length_cm: float = 0):
    name, tool = fish(species), squash(gear)
    if any(word in tool for word in ILLEGAL):
        return answer("NO", "That fishing method is illegal everywhere in the Philippines.")
    listed = protected_species(species)
    if listed["status"] == "listed" and "trout" not in name:
        return answer("NO", f"Protected: {listed['animal']} ({listed['law']}). Release it alive.")

    closures = load("closures.json")
    seasonal = any(name in zone["species"] for zone in closures)
    if seasonal and not area:
        return answer("ASK", "Which waters are you fishing in?")

    size = catch_size(species, length_cm) if length_cm else {}
    note = ""
    if size.get("below_reference"):
        note = f"Release it: under the {size['reference_cm']} cm maturity reference (not a legal limit)."

    found = closed_season(species, area) if area else {}
    for record in found.get("records", []):
        if not record["closed_on_date"]:
            continue
        where = record["area"]
        banned = next((g for key, g in BANNED.items() if where.startswith(key)), None)
        why = f"Closed season in {where}, {record['period']} ({record['order']})."
        if tool and any(item in tool for item in banned or []):
            return answer("NO", why + " Your gear is banned for this fish now.", source=record["source"])
        if tool and any(item in tool for item in SAFE_GEAR) and (banned or where.startswith(tuple(COMMERCIAL_ONLY))):
            return answer("YES", why + " Your gear is not one the closure covers.", size_note=note, source=record["source"])
        if not tool or banned:
            return answer("ASK", why + " What exact gear do you use?")
        return answer("NO", why + " Do not target it with this gear.", source=record["source"])

    if not seasonal and name not in load("sizes.json"):
        return answer("UNKNOWN", "This species is not in my records. Ask BFAR before keeping it.")
    return answer("YES", "No closed season or protection in my records for this.", size_note=note,
                condition="Be registered with your municipality and use legal gear.")