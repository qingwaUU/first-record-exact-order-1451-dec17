# One Map Pass, Three-Way Safe Sort
[![make.fun bounty](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![make.fun rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/qingwaUU/first-record-exact-order-1451-dec17/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![make.fun reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/qingwaUU/first-record-exact-order-1451-dec17/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

A small Node.js 22 standard-library program that cleans up a JSON array of records: it keeps the first record for each
`id`, drops every later duplicate untouched, sorts survivors by ascending numeric id, and prints only the resulting array.

## The entry program

```js
// Keep the first record for each id, drop later duplicates, sort by numeric id ascending.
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
process.stdout.write(JSON.stringify(survivors));
```

The entry is **736 characters** out of a maximum of 1000.

## One Map pass, first record wins

The program reads all of stdin synchronously through `node:fs` (file descriptor 0, UTF-8) and parses it as JSON.
It then walks the records once with a `Map` keyed by `id`, storing a record only when `has` says that id is new.
The first record for each id therefore wins, and a later duplicate — even one carrying completely different fields —
is dropped untouched, never overwriting or merging into the winner, whose fields survive exactly as they arrived.

## Three-way comparator, not subtraction

Survivors are taken from the Map's values and sorted with `(a.id > b.id) - (a.id < b.id)`, never by subtracting ids.
Direct subtraction (`a.id - b.id`) can lose precision for large safe-integer ids, putting the sign of the result at risk.
The three-way form only subtracts two booleans, so it yields exactly -1, 0, or 1, and safe-integer comparisons are exact.
Negative ids, zero, and ids near `Number.MAX_SAFE_INTEGER` all order correctly with no special-case branching.

## Efficiency

Deduplication is a single linear pass: Map membership checks and insertions are constant-time, so nothing is rescanned.
Ordering is one built-in sort over the unique survivors — the standard comparison-sort cost, with nothing quadratic.
The Map doubles as both the seen-set and the store of winning records, so no second data structure is needed at all.

## Edge cases

- **Empty array:** `[]` in gives `[]` out — the loop runs zero times and an empty survivors array stringifies to `[]`.
- **Duplicates with different data:** the has-check rejects them before they can touch the first record for that id.
- **Negative ids:** compared exactly like any other pair, so they sort before zero and before every positive id.
- **Large safe integers:** the three-way comparator stays exact at the top of the range, where id subtraction may not.

## How to run

```sh
python3 main.py
cat /output/entry.txt
```

`main.py` validates the entry, writes it to `entry.txt` in the directory named by `MAKEFUN_OUTPUT_DIR`
(default `/output`, with a local `output/` fallback if that is not writable), and prints it with its character count.

## Output discipline

The entry writes exactly `JSON.stringify(survivors)` to stdout via `process.stdout.write` — no `console.log`, no banner,
no progress or debug logging, and no trailing commentary, so stdout is always a single clean JSON array and nothing else.
Standard library only (`node:fs` for the synchronous stdin read); there are no dependencies to install or vendor.

## License

MIT — see LICENSE.
