# Track 1: Memory

So basically I made the memory for a robot that goes around a house and tries to find something, like a cup. The tricky part is that it has some experiences from older runs, but it can't just blindly believe them because things in the house can change (like a door that was open before can be locked now).

## How it works

There are two memories and I kept them separate. The first one is the past experiences, which are the 22 examples in `prior_experiences.json`. I just load them as a list and never change them. The second one is for the current run. Everything the robot does gets saved in a list of events, and from those I also make small notes called beliefs, like "door N of L1 is locked". Every belief has the room, the step it came from, how confident it is, its status, and if it is temporary or persistent.

To find a useful past experience I give every one of them a score. It gets 4 points if it is the same kind of room (if the room is different it gets skipped), up to 3 points for matching objects and up to 3 for matching words in the mission. If the score is below 5 I drop it, and out of the rest only the best 3 are returned. Like for a dining room with a table and a cup it gives exp_003 (10), exp_013 (8.5) and exp_019 (7). For a garage it gives nothing, and that is correct because the robot has never seen a garage. Things it only glimpses through a doorway are counted too.

Then there are the doors. If the robot goes through a door then it was open at that step, and if it gets `door_locked` then it was locked. I don't delete the old belief, I only mark it as replaced. For example, in the door file they gave us, the north door of L1 was locked at step 2, then it was open at step 6 (so step 6 replaced step 2), and then it was locked again at step 9 (so step 9 replaced step 6). So right now it is locked, but the robot still remembers the whole history.

And if a past experience says the door worked but it is locked right now, the robot gets to see both, but it trusts what is happening now. The current situation matters the most, the past is only there as a reference to guide it.

The last part is learning a lesson. 4 of the kitchen experiences (exp_002, exp_004, exp_014, exp_022) had a fridge, stove or counter. So the robot learns that "a room with a fridge, stove, sink or counter is probably a kitchen". But exp_012 goes against this, the robot saw a kitchen sign there and it wasn't actually the kitchen. I didn't throw that one away, I kept it as a counterexample. So the confidence is 4 / (4 + 1 + 1) = 0.67. If exp_012 wasn't there it would be 0.8.

## Results

For every test I decided the right answer first and then ran it. It only gets a point if the output matches that answer. The script is `round1/track1_memory/tests/run_tests.py`.

| | Supplied cases | My own cases |
|---|---|---|
| First time I ran it | 8/8 (100%) | 3/8 (37.5%) |
| After fixing four problems | 8/8 (100%) | 7/8 (87.5%) |
| After adding test 9 | 8/8 (100%) | 8/9 (88.9%) |

So passing all the demos didn't really mean that everything was fine, I only got 3 out of 8 on my own tests at first. In my tests I tried stuff like a door that changes three times, two rooms that both have a north door, a doorway that doesn't exist, and the robot using RETURN.

One thing to keep in mind is that I fixed the code after seeing these same tests. So 8/9 doesn't mean it will do this well in a totally new house.

## Ablation

Here I turned off one feature at a time and ran the same tests again. The script is `round1/track1_memory/tests/run_ablation.py`.

| What I turned off | Supplied | Own | Tests that failed |
|---|---|---|---|
| Nothing | 8/8 | 8/9 | own 7 |
| Minimum score | 8/8 | 7/9 | own 5, 7 |
| Glimpses | 8/8 | 7/9 | own 7, 9 |
| Door memory | 6/8 | 5/9 | supplied 4, 7 and own 1, 2, 3, 7 |

Door memory matters the most by far. Without it the robot has no clue which doors are locked, so it can't even tell when the past is wrong.

Without the minimum score, a study that has nothing in common with the past still gives exp_008, only because that one is also a study. And without glimpses, the robot sees a fridge and stove through the doorway but misses exp_022, which is literally about that. My first 8 tests didn't check glimpses at all, so I added test 9 for it.

## Where it fails

### 1. Two memories about the same door (not fixed)

The input was a hallway with a plant and a doorway, and the mission was "find cup". It gave exp_001, exp_007 and exp_009, but it should have given exp_010 also. exp_009 says the north door was locked and exp_010 says it was open on a later day, so right now the robot only gets half the story.

This happens because exp_007, exp_009 and exp_010 all have the same score (8.5) and only 3 can be returned. When there is a tie it just goes by the order in the file, and exp_010 comes last.

### 2. Corridor and hallway (fixed, but not perfectly)

This time the input was a corridor with a plant and a doorway, with the same mission. It only gave the corridor ones, exp_017 and exp_011. It should have given some hallway ones too, because a corridor and a hallway are pretty much the same thing.

The reason was that the room names had to match exactly. Now I treat both as the same. But this made a new problem, all 3 results are hallways now and exp_017, which is an actual corridor, gets left out.

### 3. Doorway that doesn't exist (fixed)

Here the robot tries to go south and gets `no_doorway`. The memory gave nothing at all. South wasn't in the known doors and it wasn't in the unknowns either, it just disappeared. It should have said that there is no doorway there, so that the robot doesn't try it again.

The code only cared about open and locked and ignored everything else. Now it saves `no_doorway` also.

There were two more that got fixed. RETURN wasn't being added to the route, and the lesson was saying that a kitchen sign means it is a kitchen, even though exp_012 shows that a sign can be misleading.

### Biggest limitation

Every door gets a confidence of 0.9 and it stays 0.9 forever. So a door that was locked 50 steps ago is trusted the same as one the robot just tried. Also `get_context()` needs the room type and the mission to find past experiences, and the simulator doesn't send those on its own.

## What I would try next

First I would fix test 7. If two past experiences say opposite things about the same door, the robot should get to see both of them, and if the scores are tied it should take the newer one first. After that I would make the confidence of a door slowly go down as more steps pass. And I would try it on a house that I haven't seen, because that would be the real test.
