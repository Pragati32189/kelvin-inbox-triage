"""Print the triage result for given email ids.  python tools/show.py m14 m11"""

import json
import sys
import textwrap
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

results = {r["id"]: r for r in json.loads(
    (Path(__file__).resolve().parent.parent / "out" / "results.json").read_text(encoding="utf-8"))}


def field(label, text):
    print(textwrap.fill(text, width=118, initial_indent=f"    {label:<7}",
                        subsequent_indent=" " * 11))


for mid in sys.argv[1:]:
    r = results[mid]
    print(f"{mid}  route={r['route']}  ticket={r['ticket'] or '-'}")
    field("email", r["body_redacted"])
    for reason in r["reasons"]:
        field("why", reason)
    draft = r["draft"].split("\n\n")[1] if r["draft"] else "none (a person handles it)"
    field("draft", draft)
    print()
