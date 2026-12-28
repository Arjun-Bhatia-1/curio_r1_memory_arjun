# Curio Round 1: Track 1 (Memory)

This is my Round 1 project for the Curio recruitment kit. I did Track 1, Memory.

Curio is a robot that explores a house to find an object. My code is its memory. It can:

- find past experiences that match the room it is in now
- remember what happened in this run: rooms visited, failed actions and the route
- remember if a door was open or locked, and keep the history when it changes
- point out when a past experience and this run disagree
- list the directions it has not tried yet
- turn repeated clues into one careful lesson about kitchens

My code is in `round1/track1_memory/starter/memory.py`.

Screen recording (about 6 minutes): https://drive.google.com/file/d/1gPtZcY04r4sBZdUJlFNYUg_2CNPIi8Ag/view?usp=sharing

## Install

I used Python 3.13.17. The kit needs Python 3.10 or newer. The only package to install is Pillow.

```powershell
git clone https://github.com/Arjun-Bhatia-1/curio_r1_memory_arjun.git
cd curio_r1_memory_arjun
python -m pip install -r requirements.txt
python smoke_test.py
```

The smoke test should end with `all good, pick a track`.

I call `curio_r1_memory_arjun` the **main folder** below.

## Run it

**Demos.** Run these from the `round1/track1_memory` folder. Start in the main folder:

```powershell
cd round1/track1_memory
python starter/run_demos.py
cd ../..
```

All 8 demos should say `ok`. The results are saved in `round1/track1_memory/outputs/`.
The last line takes you back to the main folder.

**My tests.** Run this from the main folder:

```powershell
python round1/track1_memory/tests/run_tests.py
```

It prints every test and saves `round1/track1_memory/tests/results.json`.
Own test 7 will say `FAIL`. I know about this one (see below).

**Ablation.** This switches off one feature at a time and runs the same tests again.
Run this from the main folder:

```powershell
python round1/track1_memory/tests/run_ablation.py
```

It prints a table and saves `round1/track1_memory/tests/ablation_results.json`.

## Results

| tests | score |
|---|---|
| Supplied cases | 8/8 |
| My own cases | 8/9 (test 7 fails) |

Ablation:

| run | supplied | own | failed tests |
|---|---|---|---|
| everything on | 8/8 | 8/9 | Own 7 |
| minimum score off | 8/8 | 7/9 | Own 5, 7 |
| glimpses off | 8/8 | 7/9 | Own 7, 9 |
| door memory off | 6/8 | 5/9 | Supplied 4, 7 and Own 1, 2, 3, 7 |

Door memory matters most. Turning it off breaks the most tests.

## Interface changes

I did not rename or remove any function. I only added:

- Three on/off switches for the ablation: `USE_MIN_SCORE`, `USE_GLIMPSES` and `REMEMBER_DOORS`.
  They are at the top of `memory.py` and are normally all `True`.
- A `no_doorway` state. `get_context()` can now say that a direction has no doorway,
  as well as `open` or `locked`.

## What isn't finished

- **Own test 7 still fails.** It expects both `exp_009` and `exp_010`. They get the same score as
  `exp_007`, but `retrieve()` returns only the top 3. `exp_010` is left out because it comes later
  in the file.
- **Past experiences don't work with the simulator yet.** `get_context()` needs the room type and
  the mission to find them. The simulator doesn't send those, so the `prior` and `conflicts` lists
  come back empty.
- **A long `RETURN` only adds the last room to the route.** The rooms it passes on the way are missing.
- **The kitchen lesson uses a fixed list of clues:** fridge, stove, sink and counter.
  It does not find new clues by itself.

## More about the project

- [writeup.md](writeup.md)
- [DEVLOG.md](DEVLOG.md)
- [DECISIONS.md](DECISIONS.md)
- [AI_USE.md](AI_USE.md)
- [agent/SETUP.md](agent/SETUP.md)
