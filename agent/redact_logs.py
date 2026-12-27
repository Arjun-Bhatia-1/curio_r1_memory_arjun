"""Replace personal details and keys in agent/logs/ with [REDACTED].

Run from the kit folder:
    python agent/redact_logs.py                    # only report what it finds
    python agent/redact_logs.py --write            # replace it
    python agent/redact_logs.py --write "my phone" # also replace these exact words

Nothing else in a log is changed. It can't recognise every personal detail,
so read through the logs as well.
"""
import json
import re
import sys
from pathlib import Path

LOGS = Path(__file__).resolve().parent / "logs"

# Where a word may start. In a .jsonl file a new line is written as the two
# characters \n, so a word straight after \n, \r or \t counts as a new word.
START = r"(?:(?<=\\[nrt])|(?<![\\\w.+-]))"
WORD_START = r"(?:(?<=\\[nrt])|(?<![A-Za-z0-9_]))"

PATTERNS = {
    "email": re.compile(START + r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+"),
    "Windows user name": re.compile(WORD_START + re.escape(Path.home().name) + r"(?![A-Za-z0-9_])"),
    "key or token": re.compile(r"sk-[A-Za-z0-9_-]{16,}|gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}"),
}


def main():
    args = sys.argv[1:]
    write = "--write" in args
    patterns = dict(PATTERNS)
    for number, word in enumerate((a for a in args if a != "--write"), start=1):
        patterns[f"extra word {number}"] = re.compile(re.escape(word), re.IGNORECASE)

    for path in sorted(LOGS.iterdir()):
        if path.suffix not in {".jsonl", ".txt", ".md"} or path.name == "README.md":
            continue
        text = path.read_bytes().decode("utf-8")
        counts = {}
        for name, pattern in patterns.items():
            text, counts[name] = pattern.subn("[REDACTED]", text)
        if path.suffix == ".jsonl":  # make sure the log is still readable JSON
            for line in text.split("\n"):
                if line.strip():
                    json.loads(line)
        if write:
            path.write_bytes(text.encode("utf-8"))
        found = ", ".join(f"{n} x {name}" for name, n in counts.items() if n) or "nothing found"
        print(f"{path.name}: {found}{' -> replaced' if write and any(counts.values()) else ''}")


if __name__ == "__main__":
    main()
