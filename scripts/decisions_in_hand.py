#!/usr/bin/env python3
"""Put the decisions in force in front of every agent, and hold its PR to one of them.

    python3 scripts/decisions_in_hand.py --write      # refresh the list in AGENTS.md
    python3 scripts/decisions_in_hand.py --check      # fail when that list is behind the ledger
    python3 scripts/decisions_in_hand.py --receipt < body.md    # fail unless a PR body says what it relied on

An agent told to go and open a file often doesn't. Coding tools load AGENTS.md by themselves,
so it carries one line per decision in planning/DECISIONS.md that is still in force. The PR body
then has to show that one of them was opened:

    Relied on: D-3 "five or more exact words from the entry" | how it shaped the work

The words must come from the entry's text, not its title, because the titles are already in
AGENTS.md. This proves the entry is real and in force. It cannot prove it was understood, so a
reviewer still says whether it bears on the change.

Assumes: Python 3.9+, standard library only, git for --ledger-ref. Exits 0 for a pass, 1 for a
failed check, 2 when the ledger could not be read. A caller that merges treats 1 and 2 the same.
"""

import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENTS = ROOT / "AGENTS.md"
LEDGER = "planning/DECISIONS.md"
START, END = "<!-- decisions in force: start -->", "<!-- decisions in force: end -->"
# Codex reads 32 KiB of AGENTS.md files and drops the rest without saying so.
MAX_BYTES = 30_000
LEAST_WORDS = 5

HEADING = re.compile(r"^## D-(\d+)\b[ \t]*(.*)$", re.M)
# One separator character, whatever it is: a few old headings hold a "?" where the dot was.
DATED = re.compile(r"\W\s+(\d{4}-\d\d-\d\d)\s+\W\s+(\S.*)")
RETIRED = re.compile(r"^Superseded by D-\d+", re.M)
# Text in AGENTS.md is read as rules. A title may not hide text or pull in another file.
UNSAFE = re.compile(r"<!--|-->|(?:^|\s)@[\w./~]")

LINE = re.compile(r"^ {0,3}(?:[-*] )?\**Relied on(?::\**|\**:)[ \t]*(.*)$", re.M)
# The quote ends at the first `" | `, since an entry may hold quote marks and the reason may hold a bar.
PARTS = re.compile(r'D-(?P<number>\d+):? "(?P<words>.+?)" \| (?P<how>.+)')
FORM = 'Relied on: D-<number> "five or more exact words from the entry" | how it shaped the work'


def plain(text):
    """The words, without the quote marks, emphasis and spacing that a copy and paste changes."""
    text = text.translate(str.maketrans("“”‘’\u00a0", "\"\"'' ", "`*"))
    return " ".join(text.split())


def decisions(ledger):
    """{number: {"date", "title", "text", "retired"}}, in ledger order."""
    found = {}
    heads = list(HEADING.finditer(ledger))
    if not heads:
        raise ValueError(f"no decisions found in {LEDGER}")
    for head, following in zip(heads, heads[1:] + [None]):
        number = int(head[1])
        if number in found:
            raise ValueError(f"D-{number} is in {LEDGER} twice")
        text = ledger[head.end():following.start() if following else len(ledger)]
        dated = DATED.fullmatch(head[2])
        title = dated[2] if dated else re.sub(r"^\W(?:\s+|$)", "", head[2])
        if not title:
            raise ValueError(f"D-{number} has no title")
        found[number] = {"date": dated[1] if dated else "", "title": title.strip(),
                         "text": text, "retired": bool(RETIRED.search(text))}
    return found


def block(ledger):
    lines = [START, "## Decisions in force", "",
             f"Made from `{LEDGER}` by `scripts/decisions_in_hand.py --write`, titles only. Open the",
             "entries that touch your work before you start. The ledger wins if the two differ.", ""]
    for number, entry in decisions(ledger).items():
        if entry["retired"]:
            continue
        if UNSAFE.search(entry["title"]):
            raise ValueError(f"the title of D-{number} holds a hidden comment or an @ import")
        lines.append(f"- D-{number}{' (' + entry['date'] + ')' if entry['date'] else ''}: {entry['title']}")
    return "\n".join([*lines, END])


def put(agents, text):
    """AGENTS.md with its list replaced, or added at the end."""
    if (agents.count(START), agents.count(END)) == (0, 0):
        return f"{agents.rstrip()}\n\n{text}\n"
    if (agents.count(START), agents.count(END)) != (1, 1) or agents.index(START) > agents.index(END):
        raise ValueError("AGENTS.md does not hold exactly one start and one end marker, in that order")
    before, rest = agents.split(START)
    return before + text + rest.split(END)[1]


def relied_on(body):
    """The Relied on lines a reader can see. A template comment or a code block is not an answer."""
    # Not a full Markdown reader. In doubt it refuses, since a refusal only costs an edit.
    seen = re.sub(r"<!--.*?(?:-->|\Z)", "", body.replace("\r\n", "\n"), flags=re.S)
    seen = re.sub(r"^ {0,3}(`{3,}|~{3,}).*?(?:^ {0,3}\1|\Z)", "", seen, flags=re.S | re.M)
    return [plain(line) for line in LINE.findall(seen)]


def line_problem(line, found):
    parts = PARTS.fullmatch(line)
    if not parts:
        return "is not in the form below"
    name, entry = f"D-{parts['number']}", found.get(int(parts["number"]))
    if entry is None:
        return f"names {name}, which is not in the ledger on the base branch"
    if entry["retired"]:
        return f"names {name}, which a later decision superseded"
    if len(parts["words"].split()) < LEAST_WORDS:
        return f"quotes fewer than {LEAST_WORDS} words"
    if parts["words"] not in plain(entry["text"]):
        return f"quotes words that are not in the text of {name} (its title does not count)"
    if len(parts["how"].split()) < 3:
        return "does not say in a few words how the decision shaped the work"
    return ""


def receipt_problem(body, ledger):
    """Why the PR body has not shown what it relied on, or ""."""
    lines = relied_on(body)
    if not lines:
        return "the PR body does not say which decision it relied on (a line in or below an open comment or code block does not count)"
    found = decisions(ledger)
    for number, line in enumerate(lines, start=1):
        if why := line_problem(line, found):
            return f"Relied on line {number} {why}"
    return ""


def read_ledger(ref):
    if not ref:
        return (ROOT / LEDGER).read_text(encoding="utf-8")
    shown = subprocess.run(["git", "show", f"{ref}:{LEDGER}"], cwd=ROOT, capture_output=True)
    if shown.returncode:
        raise ValueError(f"cannot read {LEDGER} at {ref}: {shown.stderr.decode(errors='replace').strip()}")
    return shown.stdout.decode("utf-8")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--write", action="store_true", help="refresh the list in AGENTS.md")
    mode.add_argument("--check", action="store_true", help="fail when that list is behind the ledger")
    mode.add_argument("--receipt", action="store_true", help="check a PR body given on standard input")
    parser.add_argument("--ledger-ref", default="", help="with --receipt, read the ledger at this git revision")
    args = parser.parse_args(argv)
    try:
        if args.receipt:
            why = receipt_problem(sys.stdin.buffer.read().decode("utf-8"), read_ledger(args.ledger_ref))
            print(f"{why}.\nAdd a line to the PR body: {FORM}" if why else "The PR body says what it relied on.")
            return 1 if why else 0
        agents = AGENTS.read_text(encoding="utf-8")
        fresh = put(agents, block(read_ledger("")))
        if (size := len(fresh.encode("utf-8"))) > MAX_BYTES:
            raise ValueError(f"AGENTS.md would be {size} bytes, over {MAX_BYTES}, and Codex would drop the end of it")
    except (OSError, ValueError) as error:
        print(f"decisions_in_hand: {error}", file=sys.stderr)
        return 2
    if args.write:
        AGENTS.write_text(fresh, encoding="utf-8")
        print(f"AGENTS.md: {fresh.count(chr(10) + '- D-')} decisions in force, {size} bytes")
    elif fresh != agents:
        print("AGENTS.md is behind the ledger. Run: python3 scripts/decisions_in_hand.py --write")
        return 1
    else:
        print("AGENTS.md lists every decision in force.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
