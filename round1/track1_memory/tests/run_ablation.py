"""Ablation: switch one memory feature off at a time and run the same tests again.

    python round1/track1_memory/tests/run_ablation.py

Saves tests/ablation_results.json. It does not touch results.json.
"""
import contextlib
import io
import json

import run_tests  # this also lets Python find memory.py in the starter folder
import memory

# (name in the table, switch to turn off). None means everything stays on.
RUNS = [
    ("everything on", None),
    ("minimum score off", "USE_MIN_SCORE"),
    ("glimpses off", "USE_GLIMPSES"),
    ("doors off", "REMEMBER_DOORS"),
]


def run_once(name, switch):
    """Run all the tests with one switch off, then turn it back on."""
    if switch is not None:
        setattr(memory, switch, False)  # same as memory.USE_GLIMPSES = False
    try:
        # Hide the long test output, so that only the table is printed.
        with contextlib.redirect_stdout(io.StringIO()):
            scores = run_tests.run_all()
    finally:
        if switch is not None:
            setattr(memory, switch, True)

    failed = []
    for item in run_tests.results:
        if item["result"] == "FAIL":
            failed.append(f"{item['group']} {item['number']}")
    return {"name": name, "switched_off": switch, "scores": scores, "failed": failed}


def score_text(score):
    return f"{score['passed']}/{score['total']}"


all_runs = []
for run_name, run_switch in RUNS:
    all_runs.append(run_once(run_name, run_switch))

print(f"{'Run':<20}{'Supplied':<10}{'Own':<6}Failed tests")
print("-" * 80)
for run in all_runs:
    supplied = score_text(run["scores"]["supplied"])
    own = score_text(run["scores"]["own"])
    print(f"{run['name']:<20}{supplied:<10}{own:<6}{', '.join(run['failed']) or 'none'}")

output_path = run_tests.HERE / "ablation_results.json"
output_path.write_text(json.dumps(all_runs, indent=2))
print(f"Saved to {output_path}")
