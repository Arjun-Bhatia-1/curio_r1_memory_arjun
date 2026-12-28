# Agent setup

## Tools

- Agent and model, practice: Claude Code v2.1.322 with Opus 5.5
- Agent and model, real work: Claude Code v2.1.358 with Opus 5.6
- Other AI: Claude in chat. It guided me like a coach.
- Editor and extensions: IDLE, no extensions
- Python version: 3.13.17
- Git version: 2.56
- Shell: PowerShell 5.1

## Recreate the environment

Exact commands, from a fresh clone.

1. Get the code and go into the main folder:

```powershell
git clone https://github.com/Arjun-Bhatia-1/curio_r1_memory_arjun.git
cd curio_r1_memory_arjun
```

2. Install Pillow, the only package needed:

```powershell
python -m pip install -r requirements.txt
```

3. Check that the kit works. It should end with `all good, pick a track`:

```powershell
python smoke_test.py
```

4. Run the demos from the track folder, then come back. All 8 should say `ok`:

```powershell
cd round1/track1_memory
python starter/run_demos.py
cd ../..
```

5. Run my tests from the main folder. You should get 8/8 supplied and 8/9 own. Own test 7 fails:

```powershell
python round1/track1_memory/tests/run_tests.py
```

6. Run the ablation from the main folder:

```powershell
python round1/track1_memory/tests/run_ablation.py
```

## Agent instructions and config

`CLAUDE.md` is the only rules file in this repo. It is in the main folder, where Claude Code reads it.
I added it on 28 December, so it was not there for logs 00, 01 and 02.

| file | what it tells the agent |
|---|---|
| `CLAUDE.md` | I'm learning, so use simple Python. Explain the plan before writing code and wait for my yes. |
| | Only change the functions I name. Tell me clearly about anything extra. |
| | Never open the `layouts` folder. |
| | Keep the inputs and outputs in `docs/interface_contract.md`. |
| | Don't commit or push. I do that myself. |

## Logs

The Claude Code logs are in `agent/logs/`. My chats with Claude as a coach are not in that folder.

| log | session |
|---|---|
| `2026-12-27_00_practice` (`.jsonl` and `.txt`) | Practice. It stopped because my login had expired. |
| `2026-12-27_01_practice` (`.jsonl` and `.txt`) | Practice. I asked which functions were not written yet. |
| `2026-12-27_02_retrieve.jsonl` | `retrieve()` |
| `2026-12-28_03_run_history.jsonl` | `last_seen_at()`, `failed_actions()` and `get_start_information()` |
| `2026-12-28_04_doors.jsonl` | `_update_beliefs()` and `get_context()` |
| `2026-12-28_05_consolidate.jsonl` | `consolidate()` |
| `2026-12-28_06_tests.jsonl` | My test script |
| `2026-12-28_07_fixes.jsonl` | Fixes for four failed tests |
| `2026-12-28_08_ablation.jsonl` | Own test 9 and the ablation |
| `2026-12-28_09_readme_setup.jsonl` | README and this file |

`agent/redact_logs.py` replaced my personal details with `[REDACTED]`. It looks for emails,
my Windows user name, and keys or tokens. My first name and GitHub username are still in the logs.

To check the logs again without changing them, run this from the main folder:

```powershell
python agent/redact_logs.py
```

## Screen recording

https://drive.google.com/file/d/1gPtZcY04r4sBZdUJlFNYUg_2CNPIi8Ag/view?usp=sharing

It is about 6 minutes long. It is fast-forwarded, and I added my voice afterwards.
