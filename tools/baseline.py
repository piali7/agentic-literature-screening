"""Honesty check: how well does a plain keyword filter do on the same papers?"""
import csv, json, re, sys
from common import ROOT, RECORDS, read_jsonl
DRUG = re.compile(r"penicillamine|trientine|triethylene\s?tetramine|tetrathiomolybdate|zinc|chelat|decopper|copper elimination", re.I)
WD = re.compile(r"wilson|hepatolenticular", re.I)
SKIP = {"Review", "Letter", "Editorial", "Comment", "Case Reports", "Practice Guideline"}
rules = {"disease + drug words": lambda r: bool(WD.search(r["title"]+r["abstract"]) and DRUG.search(r["title"]+r["abstract"]))}
rules["same, minus reviews, letters and case reports"] = lambda r: rules["disease + drug words"](r) and not SKIP & set(r["types"])

def main():
    lab = {r["record_id"]: r for r in csv.DictReader((ROOT/"data/sealed/labels.csv").open(encoding="utf-8"))}; out = {}
    recs = read_jsonl(RECORDS)
    if not recs: sys.exit("This check needs the abstracts. Run tools/fetch_pubmed.py first.")
    for name, f in rules.items():
        k = {s: [0, 0] for s in ("final_include", "abstract_include_only", "exclude")}
        for r in recs: s = lab[r["id"]]["stratum"]; k[s][1] += 1; k[s][0] += f(r)
        w = {r["stratum"]: float(r["weight"]) for r in lab.values()}
        out[name] = {**{s: f"{a}/{b}" for s, (a, b) in k.items()}, "left_for_people_in_pool": round(sum(k[s][0]*w[s] for s in k))}
    (ROOT/"outputs/baseline.json").write_text(json.dumps(out, indent=2)); print(json.dumps(out, indent=1))
if __name__ == "__main__": main()
