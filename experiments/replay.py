"""Proof Run v1. Replay existing checks with fictional data in a temporary directory."""

import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def run(folder, *args):
    # Sibling imports come from the temporary copy. Ignore environment overrides,
    # user packages and bytecode caches in all child processes.
    result = subprocess.run(
        [sys.executable, "-E", "-s", "-B", *args],
        cwd=folder,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    if result.returncode:
        raise RuntimeError(f"{args} failed in {folder.name}\n{result.stdout}")
    return result.stdout


def read(folder, name):
    return json.loads((folder / name).read_text(encoding="utf-8"))


def copy_sources(work, directory, files):
    dest = work / directory
    for file in files.split():
        target = dest / file
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(ROOT / directory / file, target)
    return dest


def forge(work):
    path = copy_sources(
        work,
        "skills/forge-review/scripts",
        "forge.py test_dispatch.py test_external.py test_forge.py",
    )
    report = run(path, "-m", "unittest", "discover", "-s", ".", "-q")
    assert "Ran 25 tests" in report and report.strip().endswith("OK"), report
    print("Forge      25 offline tests passed")


def switchyard(work):
    path = copy_sources(
        work,
        "experiments/switchyard",
        "controls.py foundry.py switchyard.py trial.py boundary.py "
        "loose_slip.py qa/counterexample.py",
    )
    (path / "trial").mkdir()
    print("Switchyard", run(path, "controls.py").strip())
    for phase in ("practice", "test"):
        run(path, "trial.py", phase, "trial")
    practice = read(path, "trial/practice-hashes.json")
    holdout = read(path, "trial/test-hashes.json")
    assert len(set(practice)) == len(practice) == 2000
    assert len(set(holdout)) == len(holdout) == 6000
    assert set(practice).isdisjoint(holdout)
    summary = read(path, "trial/test.json")["summary"]
    independent = json.loads(run(path, "qa/counterexample.py"))
    assert independent["counts"]["n"] == summary["n"] == 6000
    assert summary["control_changes"] == summary["wrong_crew"] == 0
    reopened = json.loads(run(path, "boundary.py"))["gained"]["open"]
    assert reopened == summary["gained"] == 637
    fragile = json.loads(run(path, "loose_slip.py"))["counts"]
    assert fragile["copy_misses"] == 17
    print(
        f"           {summary['n']:,} test orders. All {reopened} additional assignments reopened with an incomplete roster."
    )
    print("           Removing a single copy missed 17 false assignments.")


def on_site(work):
    path = copy_sources(work, "experiments/on_site", "controls.py onsite.py")
    print("On Site   ", run(path, "controls.py").strip())


def second_lives(work):
    path = copy_sources(
        work,
        "experiments/second_lives",
        "credit.py check_lessons.py world/settings.json world/scenarios.json "
        "world/make.py world/read.py world/measure.py world/whole.py world/late.py "
        "tests/recount.py tests/whole_recount.py tests/audit.py",
    )
    print("Exact Part", run(path, "check_lessons.py").strip())
    for command in (
        ("world/make.py", "truth"),
        ("world/make.py", "observe"),
        ("world/read.py",),
        ("world/measure.py",),
        ("tests/recount.py",),
        ("world/whole.py",),
        ("tests/whole_recount.py",),
        ("tests/audit.py",),
        ("world/late.py",),
    ):
        run(path, *command)
    checks = read(path, "tests/recount.json")
    whole = read(path, "tests/whole-checked.json")
    assert checks["paired_answers"] == 39000 and checks["checked_result_cells"] == 117
    assert whole["distinct_events"] == 15000 and whole["states_checked"] == 90000
    scores = read(path, "world/whole.json")["scores"]
    assert {
        arm: (scores[arm].get("wrong", 0), scores[arm].get("missed", 0))
        for arm in ("lost", "year", "strict", "reissue")
    } == {"lost": (939, 0), "year": (325, 0), "strict": (0, 1849), "reissue": (0, 0)}
    assert sum(read(path, "world/late.json")["total"].values()) == 15000
    print("Second Lives   39,000 packets and 90,000 assignment states checked")
    print("Condition                  Wrong credits   Missed contributions")
    for key, label in [
        ("lost", "Missing index entry"),
        ("year", "Check available dates"),
        ("strict", "Require dates"),
        ("reissue", "Exact event IDs"),
    ]:
        row = scores[key]
        print(f"{label:<26} {row.get('wrong', 0):>13,}   {row.get('missed', 0):>20,}")


def main():
    if not __debug__:
        raise SystemExit("Run with Python assertions enabled.")
    with tempfile.TemporaryDirectory() as name:
        work = Path(name)
        for suite in (forge, switchyard, on_site, second_lives):
            suite(work)
    print("Replay complete. These checks cover fictional examples only.")


if __name__ == "__main__":
    main()
