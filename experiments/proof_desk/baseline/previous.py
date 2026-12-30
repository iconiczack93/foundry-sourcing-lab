"""Unmodified terminal uniqueness check from Foundry Wave 5. No data or I/O."""

def unique(candidates, plausible, banned):
    slugs = {x["slug"] for x in candidates}
    if len(slugs | set(plausible)) > 1:
        return "competing personal addresses"
    if not slugs:
        return "insufficient corroboration"
    if slugs & banned:
        return "already linked in a previous wave"
    return "resolved"
