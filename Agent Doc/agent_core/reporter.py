"""Operator report formatter."""


def build_report(
    objective="",
    inspected="",
    done="",
    changed="",
    verified="",
    remaining="",
    next_step="",
):
    sections = [
        ("Objective", objective),
        ("Inspected", inspected),
        ("Done", done),
        ("Changed", changed),
        ("Verified", verified),
        ("Remaining", remaining),
        ("Next Step", next_step),
    ]
    return "\n\n".join(f"{title}:\n{body}" for title, body in sections)
