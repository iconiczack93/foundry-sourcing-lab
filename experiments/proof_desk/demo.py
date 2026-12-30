"""Small invented teaching cases. Independent of the scored cohort."""
from errata import examine


def scene(groups, addresses, declared=None):
    docs, edges, context = [], [], {}
    for i, (g, pid) in enumerate(zip(groups, addresses), 1):
        s = f"s{i}"
        docs.append({"id": s, "parents": (declared or {}).get(i, [])})
        edges.append({"source": s, "subject": "t1", "profile": "p"+str(pid),
                      "kind": "card", "start": "2026-04-01", "end": None})
        context[s] = [g, g, i] + [0]*9
    return {"case": {"target": "t1", "as_of": "2026-12-28", "sources": docs,
                     "claims": edges, "profiles": [{"id": p, "qualified": True}
                                                    for p in ["p1", "p2", "p3"]]},
            "context": context}


DEMOS = [
    ("Independent reports", [1, 2, 3], [1, 1, 1], "p1"),
    ("One error copied twice", [1, 1, 1], [2, 2, 2], "p1"),
    ("Two separate errors", [1, 2], [2, 2], "p1"),
    ("Three clean, two in dissent", [1, 2, 3, 4, 5], [1, 1, 1, 2, 3], "p1"),
    ("Only two correct reports", [1, 2], [1, 1], "p1"),
    ("Shared template", [1, 1, 1], [1, 1, 1], "p1"),
    ("Three misleading documents", [1, 2, 3], [1, 1, 1], "p2"),
]


def preview():
    lines = ["Case                          Owner    Namesakes    Errata    Strict",
             "-" * 70]
    for label, groups, addresses, truth in DEMOS:
        picks = examine(scene(groups, addresses))["choices"]
        values = [picks[k] or "hold" for k in ("namesakes", "errata", "strict")]
        lines.append(f"{label:<30}{truth:<9}{values[0]:<13}{values[1]:<10}{values[2]}")
    return "\n".join(lines)


if __name__ == "__main__":
    print(preview())
