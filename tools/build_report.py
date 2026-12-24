"""Fill reports/template.html with every decision and write reports/case_study.html."""
import csv, json
from common import ROOT, DECISIONS, read_jsonl, read_records

def main():
    lab = {r["record_id"]: r["stratum"] for r in csv.DictReader((ROOT / "data/sealed/labels.csv").open(encoding="utf-8"))}
    recs = {r["id"]: r for r in read_records()}; key = {"final_include": "f", "abstract_include_only": "a", "exclude": "x"}
    rows = [{"p": recs[d["id"]]["pmid"], "t": recs[d["id"]]["title"], "y": recs[d["id"]]["year"], "d": d["decision"], "q": d["quote"], "e": key[lab[d["id"]]]} for d in read_jsonl(DECISIONS)]
    data = "[\n" + ",\n".join(json.dumps(r, ensure_ascii=False).replace("<", "\\u003c") for r in rows) + "\n]"
    html = (ROOT / "reports/template.html").read_text(encoding="utf-8").replace("__DATA__", data)
    (ROOT / "reports/case_study.html").write_text(html, encoding="utf-8"); print("reports/case_study.html written")

if __name__ == "__main__": main()
