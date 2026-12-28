"""Track 1 starter. Loading, storage and the interface are done. The thinking is yours.

Replace every `raise NotImplementedError`. You may change anything, as long as the three
Round 2 functions (add_event, get_context, get_start_information) keep their inputs and outputs.
"""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path

# On/off switches for the ablation (tests/run_ablation.py). Normally all are True.
USE_MIN_SCORE = True    # retrieve(): drop experiences that score below 5
USE_GLIMPSES = True     # retrieve(): count objects glimpsed through doorways
REMEMBER_DOORS = True   # _update_beliefs(): save what each move says about a door


@dataclass
class Belief:
    """One remembered fact, with where it came from (provenance)."""
    fact: str                      # e.g. "door N of L1 is locked"
    location: str | None           # e.g. "L1"
    source: str                    # step number ("step:9") or experience id ("exp_001")
    observed_at: int | str         # step number, or a date for prior experiences
    confidence: float              # 0 to 1
    status: str = "known"          # known | unknown | inferred | contradicted
    kind: str = "observed"         # observed | inferred
    persistence: str = "temporary" # persistent (e.g. "kitchens have fridges") | temporary (e.g. "door locked now")
    supporting: list = field(default_factory=list)   # sources that agree
    counterexamples: list = field(default_factory=list)


class Memory:
    def __init__(self, prior_path):
        self.prior = json.loads(Path(prior_path).read_text())
        self.events = []      # current-run events, in order
        self.beliefs = []     # Belief objects, built from events and consolidation

    # ------------------------------------------------------------ prior layer
    def retrieve(self, situation, k=3):
        """Return up to k relevant prior experiences as [(experience, score), ...].
        Return [] when nothing is relevant (test q5_unknown)."""
        same_room = {"corridor": "hallway"}  # two names for the same kind of room
        room = situation.get("location_type")
        room = same_room.get(room, room)
        # Objects in view now, plus those glimpsed through doorways.
        objects = set(situation.get("visible", []))
        if USE_GLIMPSES:
            for glimpsed in situation.get("glimpses", {}).values():
                objects.update(glimpsed)
        words = set(situation.get("mission", "").lower().replace(",", " ").split())

        results = []
        for experience in self.prior:
            past = experience["situation"]
            past_room = past.get("location_type")
            if room is None or same_room.get(past_room, past_room) != room:
                continue
            score = 4  # same room
            if objects:
                shared = objects & set(past.get("visible", []))
                score += 3 * len(shared) / len(objects)
            if words:
                past_words = set(past.get("mission", "").lower().replace(",", " ").split())
                score += 3 * len(words & past_words) / len(words)
            if score >= 5 or not USE_MIN_SCORE:
                results.append((experience, score))

        # The sort is stable, so ties keep the order of the experiences file.
        results.sort(key=lambda pair: pair[1], reverse=True)
        return results[:k]

    # ------------------------------------------------------- current-run layer
    def add_event(self, event):
        self.events.append(event)
        self._update_beliefs(event)

    def _update_beliefs(self, event):
        """Save what a move attempt tells us about a door, as a new Belief.
        If the door changed, the older belief is marked contradicted, never deleted."""
        if not REMEMBER_DOORS:
            return
        action = event["action"]
        outcome = event["outcome"]
        if action["action"] != "MOVE_TO_ADJACENT_LOCATION":
            return

        if outcome["status"] == "success":
            state = "open"
        elif outcome.get("reason") == "door_locked":
            state = "locked"
        elif outcome.get("reason") == "no_doorway":
            state = "no_doorway"
        else:
            return  # any other failure tells us nothing about the door

        room = event["location_id"]
        door = f"door {action['direction']} of {room} is "
        source = f"step:{event['step']}"
        new_belief = Belief(fact=door + state, location=room, source=source,
                            observed_at=event["step"], confidence=0.9)

        # Compare with the last thing we knew about this door.
        for old in reversed(self.beliefs):  # newest first
            if old.fact.startswith(door):
                if old.fact == new_belief.fact:
                    new_belief.supporting.append(old.source)
                else:
                    old.status = "contradicted"
                    old.counterexamples.append(source)  # the step that replaced it
                break

        self.beliefs.append(new_belief)

    def visited(self):
        rooms=[]
        for event in self.events:
            if event["location_id"] not in rooms:
                rooms.append(event["location_id"])
            if event["arrived_at"] not in rooms:
                rooms.append(event["arrived_at"])    
        return rooms

    def last_seen_at(self, location_id):
        """Return the most recent event in this room, or None if the robot was never there."""
        for event in reversed(self.events):  # newest first
            if event["location_id"] == location_id:
                return {
                    "step": event["step"],
                    "location_id": event["location_id"],
                    "observed": event["observed"],
                    "source": f"step:{event['step']}",
                }
        return None

    def failed_actions(self):
        """Return one item for every failed action, oldest first."""
        failures = []
        for event in self.events:
            if event["outcome"]["status"] == "failed":
                failures.append({
                    "step": event["step"],
                    "location_id": event["location_id"],
                    "action": event["action"]["action"],
                    # .get() gives None when there is no direction (e.g. INSPECT).
                    "direction": event["action"].get("direction"),
                    "reason": event["outcome"].get("reason"),
                    "source": f"step:{event['step']}",
                })
        return failures

    def get_start_information(self):
        """-> {"start": "L0", "route": ["L0", "L1", ...]}"""
        if not self.events:
            return {"start": None, "route": []}

        start = self.events[0]["location_id"]
        route = [start]
        for event in self.events:
            is_move = event["action"]["action"] in ["MOVE_TO_ADJACENT_LOCATION", "RETURN"]
            if is_move and event["outcome"]["status"] == "success":
                route.append(event["arrived_at"])
        return {"start": start, "route": route}

    # ------------------------------------------------------------- both layers
    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}
        unknowns: what memory has no evidence about (a curiosity signal)."""
        room = current_observation["location_id"]

        # 1. prior: what past experiences say
        retrieved = self.retrieve(current_observation)
        prior = []
        for experience, score in retrieved:
            prior.append({
                "id": experience["id"],
                "score": score,
                "action": experience["action"],
                "outcome": experience["outcome"],
                "lesson": experience["lesson"],
            })

        # 2. current_run: each door we tried in this room, with its history
        doors = {}  # direction -> what we know about that door
        for belief in self.beliefs:  # oldest first
            if belief.location != room or not belief.fact.startswith("door "):
                continue
            # "door N of L1 is locked" -> direction is word 1, state is the last word
            words = belief.fact.split()
            direction = words[1]
            state = words[-1]
            if direction not in doors:
                doors[direction] = {"direction": direction, "location_id": room, "history": []}

            # Beliefs are in order, so the newest one is written last and wins.
            door = doors[direction]
            door["state"] = state
            door["source"] = belief.source
            door["confidence"] = belief.confidence
            door["history"].append({
                "step": belief.observed_at,
                "state": state,
                "status": belief.status,
                "replaced_by": belief.counterexamples[0] if belief.counterexamples else None,
                "supporting": belief.supporting,
            })

        # 3. conflicts: it worked in the past, but the door is locked now
        conflicts = []
        for experience, score in retrieved:
            action = experience["action"]
            if action["action"] != "MOVE_TO_ADJACENT_LOCATION" or experience["outcome"] != "success":
                continue
            door = doors.get(action["direction"])
            if door and door["state"] == "locked":
                conflicts.append({
                    "experience_id": experience["id"],
                    "direction": action["direction"],
                    "past_says": experience["lesson"],
                    "failed_now_at": door["source"],
                    "reason": "door_locked",
                    "trust": "current_run",
                })

        # 4. unknowns: directions we have not tried from this room
        tried = set()
        for event in self.events:
            if event["location_id"] == room and event["action"]["action"] == "MOVE_TO_ADJACENT_LOCATION":
                tried.add(event["action"]["direction"])
        if "exits" in current_observation:
            directions = [door_exit["direction"] for door_exit in current_observation["exits"]]
        else:
            directions = ["N", "E", "S", "W"]
        unknowns = [direction for direction in directions if direction not in tried]

        return {"prior": prior, "current_run": list(doors.values()),
                "conflicts": conflicts, "unknowns": unknowns}

    def consolidate(self, min_support=3):
        """Turn repeated observations into a cautious lesson (a persistent Belief).
        Keep the supporting sources. A counterexample lowers confidence, it doesn't delete."""
        clues = ["fridge", "stove", "sink", "counter"]
        fact = "a room with a fridge, stove, sink or counter is probably a kitchen"

        supporting = []
        counterexamples = []
        dates = []
        for experience in self.prior:
            if "kitchen" not in experience["tags"]:
                continue
            dates.append(experience["last_seen"])
            saw_clue = False
            for item in experience["situation"]["visible"]:
                if item in clues:
                    saw_clue = True
            if saw_clue:
                supporting.append(experience["id"])
            else:
                counterexamples.append(experience["id"])  # e.g. a misleading sign

        if len(supporting) < min_support:
            return []

        # Already learned: return the saved lesson instead of adding it twice.
        for belief in self.beliefs:
            if belief.fact == fact:
                return [belief]

        # The extra 1 means the confidence never reaches 1.
        confidence = len(supporting) / (len(supporting) + len(counterexamples) + 1)
        lesson = Belief(fact=fact, location=None, source=",".join(supporting),
                        observed_at=max(dates),  # newest date (YYYY-MM-DD sorts correctly)
                        confidence=round(confidence, 2),
                        status="inferred", kind="inferred", persistence="persistent",
                        supporting=supporting, counterexamples=counterexamples)
        self.beliefs.append(lesson)
        return [lesson]

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
