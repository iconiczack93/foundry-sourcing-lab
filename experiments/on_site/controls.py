import json
import onsite


def tests():
    # Conditional software controls. Short made-up cases, independent of the writer.
    cases = [
        (
            "Alder unloaded the frame. Beacon verified.",
            ["done", "A", "", "", "B", "", "literal"],
            "Alder",
        ),
        (
            "Beacon verified. The frame was unloaded.",
            ["done", "", "", "", "B", "", "unbound"],
            "open",
        ),
        (
            "Only Alder or Beacon unloaded it. Beacon checked.",
            ["done", "", "AB", "", "B", "", "overlap"],
            "open",
        ),
        (
            "Only Alder or Beacon unloaded it. A different crew, Beacon, checked.",
            ["done", "", "AB", "", "B", "B", "must differ"],
            "Alder",
        ),
        (
            "Alder or Beacon had access, among others. Beacon checked separately. Unloaded.",
            ["done", "", "", "", "B", "B", "incomplete"],
            "open",
        ),
        (
            "Only Alder or Beacon unloaded it. Beacon did not.",
            ["done", "", "AB", "B", "", "", "negative"],
            "Alder",
        ),
        (
            "Alder is booked for unloading.",
            ["unknown", "", "", "", "", "", "plan"],
            "open",
        ),
        (
            "Alder unloaded it. Correction, Beacon did.",
            ["done", "B", "", "", "", "", "retracted"],
            "Beacon",
        ),
        (
            "One slip says only Alder. Another says only Beacon.",
            ["conflict", "AB", "", "", "", "", "incompatible"],
            "conflict",
        ),
        (
            "Alder and Beacon unloaded the frame together.",
            ["joint", "AB", "", "", "", "", "shared"],
            "open",
        ),
    ]
    inputs = []
    for note, tags, target in cases:
        x = onsite.row(note, tags)
        assert onsite.decide(x) == target
        inputs.append(
            dict(domain="logistics", question="Who unloaded the frame?", note=note)
        )
    return inputs


if __name__ == "__main__":
    print(len(tests()), "controls passed")
