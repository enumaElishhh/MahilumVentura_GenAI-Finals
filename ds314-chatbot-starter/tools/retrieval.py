"""Keyword search over the .md notes in knowledge/."""
import re
from pathlib import Path

KNOWLEDGE = Path(__file__).resolve().parent.parent / "knowledge"
STOP = set("the a an is are what how why for to of in and i me my can about do does it fish fishing".split())


def words(text):
    found = set(re.findall(r"[a-z0-9]+", text.lower())) - STOP
    return {word.rstrip("s") for word in found}


def search(query: str):
    matches = []
    for path in sorted(KNOWLEDGE.glob("*.md")):
        for block in path.read_text(encoding="utf-8-sig").split("## ")[1:]:
            title, _, body = block.strip().partition("\n")
            source, _, text = body.partition("\n")
            score = len(words(query) & words(title + " " + text))
            if score:
                matches.append((score, {"title": title, "source": source.removeprefix("Source: "), "text": text.strip()}))
    matches.sort(key=lambda item: item[0], reverse=True)
    passages = [passage for _, passage in matches[:2]]
    return {"status": "found" if passages else "not_found", "passages": passages}