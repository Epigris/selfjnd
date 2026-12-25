"""Texts shared by several windows."""

from selfjnd.model.parameters import COLOR, SCREEN, SESSION, USER

KIND_LABELS = {
    SCREEN: "Screen profile",
    COLOR: "Reference color",
    USER: "User profile",
    SESSION: "Session",
}

KIND_PLURALS = {
    SCREEN: "screen profiles",
    COLOR: "reference colors",
    USER: "user profiles",
    SESSION: "sessions",
}

STATE_LABELS = {True: "uncertainties propagated", False: "uncertainties not propagated"}

def count_text(kind, count):
    """For instance '1 session' or '3 user profiles'."""
    label = KIND_PLURALS[kind] if count != 1 else KIND_LABELS[kind].lower()
    return f"{count} {label}"
