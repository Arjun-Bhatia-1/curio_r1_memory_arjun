"""Tests for the Track 1 memory code.

    python round1/track1_memory/tests/run_tests.py

Each test function returns two things: what the code gave, and True/False for pass.
The right answers were decided by hand. Do not change them to make a test pass.
"""
import json
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE.parent
sys.path.insert(0, str(DATA / "starter"))
from memory import Memory, load_events  # noqa: E402

PRIOR = DATA / "prior_experiences.json"
SITUATIONS = {}
for question in json.loads((DATA / "test_situations.json").read_text()):
    SITUATIONS[question["id"]] = question["situation"]

results = []  # one dictionary for every test


# ---------------------------------------------------------------- helpers
def check(group, number, checks, right_answer, test):
    """Run one test, print it, and remember the result."""
    try:
        got, passed = test()
    except Exception as error:  # a crash is a FAIL, and the other tests still run
        got, passed = f"CRASHED: {type(error).__name__}: {error}", False

    result = "PASS" if passed else "FAIL"
    print(f"[{group} {number}] {result}")
    print(f"  Checks:       {checks}")
    print(f"  Right answer: {right_answer}")
    print(f"  My code gave: {got}")
    print()
    results.append({"group": group, "number": number, "checks": checks,
                    "right_answer": right_answer, "got": got, "result": result})


def print_score(group):
    """Print and return the score for one group of tests."""
    total = 0
    passed = 0
    for item in results:
        if item["group"] == group:
            total += 1
            if item["result"] == "PASS":
                passed += 1
    percent = round(100 * passed / total, 1)
    print(f"{group} cases: {passed}/{total} ({percent}%)")
    return {"passed": passed, "total": total, "percent": percent}


def example_memory():
    """The same memory as run_demos.py: the example run plus the step 12 event."""
    mem = Memory(PRIOR)
    for event in load_events(DATA / "current_run_example.jsonl"):
        mem.add_event(event)
    mem.add_event({"step": 12, "location_id": "L1",
                   "observed": [{"label": "plant", "attributes": {}}],
                   "action": {"action": "EXPLORE"},
                   "outcome": {"status": "success"}, "arrived_at": "L1"})
    return mem


def move(step, room, direction, arrived_at, reason=None):
    """Make a move event. Giving a reason means that the move failed."""
    if reason is None:
        outcome = {"status": "success"}
    else:
        outcome = {"status": "failed", "reason": reason}
    return {"step": step, "location_id": room, "observed": [],
            "action": {"action": "MOVE_TO_ADJACENT_LOCATION", "direction": direction},
            "outcome": outcome, "arrived_at": arrived_at}


def find_door(mem, room, direction):
    """Return what get_context says about one door, or None."""
    for door in mem.get_context({"location_id": room})["current_run"]:
        if door["direction"] == direction:
            return door
    return None


def get_ids(retrieved):
    return [experience["id"] for experience, score in retrieved]


# ---------------------------------------------------------------- supplied cases
def supplied_1():
    got = get_ids(example_memory().retrieve(SITUATIONS["q1_retrieve"]))
    return got, got == ["exp_003", "exp_013", "exp_019"]


def supplied_2():
    got = example_memory().last_seen_at("L1")
    labels = [item["label"] for item in got["observed"]]
    return got, got["step"] == 12 and got["location_id"] == "L1" and labels == ["plant"]


def supplied_3():
    got = example_memory().failed_actions()
    if len(got) != 1:
        return got, False
    fail = got[0]
    passed = (fail["step"] == 4 and fail["location_id"] == "L1"
              and fail["action"] == "MOVE_TO_ADJACENT_LOCATION"
              and fail["direction"] == "N" and fail["reason"] == "door_locked")
    return got, passed


def supplied_4():
    observation = {"location_id": "L1", **SITUATIONS["q3_conflict"]}
    got = example_memory().get_context(observation)["conflicts"]
    if len(got) != 1:
        return got, False
    return got, got[0]["experience_id"] == "exp_001" and got[0]["failed_now_at"] == "step:4"


def supplied_5():
    got = example_memory().get_start_information()
    return got, got == {"start": "L0", "route": ["L0", "L1", "L3", "L5", "L4", "L7", "L4"]}


def supplied_6():
    got = get_ids(example_memory().retrieve(SITUATIONS["q5_unknown"]))
    return got, got == []


def supplied_7():
    mem = Memory(PRIOR)
    for event in load_events(DATA / "current_run_door_changes.jsonl"):
        mem.add_event(event)
    door = find_door(mem, "L1", "N")
    history = [[item["step"], item["state"]] for item in door["history"]]
    got = {"now": door["state"], "source": door["source"], "history": history}
    return got, got == {"now": "locked", "source": "step:9",
                        "history": [[2, "locked"], [6, "open"], [9, "locked"]]}


def supplied_8():
    got = []
    for lesson in example_memory().consolidate():
        if lesson.persistence == "persistent":
            got.append({"fact": lesson.fact, "supporting": lesson.supporting,
                        "counterexamples": lesson.counterexamples,
                        "confidence": lesson.confidence})
    if len(got) != 1:
        return got, False
    passed = (len(got[0]["supporting"]) == 4 and got[0]["counterexamples"] == ["exp_012"]
              and got[0]["confidence"] == 0.67)
    return got, passed


# ---------------------------------------------------------------- my own cases
def own_1():
    mem = Memory(PRIOR)
    mem.add_event(move(1, "A", "N", "A", "door_locked"))
    mem.add_event(move(2, "A", "N", "B"))
    mem.add_event(move(3, "B", "S", "A"))  # walk back to A to try the door again
    mem.add_event(move(4, "A", "N", "A", "door_locked"))
    mem.add_event(move(5, "A", "N", "B"))
    door = find_door(mem, "A", "N")
    statuses = [item["status"] for item in door["history"]]
    got = {"now": door["state"], "entries": len(statuses),
           "replaced": statuses.count("contradicted")}
    return got, got == {"now": "open", "entries": 4, "replaced": 3}


def own_2():
    mem = Memory(PRIOR)
    mem.add_event(move(1, "A", "N", "A", "door_locked"))
    mem.add_event(move(2, "A", "E", "B"))  # walk to B
    mem.add_event(move(3, "B", "N", "C"))
    got = {}
    for room in ["A", "B"]:
        door = find_door(mem, room, "N")
        replaced = [item["status"] for item in door["history"]].count("contradicted")
        got[room] = {"now": door["state"], "replaced": replaced}
    return got, got == {"A": {"now": "locked", "replaced": 0},
                        "B": {"now": "open", "replaced": 0}}


def own_3():
    mem = Memory(PRIOR)
    mem.add_event(move(1, "A", "S", "A", "no_doorway"))
    got = mem.get_context({"location_id": "A"})
    passed = False
    for part in got.values():
        for item in part:
            # One item must have both the direction and the reason.
            if isinstance(item, dict) and item.get("direction") == "S":
                if "no_doorway" in json.dumps(item):
                    passed = True
    return got, passed


def own_4():
    retrieved = Memory(PRIOR).retrieve({"location_type": "corridor",
                                        "visible": ["plant", "doorway"],
                                        "mission": "find cup"})
    got = []
    for experience, score in retrieved:
        got.append([experience["id"], experience["situation"]["location_type"]])
    return got, "hallway" in [room for experience_id, room in got]


def own_5():
    got = get_ids(Memory(PRIOR).retrieve({"location_type": "study", "visible": ["sofa"],
                                          "mission": "check the window"}))
    return got, got == []


def own_6():
    mem = Memory(PRIOR)
    mem.add_event(move(1, "A", "N", "B"))
    mem.add_event({"step": 2, "location_id": "B", "observed": [],
                   "action": {"action": "RETURN"},
                   "outcome": {"status": "success"}, "arrived_at": "A"})
    got = mem.get_start_information()["route"]
    return got, got == ["A", "B", "A"]


def own_7():
    got = get_ids(Memory(PRIOR).retrieve({"location_type": "hallway",
                                          "visible": ["plant", "doorway"],
                                          "mission": "find cup"}))
    return got, "exp_009" in got and "exp_010" in got


def own_8():
    mem = Memory(PRIOR)
    mem.add_event({"step": 1, "location_id": "A",
                   "observed": [{"label": "sign", "attributes": {"text": "KITCHEN"}}],
                   "action": {"action": "EXPLORE"},
                   "outcome": {"status": "success"}, "arrived_at": "A"})
    got = [lesson.fact for lesson in mem.consolidate()]
    # Simple text check: is a sign one of the choices in an "x, y or z" list?
    # It can be fooled by new wording, so read the printed lesson too.
    sign_is_enough = False
    for fact in got:
        for choice in fact.replace(" or ", ",").split(","):
            if "sign" in choice and "," in fact.replace(" or ", ","):
                sign_is_enough = True
    return got, len(got) > 0 and not sign_is_enough


def own_9():
    got = get_ids(Memory(PRIOR).retrieve(SITUATIONS["q2_kitchen_glimpse"]))
    return got, len(got) > 0 and got[0] == "exp_022"


# ---------------------------------------------------------------- run everything
def run_all():
    """Run every test, print the scores and return them. Does not save anything."""
    results.clear()  # start empty, because run_ablation.py calls this several times
    check("Supplied", 1, "retrieve() for a dining room with a table and cup",
          "exp_003, exp_013, exp_019 in that order", supplied_1)
    check("Supplied", 2, "a new observation can be read back",
          "step 12, plant in L1", supplied_2)
    check("Supplied", 3, "failed_actions() for the example run",
          "one failed move: step 4, L1, north, door_locked", supplied_3)
    check("Supplied", 4, "conflicts between the past and this run",
          "one conflict: exp_001 against step 4", supplied_4)
    check("Supplied", 5, "the start room and the route",
          "start L0, route L0, L1, L3, L5, L4, L7, L4", supplied_5)
    check("Supplied", 6, "retrieve() for a garage, which memory has never seen",
          "nothing", supplied_6)
    check("Supplied", 7, "the north door of L1 now, and its history",
          "locked now (step 9), history locked, open, locked from steps 2, 6, 9", supplied_7)
    check("Supplied", 8, "the lesson from consolidate()",
          "one persistent lesson, 4 supporting, exp_012 as counterexample, confidence 0.67",
          supplied_8)

    check("Own", 1, "a north door that is locked, open, locked, open",
          "open now, 4 entries in the history, 3 of them replaced", own_1)
    check("Own", 2, "A's north door is locked, then B's north door opens",
          "A stays locked, B is open, neither replaces the other", own_2)
    check("Own", 3, "the robot tries south and gets no_doorway",
          "get_context reports that there is no doorway south", own_3)
    check("Own", 4, "corridor with a plant and doorway, mission 'find cup'",
          "at least one hallway experience is in the results", own_4)
    check("Own", 5, "study with a sofa, mission 'check the window'",
          "nothing", own_5)
    check("Own", 6, "A to B, then RETURN arrives at A",
          "route is A, B, A", own_6)
    check("Own", 7, "hallway with a plant and doorway, mission 'find cup'",
          "both exp_009 and exp_010 are in the results", own_7)
    check("Own", 8, "the robot sees only a kitchen sign, then consolidate()",
          "the lesson does not say a sign alone means a kitchen, it needs more clues", own_8)
    check("Own", 9, "hallway with a fridge and stove glimpsed to the west",
          "exp_022 comes first, it is about recognising a kitchen through a doorway", own_9)

    print("=" * 40)
    return {"supplied": print_score("Supplied"), "own": print_score("Own")}


# Only when this file is run directly, not when run_ablation.py imports it.
if __name__ == "__main__":
    scores = run_all()
    (HERE / "results.json").write_text(json.dumps({"scores": scores, "tests": results}, indent=2))
    print(f"Saved to {HERE / 'results.json'}")
