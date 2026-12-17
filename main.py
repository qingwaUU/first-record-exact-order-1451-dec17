"""First Record, Exact Order.

Writes the Node.js 22 entry program to /output/entry.txt.
The entry reads a JSON array of records from stdin, keeps the
first record per id, sorts by ascending numeric id, and writes
the resulting JSON array to stdout with every field preserved.
"""

import os

ENTRY = """// First Record, Exact Order
// Reads a JSON array of records (safe-integer id) from stdin.
// First record per id wins; later duplicates are ignored entirely.
// One pass O(n) dedupe with a Map; no quadratic rescans.
// Exact comparator for large safe integers: subtraction rounds near 2^53.
// All fields preserved: records pass through untouched.
// Empty input stays []; negatives and zero sort numerically.
// Output discipline: stdout is only the JSON array, nothing else.
const fs=require('node:fs');
const rows=JSON.parse(fs.readFileSync(0,'utf8'));
const seen=new Map();
for(const r of rows){
  if (!seen.has(r.id)) seen.set(r.id, r);
}
const cmp=(a,b)=>a.id<b.id?-1:a.id>b.id?1:0;
process.stdout.write(JSON.stringify([...seen.values()].sort(cmp)));
"""


def main() -> None:
    os.makedirs("/output", exist_ok=True)
    with open("/output/entry.txt", "w", encoding="utf-8", newline="\n") as f:
        f.write(ENTRY)
        if not ENTRY.endswith("\n"):
            f.write("\n")


if __name__ == "__main__":
    main()
