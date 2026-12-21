
"""Keyword-based retrieval over Lawod's Markdown knowledge base.

This is a lightweight lexical RAG implementation, not a vector database.
"""

import re
from pathlib import Path

KNOWLEDGE = Path(__file__).resolve().parent.parent / "knowledge"

STOP_WORDS = set("""
a an the is are was were be been being
what how why when where which who
for to of in on at by with from and or
i me my we our you your can could should
do does did it this that these those
about tell explain please fishing fish
""".split())

SYNONYMS = {
    "tamban": "sardine",
    "sardines": "sardine",
    "pawikan": "turtle",
    "duyong": "dugong",
    "butanding": "whale shark",
    "dynamite": "blast",
    "cyanide": "poison",
    "lost": "ghost",
    "abandoned": "ghost",
    "nets": "net",
    "fishermen": "fisher",
    "fishers": "fisher",
}


def normalize(text: str) -> str:
    """Normalize text to lowercase words."""
    return re.sub(r"[^a-z0-9]+", " ", text.lower()).strip()


def words(text: str) -> set[str]:
    """Tokenize and normalize words for retrieval."""
    tokens = normalize(text).split()
    result = set()

    for token in tokens:
        if token in STOP_WORDS:
            continue

        token = SYNONYMS.get(token, token)

        # Simple plural normalization.
        if token.endswith("ies") and len(token) > 4:
            token = token[:-3] + "y"
        elif token.endswith("s") and len(token) > 3:
            token = token[:-1]

        result.add(token)

    return result


def read_sections():
    """Read Markdown files and split them into heading-based passages."""
    sections = []

    if not KNOWLEDGE.exists():
        return sections

    for path in sorted(KNOWLEDGE.glob("*.md")):
        content = path.read_text(encoding="utf-8-sig")

        parts = re.split(r"(?m)^##\s+", content)

        for part in parts:
            part = part.strip()

            if not part:
                continue

            title, separator, body = part.partition("\n")

            if not separator:
                continue

            body = body.strip()

            source = ""
            source_match = re.search(
                r"(?im)^Source:\s*(.+)$",
                body
            )

            if source_match:
                source = source_match.group(1).strip()
                body = re.sub(
                    r"(?im)^Source:\s*.+$",
                    "",
                    body,
                    count=1
                ).strip()

            sections.append({
                "title": title.strip(),
                "source": source,
                "text": body,
                "file": path.name,
            })

    return sections


def score_passage(query_words, passage):
    """Score a passage based on query-term overlap."""
    title_words = words(passage["title"])
    body_words = words(passage["text"])

    title_matches = query_words & title_words
    body_matches = query_words & body_words

    # Title matches are more important than body matches.
    score = len(title_matches) * 3 + len(body_matches)

    # Small bonus when the entire normalized query appears.
    normalized_query = normalize(" ".join(query_words))
    normalized_title = normalize(passage["title"])
    normalized_body = normalize(passage["text"])

    if normalized_query and normalized_query in (
        normalized_title + " " + normalized_body
    ):
        score += 2

    return score


def search(query: str):
    """Retrieve the three most relevant knowledge passages."""

    if not query or not query.strip():
        return {
            "status": "invalid_input",
            "passages": [],
            "detail": "Please provide a search question."
        }

    query_words = words(query)

    if not query_words:
        return {
            "status": "not_found",
            "passages": [],
            "detail": "No meaningful search terms were found."
        }

    sections = read_sections()
    ranked = []

    for passage in sections:
        score = score_passage(query_words, passage)

        if score > 0:
            ranked.append((score, passage))

    ranked.sort(
        key=lambda item: (
            item[0],
            item[1]["title"]
        ),
        reverse=True
    )

    selected = []

    for score, passage in ranked[:3]:
        selected.append({
            "title": passage["title"],
            "source": passage["source"],
            "text": passage["text"],
            "file": passage["file"],
            "relevance_score": score,
        })

    if not selected:
        return {
            "status": "not_found",
            "passages": [],
            "detail": (
                "No relevant passage was found in the "
                "available knowledge documents."
            )
        }

    return {
        "status": "found",
        "passages": selected,
    }
