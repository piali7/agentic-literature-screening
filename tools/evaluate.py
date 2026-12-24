"""Open the sealed expert answers and score the agent. 'Kept' means include or unsure."""
import csv, json, math, sys
from collections import Counter
from common import ROOT, DECISIONS, read_jsonl, read_records

def wilson(k, n, z=1.96):
    if not n: return [None, None]
    p = k / n; d = 1 + z*z/n; c = p + z*z/(2*n); h = z * math.sqrt(p*(1-p)/n + z*z/(4*n*n))
    return [round(max(0, (c-h)/d), 4), round(min(1, (c+h)/d), 4)]

def main():
    recs = {r["id"]: r for r in read_records()}; dec = {d["id"]: d for d in read_jsonl(DECISIONS)}
    if set(recs) - set(dec): sys.exit("Screening is not finished. The answers stay sealed.")
    lab = {r["record_id"]: r for r in csv.DictReader((ROOT / "data/sealed/labels.csv").open(encoding="utf-8"))}
    kept = lambda i: dec[i]["decision"] != "exclude"
    S = {k: [i for i in lab if lab[i]["stratum"] == k] for k in ("final_include", "abstract_include_only", "exclude")}
    K = {k: sum(map(kept, v)) for k, v in S.items()}
    W = {k: float(lab[v[0]]["weight"]) for k, v in S.items()}
    rate = lambda k: {"kept": K[k], "n": len(S[k]), "rate": round(K[k]/len(S[k]), 4), "ci95": wilson(K[k], len(S[k]))}
    tp = K["final_include"]*W["final_include"] + K["abstract_include_only"]*W["abstract_include_only"]
    pos = sum(len(S[k])*W[k] for k in ("final_include", "abstract_include_only"))
    fp = K["exclude"]*W["exclude"]; pool = pos + len(S["exclude"])*W["exclude"]
    out = {"n": len(recs), "decisions": Counter(d["decision"] for d in dec.values()), "reasons": Counter(d["reason"] for d in dec.values()),
        "final_included_studies": rate("final_include"), "other_full_text_studies": rate("abstract_include_only"),
        "expert_excluded": rate("exclude"),
        "estimate_for_whole_pool": {"pool": round(pool), "kept_for_people": round(tp+fp), "share_removed": round(1-(tp+fp)/pool, 4),
            "recall_vs_expert_first_pass": round(tp/pos, 4), "agreement_with_experts": round((tp + (pool-pos-fp))/pool, 4)},
        "missed": [{"id": i, "stratum": k, "title": recs[i]["title"], "reason": dec[i]["reason"], "quote": dec[i]["quote"], "has_abstract": recs[i].get("has_abstract", bool(recs[i].get("abstract")))}
                   for k in ("final_include", "abstract_include_only") for i in S[k] if not kept(i)],
        "kept_but_experts_excluded": [{"id": i, "title": recs[i]["title"], "decision": dec[i]["decision"], "has_abstract": recs[i].get("has_abstract", bool(recs[i].get("abstract")))} for i in S["exclude"] if kept(i)]}
    (ROOT / "outputs/evaluation.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(out, indent=1, ensure_ascii=False))

if __name__ == "__main__": main()
