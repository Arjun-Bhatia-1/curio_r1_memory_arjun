"""Track 1 starter. Loading, storage and the interface are done. The thinking is yours.

Replace every `raise NotImplementedError`. You may change anything, as long as the three
Round 2 functions (add_event, get_context, get_start_information) keep their inputs and outputs.
"""
import json
from dataclasses import dataclass, field, asdict
from pathlib import Path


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
        room = situation.get("location_type")
        # Objects in view now, plus those glimpsed through doorways.
        objects = set(situation.get("visible", []))
        for glimpsed in situation.get("glimpses", {}).values():
            objects.update(glimpsed)
        words = set(situation.get("mission", "").lower().replace(",", " ").split())

        results = []
        for experience in self.prior:
            past = experience["situation"]
            if room is None or past.get("location_type") != room:
                continue
            score = 4  # same room
            if objects:
                shared = objects & set(past.get("visible", []))
                score += 3 * len(shared) / len(objects)
            if words:
                past_words = set(past.get("mission", "").lower().replace(",", " ").split())
                score += 3 * len(words & past_words) / len(words)
            if score >= 5:
                results.append((experience, score))

        # The sort is stable, so ties keep the order of the experiences file.
        results.sort(key=lambda pair: pair[1], reverse=True)
        return results[:k]

    # ------------------------------------------------------- current-run layer
    def add_event(self, event):
        self.events.append(event)
        self._update_beliefs(event)

    def _update_beliefs(self, event):
        """TODO: turn an event into Beliefs with provenance. Mark older beliefs it contradicts.
        Left empty so the starter runs. Fill it in."""
        pass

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
            is_move = event["action"]["action"] == "MOVE_TO_ADJACENT_LOCATION"
            if is_move and event["outcome"]["status"] == "success":
                route.append(event["arrived_at"])
        return {"start": start, "route": route}

    # ------------------------------------------------------------- both layers
    def get_context(self, current_observation):
        """-> {"prior": [...], "current_run": [...], "conflicts": [...], "unknowns": [...]}
        unknowns: what memory has no evidence about (a curiosity signal)."""
        raise NotImplementedError

    def consolidate(self, min_support=3):
        """Turn repeated observations into a cautious lesson (a persistent Belief).
        Keep the supporting sources. A counterexample lowers confidence, it doesn't delete."""
        raise NotImplementedError

    def save(self, path):
        Path(path).write_text(json.dumps({"events": self.events,
                                          "beliefs": [asdict(b) for b in self.beliefs]}, indent=2))


def load_events(path):
    return [json.loads(line) for line in Path(path).read_text().splitlines() if line.strip()]
