"""Print the next unscreened batch and start its clock."""
import time
from common import RECORDS, DECISIONS, config, read_jsonl, read_clock, write_clock

def main():
    done = {d["id"] for d in read_jsonl(DECISIONS)}
    todo = [r for r in read_jsonl(RECORDS) if r["id"] not in done][: config()["batch_size"]]
    if not todo: return print("Nothing left to screen.")
    c = [x for x in read_clock() if x.get("end")]
    c.append({"batch": len(c) + 1, "n": len(todo), "start": time.time()}); write_clock(c)
    print(f"BATCH {len(c)}: {len(todo)} papers")
    for r in todo:
        print(f"\n[{r['id']}] {r['title']} ({r['year']}; {r['language']}; {', '.join(r['types'])})\n{r['abstract'] or 'NO ABSTRACT'}")

if __name__ == "__main__": main()
