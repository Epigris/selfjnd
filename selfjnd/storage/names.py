"""Rules for the names of the elements (interface.md, "ListesP")."""

import re
from itertools import count

ALLOWED = re.compile(r"[A-Za-z0-9 _\-()]+")
MAX_LENGTH = 100
DUPLICATE_SUFFIX = "(duplicate)"

# Names that Windows forbids for files.
RESERVED = {"con", "prn", "aux", "nul",
            *(f"com{i}" for i in range(1, 10)), *(f"lpt{i}" for i in range(1, 10))}

def name_error(name, used_names):
    """Return why a name is refused, or None. used_names are in lower case."""
    if not name:
        return "The name is empty."
    if len(name) > MAX_LENGTH:
        return f"The name is longer than {MAX_LENGTH} characters."
    if not ALLOWED.fullmatch(name) or name != name.strip():
        return ("The name may only contain unaccented letters, digits, inner spaces "
                "and the characters _ - ( ).")
    if name.lower() in RESERVED:
        return f"“{name}” is reserved by some operating systems."
    if name.lower() in used_names:
        return f"The name “{name}” is already used."
    return None

def next_default_name(prefix, used_names):
    """prefix1, prefix2, ... with the smallest free number."""
    return next(f"{prefix}{i}" for i in count(1) if f"{prefix}{i}" not in used_names)

def duplicate_name(name, used_names):
    """Append the suffix, with a number only if it is needed."""
    candidate = name + DUPLICATE_SUFFIX
    numbers = count(2)
    while candidate.lower() in used_names:
        candidate = f"{name}(duplicate {next(numbers)})"
    return candidate
