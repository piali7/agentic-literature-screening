"""Agent time (measured by the batch clock) against human time (estimated from published rates).

30 s per paper: the rate Gates et al. 2020 assume, from Wallace et al. 2010 (PMC7268596).
60 s per paper: the slow end that an epidemiology review group reports for its own team (arXiv 2603.22327).
Two people read every paper, as a systematic review normally requires. Settling their disagreements is left out,
which favours the human side. With the agent, one person still reads every paper that it kept.
"""
import json
from common import ROOT, DECISIONS, read_jsonl, read_clock
RATES = {"30 s per paper": 30, "60 s per paper": 60}

def main():
    c = read_clock(); n = sum(b["n"] for b in c); agent = sum(b["end"] - b["start"] for b in c)
    kept = sum(d["decision"] != "exclude" for d in read_jsonl(DECISIONS))
    e = json.loads((ROOT / "outputs/evaluation.json").read_text(encoding="utf-8"))["estimate_for_whole_pool"]
    out = {"papers": n, "agent_seconds_measured": round(agent, 1), "agent_seconds_per_paper": round(agent/n, 3), "rejected_lines": sum(b.get("rejected", 0) for b in c), "kept": kept, "scenarios": {}}
    for name, s in RATES.items():
        row = {}
        for label, N, k in (("sample", n, kept), ("whole_pool_projected", e["pool"], e["kept_for_people"])):
            people = 2*N*s; mixed = agent/n*N + k*s
            row[label] = {"papers": N, "two_people_min": round(people/60, 1), "agent_min": round(agent/n*N/60, 1),
                          "person_checking_min": round(k*s/60, 1), "agent_plus_person_min": round(mixed/60, 1), "saved_pct": round(100*(1-mixed/people), 1),
                          "saved_pct_if_only_one_person_screened": round(100*(1-mixed/(people/2)), 1)}
        out["scenarios"][name] = row
    (ROOT / "outputs/time.json").write_text(json.dumps(out, indent=2), encoding="utf-8"); print(json.dumps(out, indent=1))

if __name__ == "__main__": main()
