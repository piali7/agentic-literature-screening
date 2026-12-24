"""Draw a blind, stratified sample from the SYNERGY+ label file.

Writes data/sample.csv (record_id, pmid: no labels, shuffled) for the agent and
data/sealed/labels.csv (the experts' decisions) for tools/evaluate.py only.
"""
import csv, json, random
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent

def main():
    cfg = json.loads((ROOT / "config/review.json").read_text(encoding="utf-8"))
    src = ROOT / f"data/source/{cfg['review_key']}_ids.csv"
    strata, seen = {"final_include": [], "abstract_include_only": [], "exclude": []}, set()
    for r in csv.DictReader(src.open(encoding="utf-8-sig")):
        pmid = r["pmid"].rstrip("/").split("/")[-1]
        if not pmid.isdigit() or pmid in seen:
            continue
        seen.add(pmid)
        key = ("final_include" if r["label_included"] == "1"
               else "abstract_include_only" if r["label_abstract_included"] == "1" else "exclude")
        strata[key].append(pmid)
    s = cfg["sample"]; rng = random.Random(s["seed"]); picked = []
    for k, pool in strata.items():
        n = min(s[k], len(pool))
        picked += [(p, k, len(pool) / n) for p in rng.sample(sorted(pool), n)]
    rng.shuffle(picked)
    (ROOT / "data/sealed").mkdir(parents=True, exist_ok=True)
    with (ROOT / "data/sample.csv").open("w", newline="", encoding="utf-8") as a, \
         (ROOT / "data/sealed/labels.csv").open("w", newline="", encoding="utf-8") as b:
        wa, wb = csv.writer(a), csv.writer(b)
        wa.writerow(["record_id", "pmid"]); wb.writerow(["record_id", "pmid", "stratum", "weight"])
        for i, (p, k, w) in enumerate(picked, 1):
            wa.writerow([f"R{i:03d}", p]); wb.writerow([f"R{i:03d}", p, k, round(w, 4)])
    print({k: len(v) for k, v in strata.items()}, "->", len(picked), "records sampled")

if __name__ == "__main__":
    main()
