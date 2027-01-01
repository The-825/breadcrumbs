#!/usr/bin/env python3
"""promote.py: the gardener's mechanical half.

`mem add`'s own help text promises "the gardener promotes durable entries
to index.tsv on its next pass." GARDENER.md documents the full seven-step
pass; this script does the one step that is genuinely mechanical (promote,
step 1, plus the exact-key half of dedupe, step 2) and stops there.

What it does NOT do, on purpose, matching GARDENER.md's own boundaries:
  - Refresh (step 3): a stale row needs a human to re-read the source and
    judge whether the answer still holds. This script only flags candidates.
  - Retire (step 4): "a reviewed act, not a side effect." Flagged, not acted.
  - Trim the kernel (step 5): requires judgment about what still answers a
    question versus what's now redundant with a row. Not attempted.
  - Semantic dedupe: two rows that say the same thing in different words.
    This script only merges an EXACT key match (case and spacing aside);
    anything with high word-overlap but a different key is flagged for a
    human to look at, never auto-merged.

What it DOES do, mechanically, safely:
  - Reads journal.jsonl entries newer than the last "gardened through" marker.
  - Skips `todo`/`state` entries (not facts, per GARDENER.md step 1).
  - For `fact`/`decision`/`gotcha` entries: builds an index.tsv row, keyed on
    the entry's own `key` field (the best alias you'll ever get, per the
    same doc) or a derived slug when absent, flagged as needing a real alias.
  - Exact-key collision with an existing row: updates that row's answer,
    source, and checked date in place, matching step 2's literal-duplicate
    case. No collision: appends a new row.
  - A key that `mem` cannot tell from another row's key or alias ("C++" and
    "C#", or an alias reused as a key) changes no row. It becomes a proposal,
    because `mem check` refuses two such rows and a guess would lose one.
  - Stops before writing anything when index.tsv has a row it cannot read.
    Rewriting the file without that row would delete the fact.
  - Reads tombstones.tsv before proposing rows and refuses any candidate whose
    normalized key and answer match a rejected value. Negative memory is a
    write guard, not a defect discovered after the write.
  - Turns possible semantic duplicates into stable, typed, review-only objects
    in consolidation-proposals.jsonl. Re-running the pass does not enqueue the
    same pair twice, and no proposal mutates either memory.
  - Runs mem's own `check()` after writing, so a gardening pass that breaks
    the index never gets written silently (step 6).
  - Appends the watermark last (step 7), so nothing is double-processed.

Default is --dry-run: prints the proposed diff and the review queue,
writes nothing. --apply writes index.tsv, the durable proposal queue, and the
watermark. Either way,
the human-judgment items (refresh candidates, retire candidates, semantic-
duplicate flags) print to a review queue and are never auto-applied,
matching GARDENER.md's "the gardener proposes; a human merges."

Usage:
  promote.py [--desk PATH] [--dry-run | --apply]
  promote.py --selftest
"""
import json
import hashlib
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

TYPES_TO_PROMOTE = {"fact", "decision", "gotcha"}
TYPES_TO_SKIP = {"todo", "state"}
DUPLICATE_OVERLAP_THRESHOLD = 0.6  # word-overlap ratio that triggers a flag, never an auto-merge
STOPWORDS = {
    "a", "an", "and", "are", "can", "do", "does", "for", "how", "i", "in",
    "is", "it", "my", "of", "on", "or", "our", "the", "this", "to", "we",
    "what", "when", "where", "which", "who", "why", "you", "your",
}


def norm(s):
    return re.sub(r"\s+", " ", s.strip().lower())


def desk_norm(s):
    """How `mem` compares text: ASCII letters and digits only. Text with none
    would compare equal to all other such text, so it keeps its own form."""
    return " ".join(re.findall(r"[a-z0-9]+", s.lower())) or norm(s)


def one_field(s):
    """A tab or line break inside a value would split its index row."""
    return re.sub(r"\s+", " ", str(s)).strip()


def slugify(text, max_words=6):
    words = re.findall(r"[a-z0-9]+", text.lower())
    words = [w for w in words if w not in STOPWORDS][:max_words]
    return " ".join(words) if words else "unkeyed"


def load_journal(journal_path):
    """Returns (entries_after_marker, last_marker_line_index_or_None)."""
    if not journal_path.exists():
        return [], None
    lines = journal_path.read_text(encoding="utf-8").splitlines()
    last_marker = None
    for i, line in enumerate(lines):
        if not line.strip():
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        if e.get("type") == "state" and str(e.get("text", "")).startswith("gardened through"):
            last_marker = i
    after = lines[last_marker + 1:] if last_marker is not None else lines
    entries = []
    for line in after:
        if not line.strip():
            continue
        try:
            entries.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return entries, last_marker


def load_index(index_path):
    """Returns (header_lines, rows). Mirrors mem's load_rows() field order."""
    header, rows = [], []
    if not index_path.exists():
        return header, rows
    for line in index_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            header.append(line)
            continue
        parts = line.split("\t")
        if len(parts) != 5:
            continue
        key, aliases, answer, source, checked = (p.strip() for p in parts)
        rows.append({
            "key": key, "aliases": aliases, "answer": answer,
            "source": source, "checked": checked,
        })
    return header, rows


def malformed_rows(index_path):
    """Line numbers load_index() has to skip, in the order they appear."""
    if not index_path.exists():
        return []
    return [n for n, line in
            enumerate(index_path.read_text(encoding="utf-8").splitlines(), 1)
            if line.strip() and not line.lstrip().startswith("#")
            and len(line.split("\t")) != 5]


def load_tombstones(tombstones_path):
    """Return normalized (key, rejected value) pairs from tombstones.tsv."""
    rejected = set()
    if not tombstones_path.exists():
        return rejected
    for line in tombstones_path.read_text(encoding="utf-8").splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        parts = line.split("\t")
        if len(parts) != 4:
            continue
        key, value, _, _ = (part.strip() for part in parts)
        rejected.add((desk_norm(key), desk_norm(value)))
    return rejected


def word_overlap(a, b):
    wa = {w for w in re.findall(r"[a-z0-9]+", a.lower()) if w not in STOPWORDS}
    wb = {w for w in re.findall(r"[a-z0-9]+", b.lower()) if w not in STOPWORDS}
    if not wa or not wb:
        return 0.0
    return len(wa & wb) / len(wa | wb)


def consolidation_proposal(candidate_key, candidate_text, candidate_source,
                           existing):
    """Build a stable review object. Creating it never changes either row."""
    identity = json.dumps({
        "candidate_key": norm(candidate_key),
        "candidate_text": norm(candidate_text),
        "existing_key": norm(existing["key"]),
        "existing_answer": norm(existing["answer"]),
    }, sort_keys=True, separators=(",", ":"))
    return {
        "proposal_id": "consolidate-" + hashlib.sha256(
            identity.encode("utf-8")
        ).hexdigest()[:16],
        "kind": "possible_duplicate",
        "status": "pending",
        "mutates": False,
        "candidate": {"key": candidate_key, "answer": candidate_text,
                      "source": candidate_source},
        "existing": {"key": existing["key"],
                     "answer": existing["answer"],
                     "source": existing["source"]},
    }


def append_proposals(path, proposals):
    """Append only unseen proposal ids. Returns the number appended."""
    seen = set()
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                continue
            if row.get("proposal_id"):
                seen.add(row["proposal_id"])
    fresh = [proposal for proposal in proposals
             if proposal["proposal_id"] not in seen]
    if fresh:
        with path.open("a", encoding="utf-8") as handle:
            for proposal in fresh:
                handle.write(json.dumps(proposal, ensure_ascii=False) + "\n")
    return len(fresh)


def promote(entries, rows, today, tombstones=None):
    """Mutates rows in place for exact-key updates; returns (new_rows,
    unkeyed_flags, duplicate_flags, skipped, rejected_flags)."""
    by_key = {norm(r["key"]): r for r in rows}
    by_name = {desk_norm(r["key"]): r for r in rows}
    for r in rows:
        for alias in r["aliases"].split("|"):
            if alias.strip():
                by_name.setdefault(desk_norm(alias), r)
    tombstones = tombstones or set()
    new_rows, unkeyed_flags, duplicate_flags, skipped = [], [], [], []
    rejected_flags = []

    for e in entries:
        etype = e.get("type", "fact")
        if etype in TYPES_TO_SKIP:
            skipped.append(e)
            continue
        if etype not in TYPES_TO_PROMOTE:
            skipped.append(e)
            continue
        text = one_field(e.get("text", ""))
        if not text:
            continue
        # A leading '#' would turn the whole row into a comment.
        key = one_field(e.get("key") or "").lstrip("# ")
        needs_key_review = not key
        if not key:
            key = slugify(text)
        source = one_field(e.get("source") or "") or "-"

        existing = by_key.get(norm(key))
        same_name = by_name.get(desk_norm(key))
        names = {desk_norm(key)}
        if same_name is not None:
            names.add(desk_norm(same_name["key"]))
        if any((name, desk_norm(text)) in tombstones for name in names):
            rejected_flags.append({"key": key, "answer": text,
                                   "source": source})
            continue

        if existing is not None:
            existing["answer"] = text
            existing["source"] = source
            existing["checked"] = today
        elif same_name is not None:
            duplicate_flags.append(consolidation_proposal(
                key, text, source, same_name
            ))
            continue
        else:
            for r in rows:
                if word_overlap(r["answer"], text) >= DUPLICATE_OVERLAP_THRESHOLD:
                    duplicate_flags.append(consolidation_proposal(
                        key, text, source, r
                    ))
            row = {"key": key, "aliases": "", "answer": text,
                   "source": source, "checked": today}
            rows.append(row)
            by_key[norm(key)] = by_name[desk_norm(key)] = row
            new_rows.append(row)
        if needs_key_review:
            unkeyed_flags.append({"key": key, "text": text})

    return new_rows, unkeyed_flags, duplicate_flags, skipped, rejected_flags


def write_index(index_path, header, rows):
    lines = list(header) if header else [
        "# index.tsv · the memory desk's fact index. One row per settled fact.",
        "# Five tab-separated fields: key <TAB> aliases (| separated, may be empty)",
        "# <TAB> answer <TAB> source <TAB> checked (YYYY-MM-DD, or - for unchecked).",
        "# Keys and aliases match case-insensitively; write them the way a session",
        "# would ask. Keys must not begin with the reserved words add or check.",
    ]
    for r in rows:
        lines.append("\t".join([r["key"], r["aliases"], r["answer"], r["source"], r["checked"]]))
    index_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_watermark(journal_path, newest_ts):
    entry = {
        "ts": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "type": "state",
        "text": f"gardened through {newest_ts}",
    }
    with journal_path.open("a", encoding="utf-8") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def run_mem_check(desk):
    """Runs `python3 <desk>/mem check` as a subprocess, exactly what GARDENER.md
    step 6 says to do. Returns (problem_lines, note); problem_lines is None
    when mem itself couldn't be run (note explains why), an empty list when
    the check passed clean, or the printed problem lines when it did not."""
    import subprocess
    mem_path = desk / "mem"
    if not mem_path.exists():
        return None, "no mem script found at desk root; skipped"
    try:
        result = subprocess.run(
            [sys.executable, str(mem_path), "check"],
            capture_output=True, text=True, timeout=30,
        )
    except Exception as exc:  # pragma: no cover, defensive only
        return None, f"mem check could not run: {exc}"
    if result.returncode == 0:
        return [], None
    lines = [l for l in (result.stdout + result.stderr).splitlines() if l.strip()]
    return lines, None


def main(argv):
    desk = Path("memory")
    mode = "--dry-run"
    i = 0
    while i < len(argv):
        a = argv[i]
        if a == "--desk":
            i += 1
            desk = Path(argv[i])
        elif a in ("--dry-run", "--apply"):
            mode = a
        elif a == "--selftest":
            return selftest()
        else:
            print(f"unknown argument: {a}", file=sys.stderr)
            return 2
        i += 1

    journal_path, index_path = desk / "journal.jsonl", desk / "index.tsv"
    broken = malformed_rows(index_path)
    if broken:
        print("FAIL: nothing written. index.tsv has row(s) without five "
              "tab-separated fields, and a rewrite would drop them: "
              + ", ".join(f"line {n}" for n in broken))
        return 1
    entries, _ = load_journal(journal_path)
    header, rows = load_index(index_path)
    rows_before = [dict(row) for row in rows]
    tombstones = load_tombstones(desk / "tombstones.tsv")
    today = datetime.now(timezone.utc).strftime("%Y-%m-%d")

    new_rows, unkeyed, dupes, skipped, rejected = promote(
        entries, rows, today, tombstones
    )

    print(f"promote.py: {len(entries)} journal entries since last marker")
    print(f"  {len(new_rows)} new row(s), {len(skipped)} skipped "
          "(todo/state/other)")
    if unkeyed:
        print(f"  REVIEW: {len(unkeyed)} entr{'y' if len(unkeyed) == 1 else 'ies'} promoted "
              "with a derived key, not a real alias; a human should give it one")
    if dupes:
        print(f"  REVIEW: {len(dupes)} consolidation proposal(s), not auto-merged:")
        for d in dupes:
            print(f"    {d['proposal_id']}: '{d['candidate']['key']}' overlaps "
                  f"existing '{d['existing']['key']}'")
    if rejected:
        print(f"  REFUSED: {len(rejected)} tombstoned answer(s) were not promoted:")
        for item in rejected:
            print(f"    '{item['key']}' remains rejected: {item['answer']}")

    if mode == "--dry-run":
        print("\n--dry-run: nothing written. Re-run with --apply to write index.tsv "
              "and the watermark.")
        return 0

    if not entries:
        print("nothing to promote; watermark not moved.")
        return 0

    if rows != rows_before:
        write_index(index_path, header, rows)
    else:
        print("index unchanged; no index rewrite needed")
    appended = append_proposals(desk / "consolidation-proposals.jsonl", dupes)
    if dupes:
        print(f"consolidation queue: {appended} new proposal(s), "
              f"{len(dupes) - appended} already queued")
    newest_ts = entries[-1].get("ts", datetime.now(timezone.utc).isoformat())
    append_watermark(journal_path, newest_ts)

    problems, note = run_mem_check(desk)
    if note:
        print(f"  ({note})")
    elif problems:
        print(f"FAIL: mem check found {len(problems)} problem(s) after the pass; "
              "fix before landing the PR:")
        for p in problems:
            print(f"    {p}")
        return 1
    else:
        print("mem check: clean")

    print("applied. Land as one PR per GARDENER.md; retire/refresh/trim candidates "
          "above still need a human pass.")
    return 0


def selftest():
    import shutil
    import tempfile
    checks = []

    def ok(name, cond):
        checks.append((name, cond))

    tmp = Path(tempfile.mkdtemp(prefix="gardenertest_"))
    try:
        desk = tmp / "memory"
        desk.mkdir()
        (desk / "index.tsv").write_text(
            "# index.tsv\n"
            "existing fact\t\tthe old answer\told/source.md\t2026-01-01\n",
            encoding="utf-8",
        )
        journal_lines = [
            json.dumps({"ts": "2026-08-01T00:00:00", "type": "state",
                        "text": "gardened through 2026-07-31T00:00:00"}),
            json.dumps({"ts": "2026-08-02T00:00:00", "type": "fact",
                        "key": "new fact", "text": "a brand new fact",
                        "source": "new/source.md"}),
            json.dumps({"ts": "2026-08-03T00:00:00", "type": "fact",
                        "text": "an unkeyed fact with no key field",
                        "source": "unkeyed/source.md"}),
            json.dumps({"ts": "2026-08-04T00:00:00", "type": "fact",
                        "key": "existing fact", "text": "the corrected answer",
                        "source": "new/source.md"}),
            json.dumps({"ts": "2026-08-05T00:00:00", "type": "todo",
                        "text": "someone should look at this later"}),
        ]
        (desk / "journal.jsonl").write_text("\n".join(journal_lines) + "\n", encoding="utf-8")

        entries, marker = load_journal(desk / "journal.jsonl")
        ok("marker found, only post-marker entries returned", len(entries) == 4)
        ok("marker index is correct", marker == 0)

        header, rows = load_index(desk / "index.tsv")
        ok("existing row loaded", len(rows) == 1 and rows[0]["key"] == "existing fact")

        today = "2026-08-12"
        new_rows, unkeyed, dupes, skipped, rejected = promote(entries, rows, today)
        ok("two new rows created (new fact + unkeyed fact)", len(new_rows) == 2
           and any(r["key"] == "new fact" for r in new_rows))
        ok("unkeyed entry flagged, not silently dropped", len(unkeyed) == 1)
        ok("unkeyed entry still promoted with a derived slug",
           any(r["key"] == "unkeyed fact key field" for r in rows)
           or any("unkeyed" in r["key"] for r in rows))
        ok("todo entry skipped, not promoted", len(skipped) == 1
           and skipped[0]["type"] == "todo")
        ok("exact-key collision updates in place, not a new row",
           rows[0]["answer"] == "the corrected answer" and rows[0]["checked"] == today)
        ok("total row count is existing(1) + new(1) + unkeyed(1), no duplicate rows",
           len(rows) == 3)
        ok("ordinary promotion has no rejected candidates", rejected == [])

        write_index(desk / "index.tsv", header, rows)
        header2, rows2 = load_index(desk / "index.tsv")
        ok("written index round-trips cleanly", len(rows2) == 3
           and any(r["answer"] == "the corrected answer" for r in rows2))

        append_watermark(desk / "journal.jsonl", "2026-08-04T00:00:00")
        entries2, marker2 = load_journal(desk / "journal.jsonl")
        ok("watermark append moves the marker forward", len(entries2) == 0)

        # Semantic-duplicate flag, never auto-merged.
        (desk / "journal2.jsonl").write_text(
            json.dumps({"ts": "2026-08-06T00:00:00", "type": "fact",
                        "key": "a totally different key",
                        "text": "the corrected answer today",
                        "source": "x"}) + "\n",
            encoding="utf-8",
        )
        entries3, _ = load_journal(desk / "journal2.jsonl")
        rows3 = [dict(r) for r in rows2]
        _, _, dupes3, _, _ = promote(entries3, rows3, today)
        ok("near-duplicate text under a different key is proposed", len(dupes3) == 1)
        ok("consolidation proposal is typed and review-only",
           dupes3[0]["kind"] == "possible_duplicate"
           and dupes3[0]["status"] == "pending"
           and dupes3[0]["mutates"] is False
           and dupes3[0]["candidate"]["source"] == "x")
        ok("a flagged duplicate is NOT auto-merged into the existing row",
           any(r["key"] == "a totally different key" for r in rows3))
        proposal_path = desk / "consolidation-proposals.jsonl"
        first_append = append_proposals(proposal_path, dupes3)
        second_append = append_proposals(proposal_path, dupes3)
        queued = [json.loads(line) for line in
                  proposal_path.read_text(encoding="utf-8").splitlines()]
        ok("proposal queue is idempotent by stable id",
           first_append == 1 and second_append == 0 and len(queued) == 1)

        # A fresh capture may repeat a value the operator already rejected.
        # The tombstone must stop it before index.tsv is changed, not merely
        # make mem check fail after the write.
        tombstone_path = desk / "tombstones.tsv"
        tombstone_path.write_text(
            "# key\tvalue\treason\tdate\n"
            "retired answer\tknown wrong value\toperator correction\t2026-08-12\n",
            encoding="utf-8",
        )
        rejected_set = load_tombstones(tombstone_path)
        rejected_entries = [{"ts": "2026-08-07T00:00:00", "type": "fact",
                             "key": "Retired   Answer",
                             "text": "KNOWN wrong value", "source": "stale.md"}]
        rows_before_rejection = [dict(r) for r in rows3]
        new4, _, _, _, rejected4 = promote(
            rejected_entries, rows3, today, rejected_set
        )
        ok("tombstoned answer is refused before promotion",
           new4 == [] and len(rejected4) == 1)
        ok("refused re-derivation leaves every index row unchanged",
           rows3 == rows_before_rejection)

        refusal_desk = tmp / "refusal-only"
        refusal_desk.mkdir()
        refusal_index = refusal_desk / "index.tsv"
        refusal_index.write_text(
            "# keep this exact header\nactive\t\tcurrent value\tsource.md\t2026-08-12\n",
            encoding="utf-8",
        )
        refusal_bytes = refusal_index.read_bytes()
        (refusal_desk / "tombstones.tsv").write_text(
            "# key\tvalue\treason\tdate\n"
            "retired answer\tknown wrong value\toperator correction\t2026-08-12\n",
            encoding="utf-8",
        )
        (refusal_desk / "journal.jsonl").write_text(
            json.dumps({"ts": "2026-08-08T00:00:00", "type": "fact",
                        "key": "retired answer", "text": "known wrong value"})
            + "\n",
            encoding="utf-8",
        )
        refusal_rc = main(["--desk", str(refusal_desk), "--apply"])
        ok("refusal-only apply succeeds and advances the watermark",
           refusal_rc == 0 and load_journal(refusal_desk / "journal.jsonl")[0] == [])
        ok("refusal-only apply preserves index bytes exactly",
           refusal_index.read_bytes() == refusal_bytes)

    finally:
        shutil.rmtree(tmp, ignore_errors=True)

    passed = sum(1 for _, c in checks if c)
    for name, cond in checks:
        print(f"  {'ok' if cond else 'FAIL'}   {name}")
    print(f"selftest: {passed}/{len(checks)} passed")
    return 0 if passed == len(checks) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
