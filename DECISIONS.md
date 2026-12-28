# Decisions

## Which track to build

* Chose: Memory
* Why: I think the Memory is the most important and interesting part in this project because according to me this is kind of the base for the other verticals i.e. Decision and spatial , like they would have to refer to the Memory a lot in order to write the correct code.
* Considered and rejected: No specific reason for rejecting the other two tracks I just found the Memory track more interesting than the other two so I chose that.

## How to score the past experiences

* Chose: Same kind of room gets 4 points, matching objects get up to 3 and the mission gets up to 3. Anything below 5 is dropped and only the best 3 are kept.
* Why: It is simple and I can work out any score by hand, so if something weird comes up I can see why it happened.
* Considered and rejected: BM25 (a text search method). There are only 22 experiences so it felt like too much for this.

## Which rooms to compare

* Chose: A past experience only counts if it is from the same kind of room. Corridor and hallway are treated as the same thing.
* Why: What happened in some other room can just confuse the robot.
* Considered and rejected: Matching the exact room name only. This is what I had at first, but then my corridor test failed because it was ignoring all the hallway experiences, so I changed it.

## What to do when a door changes

* Chose: Trust what the robot sees right now, and keep the old door records but mark them as replaced.
* Why: The current situation matters the most, so the robot definitely has to trust that. The past is more like a reference to guide it.
* Considered and rejected: Deleting the old record. Then the robot would not even know that the door was locked before, and that is important for its memory.

## How sure the robot should be about a lesson

* Chose: confidence - supporting / (supporting + counterexamples + 1), and it needs at least 3 supporting examples.
* Why: For the kitchen lesson this gives 4/6 = 0.67. The one example that goes against it (the kitchen sign) brings the number down, and because of the +1 it can never be 100% sure.
* Considered and rejected: Ignoring the example that goes against it. The number would look better but it would be hiding a mistake that actually happened.



