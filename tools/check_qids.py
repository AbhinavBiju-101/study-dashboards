"""Compare the Python and JavaScript question ids over the whole bank and report duplicates.

    python tools/check_qids.py            (needs node)

Exit code 1 when the two implementations disagree for any question."""
import json
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import banks  # noqa: E402
import subjects  # noqa: E402

bank = banks.build_bank(subjects.SUBJECTS)
qs = bank["questions"]
js = ROOT / "static" / "hub-qid.js"
script = ("global.window=undefined;require(%r);const q=JSON.parse(require('fs').readFileSync(0,'utf8'));"
          "console.log(JSON.stringify(q.map(x=>HubQid.id(x.s,x.q,x.o))))" % str(js))
out = subprocess.run(["node", "-e", script], input=json.dumps(qs), capture_output=True, text=True, check=True).stdout
js_ids = json.loads(out)
bad = [(q["id"], j, q["q"][:60]) for q, j in zip(qs, js_ids) if q["id"] != j]
dups = Counter(q["id"] for q in qs)
dup = {k: v for k, v in dups.items() if v > 1}
print(f"{len(qs)} questions, {len(set(dups))} distinct ids, {len(bad)} python/js mismatches, {len(dup)} duplicated ids")
for b in bad[:10]:
    print("  MISMATCH", b)
for k, v in list(dup.items())[:10]:
    print("  DUPLICATE", k, v)
sys.exit(1 if bad else 0)
