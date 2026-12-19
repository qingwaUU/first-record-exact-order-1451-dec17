#!/usr/bin/env python3
"""One Map Pass, Three-Way Safe Sort.

This module contains, as a plain string, a small Node.js 22 program
written with the standard library only. The program reads a JSON array
of objects from standard input, keeps the first record seen for each
``id``, drops every later record with an id that has already appeared,
sorts the survivors by ascending numeric id, and writes exactly the
resulting JSON array to standard output. Nothing else is printed by
the entry program: no banner, no logging, no trailing commentary.

Why a Map with a has-check
--------------------------
The deduplication rule is "first record wins", and that wording hides
a trap: a later duplicate may carry completely different fields, so
it must not overwrite, merge with, or otherwise touch the record that
came first. A Map keyed by id expresses the rule directly. Walking the
input once, each record is inserted only when ``has`` says its id is
not present yet; otherwise the record is simply skipped. Because the
stored value is the original object itself, every field of the winning
record is preserved untouched, in its original shape, without any
copying, renaming, or field-by-field reconstruction that could drop
something the input happened to carry.

Why a three-way comparator instead of subtraction
-------------------------------------------------
Sorting numeric ids looks like a job for ``a.id - b.id``, and for small
ids that works. The catch is scale: ids may be negative, and they may
be as large as the biggest safe integer JavaScript can represent
exactly. Subtracting two such ids can produce a value that no longer
represents the true difference, and once precision is lost the sign
of the result is no longer something to trust near the boundary. The
comparator used here, ``(a.id > b.id) - (a.id < b.id)``, never subtracts
the ids themselves. It only subtracts two booleans, yielding exactly
-1, 0, or 1, and comparisons between safe integers are always exact,
so the ordering stays correct for negatives, for zero, and for ids
hugging either end of the safe-integer range.

Why one pass plus one sort is the efficient shape
-------------------------------------------------
The work splits into two unavoidable parts. Deduplication needs to
look at every record once, and a Map gives constant-time membership
checks and insertions, so that pass is linear and never rescans the
survivors to ask whether an id was seen before. Ordering the unique
survivors is then a single built-in sort over at most as many items
as the input held, which is the standard comparison-sort cost. There
is no nested loop, no repeated searching, and no second data structure
mirroring the first: the Map is both the seen-set and the store of
winning records, and its values become the array that gets sorted.

Edge cases fall out naturally
-----------------------------
An empty input array makes the loop body run zero times, leaves the
Map empty, and stringifies an empty survivors array, so ``[]`` in
gives ``[]`` out with no special case. A duplicate whose fields differ
from the first record is ignored by the has-check before it can do
any harm. Negative ids and large safe-integer ids need no branching
either, because the comparator treats every pair the same exact way.
Inputs are guaranteed to be valid JSON with safe-integer ids, so the
program deliberately spends no characters on error handling that the
specification says can never trigger.

This Python wrapper exists only to carry the entry text, validate its
length, and write it out deterministically. Running it twice produces
byte-for-byte the same entry file.
"""

import os
import sys
from pathlib import Path


ENTRY = """// Keep the first record for each id, drop later duplicates, sort by numeric id ascending.
const fs = require("node:fs");
const records = JSON.parse(fs.readFileSync(0, "utf8"));
const firstById = new Map();
for (const record of records) {
  // First record wins: only insert unseen ids, so a later duplicate
  // (even with different fields) is dropped untouched.
  if (!firstById.has(record.id)) {
    firstById.set(record.id, record);
  }
}
const survivors = [...firstById.values()];
// Three-way comparator stays exact for negative and large safe-integer
// ids; subtracting ids can lose precision near Number.MAX_SAFE_INTEGER.
survivors.sort((a, b) => (a.id > b.id) - (a.id < b.id));
process.stdout.write(JSON.stringify(survivors));"""


MAX_ENTRY_CHARACTERS = 1000
MIN_ENTRY_CHARACTERS = 1
ENTRY_FILENAME = "entry.txt"
DEFAULT_OUTPUT_DIR = "/output"
LOCAL_FALLBACK_DIR = "output"
OUTPUT_DIR_ENV_VAR = "MAKEFUN_OUTPUT_DIR"


def validate_entry(entry):
    """Check that the entry text satisfies the bounty size limits."""
    if not isinstance(entry, str):
        raise TypeError("entry must be a string")
    if len(entry) < MIN_ENTRY_CHARACTERS:
        raise ValueError("entry must contain at least 1 character")
    if len(entry) > MAX_ENTRY_CHARACTERS:
        raise ValueError(
            f"entry is {len(entry)} characters; limit is {MAX_ENTRY_CHARACTERS}"
        )
    if not entry.strip():
        raise ValueError("entry must not be only whitespace")
    if "\x00" in entry:
        raise ValueError("entry must not contain NUL bytes")
    if entry != entry.strip():
        raise ValueError("entry must not have leading or trailing whitespace")
    return entry


def candidate_output_dirs():
    """Yield output directories in preference order, without repeats."""
    configured = os.environ.get(OUTPUT_DIR_ENV_VAR, DEFAULT_OUTPUT_DIR)
    seen = set()
    for candidate in (configured, LOCAL_FALLBACK_DIR):
        if candidate and candidate not in seen:
            seen.add(candidate)
            yield Path(candidate)


def write_entry(entry):
    """Write the entry exactly as-is and return the path written."""
    last_error = None
    for directory in candidate_output_dirs():
        try:
            directory.mkdir(parents=True, exist_ok=True)
            destination = directory / ENTRY_FILENAME
            destination.write_text(entry, encoding="utf-8", newline="")
            return destination
        except OSError as error:
            last_error = error
    raise OSError(f"could not write {ENTRY_FILENAME}: {last_error}")


def main():
    """Validate, write, and print the entry with its character count."""
    try:
        entry = validate_entry(ENTRY)
        destination = write_entry(entry)
    except (TypeError, ValueError, OSError) as error:
        print(f"error: {error}", file=sys.stderr)
        return 1
    print(entry)
    print(f"Character count: {len(entry)} / {MAX_ENTRY_CHARACTERS}")
    print(f"Written to: {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
