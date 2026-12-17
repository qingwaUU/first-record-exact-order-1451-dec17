# First Record, Exact Order

[![make.fun bounty](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/qingwaUU/first-record-exact-order-1451-dec17/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/qingwaUU/first-record-exact-order-1451-dec17/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

A tiny Node.js 22 program (standard library only) that cleans a JSON
array of records: it keeps the **first** record for each `id`, discards
later duplicates entirely, and sorts the survivors by ascending numeric
`id`. Every other field is preserved exactly, because records pass
through untouched.

## How it works

1. Read all of stdin as UTF-8 with `fs.readFileSync(0,'utf8')` and
   `JSON.parse` it.
2. One pass through the array with a `Map`: 
   `if (!seen.has(r.id)) seen.set(r.id, r)` — so the first record per
   id wins and duplicates never overwrite it. This is O(n), with no
   quadratic rescans.
3. Sort `[...seen.values()]` with an exact comparator
   `(a,b)=>a.id<b.id?-1:a.id>b.id?1:0`. Subtraction (`a.id-b.id`) is
   deliberately avoided: near `2^53` it rounds and can tie or misorder
   distinct safe integers, while `<` / `>` comparisons stay exact.
4. Write `JSON.stringify(...)` to stdout — nothing else, no trailing
   chatter. An empty input array naturally produces `[]`, and negative
   ids and zero sort numerically.

## Example

Input:

```json
[{"id":3,"v":"c"},{"id":-1,"v":"a"},{"id":3,"v":"dup"},{"id":0,"v":"b"}]
```

Output:

```json
[{"id":-1,"v":"a"},{"id":0,"v":"b"},{"id":3,"v":"c"}]
```

## Running

`main.py` (pure Python standard library) writes the entry program to
`/output/entry.txt`. The entry itself runs under Node.js 22:

```sh
python3 main.py
node /output/entry.txt < input.json
```

## Tests

Verified locally with Node against exact expected stdout (8/8 pass):

| Case | What it proves |
| --- | --- |
| Duplicates carrying different data | First record wins, later copies dropped |
| Negatives and zero | Numeric, not lexicographic, ordering |
| Empty array | `[]` in, `[]` out |
| Large safe ids near `9007199254740991` | Exact comparator orders `max-1` before `max` |
| Nested fields | Objects, arrays, unicode, booleans, floats preserved |
| Single record | Passes through unchanged |
| Already sorted / reverse sorted | Stable correct order either way |

## License

MIT — see [LICENSE](LICENSE).
