"""Decide whether a DBLP author name and an OpenAlex author name are the same person.

The silver builder uses it to pair each DBLP author with an OpenAlex authorship;
the row's affiliations come from that pair. Both names are
normalised first: case, accents, hyphens, apostrophes, a stray initial after
the surname ("Arie Van Deursen A") and DBLP's same-name number ("Wei Zhang 0001")
are ignored, and the Turkish dotless "ı" counts as "i". The names then match if
any of these holds:

- same surname, and first names equal or one is the other's initial, ignoring
  middle names ("Wei Zhang" / "W. Zhang", "Jane A. Doe" / "Jane Doe")
- same surname, and the given names are equal once joined ("Peiming" / "Pei-Ming")
- family name first on one side ("Jun Nomura" / "Nomura Jun")
- the same name parts in another order ("Vinodchandran N. Variyam")

This docstring is the one full list of rules; the docs link here.
"""

import re
import unicodedata

# ASCII hyphen plus the Unicode dashes OpenAlex uses (U+2010 to U+2015).
_SEPARATORS = re.compile(r"[-.‐-―]")

# Straight and curly apostrophes: "d'Amorim" and "d’Amorim" are the same name.
_APOSTROPHES = re.compile(r"['‘’ʼ]")

# DBLP numbers people who share a name: "Wei Zhang 0001". OpenAlex does not.
_DBLP_SUFFIX = re.compile(r"\s+\d{4}$")

# NFKD turns "İ" into "I" plus a combining dot, but the dotless "ı" (U+0131)
# has no decomposition, so it would never equal DBLP's plain "i".
_DOTLESS_I = str.maketrans({"ı": "i"})


def _tokens(name: str) -> list[str]:
    name = _DBLP_SUFFIX.sub("", name.strip())
    name = name.translate(_DOTLESS_I)
    name = unicodedata.normalize("NFKD", name)
    name = "".join(c for c in name if not unicodedata.combining(c))
    name = _APOSTROPHES.sub("", name)
    tokens = _SEPARATORS.sub(" ", name.lower()).split()
    # Drop stray initials after the surname, but always keep a first and last name.
    while len(tokens) > 2 and len(tokens[-1]) == 1:
        tokens.pop()
    return tokens


def _first_names_agree(x: str, y: str) -> bool:
    return (
        x == y or (len(x) == 1 and y.startswith(x)) or (len(y) == 1 and x.startswith(y))
    )


def _given_names_agree(a: list[str], b: list[str]) -> bool:
    """For two names with the same surname: the first names agree, or the
    given names are equal once joined. Initials are never joined, so
    "Ann A. Lee" is not "Anna Lee"."""
    if _first_names_agree(a[0], b[0]):
        return True
    given_a, given_b = a[:-1], b[:-1]
    no_initials = all(len(t) > 1 for t in given_a + given_b)
    return no_initials and "".join(given_a) == "".join(given_b)


def names_match(dblp_name: str, openalex_name: str) -> bool:
    """True when both names plausibly refer to the same person."""
    a, b = _tokens(dblp_name), _tokens(openalex_name)
    if not a or not b:
        return False
    if a[-1] == b[-1] and _given_names_agree(a, b):
        return True
    if a[-1] == b[0] and _first_names_agree(a[0], b[-1]):
        return True
    return sorted(a) == sorted(b)
