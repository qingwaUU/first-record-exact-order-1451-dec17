# First Wins In Place, Exact Numeric Sort

[![make.fun bounty](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![rank](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/qingwaUU/first-record-exact-order-1451-dec17/rank.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)
[![reward](https://make.fun/badge/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88/qingwaUU/first-record-exact-order-1451-dec17/reward.svg)](https://make.fun/bounty/u-kiencx-json-cleanup-sprint-one-program-perfect-7c6c2a88)

A Node.js 22 program (standard library only) that cleans a JSON
array of records: it keeps the **first** record for each `id`, drops
later duplicates whole, and sorts the survivors by ascending numeric
`id`. Every field is preserved exactly, because records pass through
untouched — never copied, never rebuilt.

## How it works

1. Read all of stdin as UTF-8 with `fs.readFileSync(0, "utf8")`,
   drop a leading byte-order mark (a BOM is not JSON, and
   `JSON.parse` would reject otherwise valid input), then parse.
2. One pass, one lookup per record: `Set.add` grows the set only
   for a new `id`, so a size change marks that id's first record.
   First records are compacted to the front of the same array in
   place; later duplicates, whatever different data they carry, are
   dropped. No second array, no quadratic rescans.
3. Truncate with `records.length = kept`, then sort with an exact
   comparator, `(a, b) => (a.id < b.id ? -1 : a.id > b.id ? 1 : 0)`.
   Subtraction (`a.id - b.id`) is deliberately avoided: near `2^53`
   it rounds distinct safe integers into a tie, while `<` / `>`
   comparisons stay exact for negative and large ids alike.
4. Write `JSON.stringify(records)` to stdout — exactly the
   resulting JSON array, nothing else. An empty input array
   produces `[]`.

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

`main.py` (pure Python standard library) validates the entry
against the 1–1000 character gate and writes it to `entry.txt`
inside `MAKEFUN_OUTPUT_DIR` (default `/output`). The entry itself
runs under Node.js 22:

```sh
python3 main.py
node /output/entry.txt < input.json
```

## Tests

Verified locally with Node against exact expected stdout
(12/12 exact cases pass, plus a 200,000-row case checked against
an independent first-wins reference):

| Case | What it proves |
| --- | --- |
| Spec example | First record wins, numeric order, dup dropped |
| Empty array / BOM + empty | `[]` in, `[]` out |
| Leading byte-order mark | BOM stripped, valid input accepted |
| Surrounding whitespace | Parses normally |
| Negatives and zero | Numeric, not lexicographic, ordering |
| Large safe ids near `9007199254740991` | Exact comparator, no subtraction tie |
| Duplicates carrying different data | First record wins, later copies dropped |
| Nested fields, unicode, floats, booleans, null | Preserved exactly |
| Field order | Untouched records keep their key order |
| `-0` then `0` | Same id, first record wins |
| All duplicates / reverse sorted | One survivor / correct order |
| 200,000 rows, 50,000 ids | Matches independent reference exactly |

## License

MIT — see [LICENSE](LICENSE).
