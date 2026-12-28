# AI use

| agent and model | what you used it for | which files / parts |
|---|---|---|
| Claude Code, Opus 5.5 | Just practising how to use it | No project code |
| Claude Code, Opus 5.6 | Writing the code after I said yes to its plan, explaining the code to me, README and SETUP | `memory.py` (everything except `visited()`), `tests/run_tests.py`, `tests/run_ablation.py`, `README.md`, `agent/SETUP.md` |
| Claude in a chat, as my coach | Explaining concepts, helping with prompts and tests, checking results and first drafts of the documents | `agent/redact_logs.py` and the `.md` files |

How you split the work before handing it to the agent:

I didn't ask for everything in one go. I did a few functions at a time, like first `retrieve()`, then the run history, then the doors, then the lesson. Every time it had to show me the plan first and it couldn't write any code until I said yes. Then I ran the demos to see if the output was actually correct, and I made it explain the code line by line because I'm still learning. For the tests I decided the right answers first, and only fixed the code after I saw what was failing.

One thing the agent got wrong, and how you caught it:

When it made the door memory, it ignored the case where there is no doorway at all. So if the robot tried to go south and there was nothing there, south just disappeared, it wasn't in the known doors and not in the unknowns either. The demos didn't show this, all 8 of them said ok. I caught it with my own test 3, because I had already decided that the memory should report it. After that I got it fixed.

One part you wrote or rewrote fully yourself, and why:

`visited()`, it gives the rooms that the robot has been to, in order. It was one of the simpler functions so I wanted to try it on my own. I got some help with the idea and the Python syntax, but I wrote the code myself in IDLE. First I wrote `self.event` instead of `self.events`, so I had to fix that.

If you used a mock instead of a real model (Decision track), say which behaviour you tested without one:

I did the Memory track so this one doesn't apply.
