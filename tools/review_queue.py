"""Wait step: list what a person must decide, as outputs/human_review.csv."""
import csv
from common import ROOT, DECISIONS, read_jsonl, read_records

def main():
    recs = {r["id"]: r for r in read_records()}
    rows = [d for d in read_jsonl(DECISIONS) if d["decision"] == "unsure"]
    with (ROOT / "outputs/human_review.csv").open("w", newline="", encoding="utf-8-sig") as f:
        w = csv.writer(f); w.writerow(["id", "title", "year", "evidence", "pubmed", "your_decision"])
        for d in rows:
            r = recs[d["id"]]
            w.writerow([d["id"], r["title"], r["year"], d["quote"], f"https://pubmed.ncbi.nlm.nih.gov/{r['pmid']}/", ""])
    print(f"WAITING FOR A PERSON: {len(rows)} papers in outputs/human_review.csv")

if __name__ == "__main__": main()
