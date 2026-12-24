"""Check a batch of agent decisions, then log it. Nothing is saved unless every line passes."""
import json, sys, time
from common import RECORDS, DECISIONS, CODES, norm, read_jsonl, read_clock, write_clock

def check(d, recs, done):
    r = recs.get(d.get("id"))
    if not r: return "unknown id"
    if d["id"] in done: return "already decided"
    if d["reason"] not in CODES: return "unknown reason code"
    q = norm(d.get("quote"))
    if len(q) < 4: return "quote missing"
    if q not in norm(r["title"] + " " + r["abstract"] + " " + ", ".join(r["types"]) + " " + r["language"]): return "quote is not in the paper"

def read_lines(path):
    """Each line is  id|reason code|exact quote  and the decision follows from the code."""
    out = []
    for l in open(path, encoding="utf-8"):
        if l.strip():
            i, code, q = (l.rstrip("\n").split("|", 2) + ["", ""])[:3]
            out.append({"id": i.strip(), "decision": CODES.get(code.strip(), "?"), "reason": code.strip(), "quote": q.strip()})
    return out

def main(path):
    recs = {r["id"]: r for r in read_jsonl(RECORDS)}; done = {d["id"] for d in read_jsonl(DECISIONS)}
    rows = read_lines(path); ids = [d.get("id") for d in rows]
    errs = [(d.get("id"), e) for d in rows if (e := check(d, recs, done))]
    errs += [(i, "listed twice") for i in set(ids) if ids.count(i) > 1]
    c = read_clock()
    if not c or c[-1].get("end"): sys.exit("No open batch. Run serve_batch.py first.")
    expected = [i for i in recs if i not in done][: c[-1]["n"]]
    errs += [(i, "no decision") for i in expected if i not in ids]
    if errs:
        c[-1]["rejected"] = c[-1].get("rejected", 0) + len(errs); write_clock(c)
        for e in errs: print("REJECTED", *e)
        sys.exit(1)
    with DECISIONS.open("a", encoding="utf-8") as f:
        for d in rows: f.write(json.dumps({**d, "batch": c[-1]["batch"]}, ensure_ascii=False) + "\n")
    c[-1]["end"] = time.time(); write_clock(c)
    print(f"Saved {len(rows)} decisions in {c[-1]['end'] - c[-1]['start']:.1f} s")

if __name__ == "__main__": main(sys.argv[1])
