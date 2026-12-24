"""Get titles and abstracts from PubMed's free E-utilities into data/records.jsonl.

python tools/fetch_pubmed.py                  download from NCBI
python tools/fetch_pubmed.py --from-json F..  import saved PubMed-connector JSON instead
"""
import argparse, csv, json, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from common import ROOT, RECORDS
URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
txt = lambda e: "".join(e.itertext()).strip() if e is not None else ""

def parse_xml(xml):
    out = {}
    for a in ET.fromstring(xml).iter("PubmedArticle"):
        art = a.find("MedlineCitation/Article")
        parts = [((p.get("Label") + ": ") if p.get("Label") else "") + txt(p) for p in art.findall("Abstract/AbstractText")]
        y = art.find("Journal/JournalIssue/PubDate")
        out[txt(a.find("MedlineCitation/PMID"))] = dict(title=txt(art.find("ArticleTitle")), abstract=" ".join(parts),
            year=(txt(y)[:4] if y is not None else ""), language=txt(art.find("Language")),
            types=[txt(t) for t in art.findall("PublicationTypeList/PublicationType")])
    return out

def parse_connector(d):
    return {a["identifiers"]["pmid"]: dict(title=a.get("title", ""), abstract="" if (a.get("abstract") or "").startswith("[Abstract not available") else a.get("abstract") or "",
            year=a.get("publication_date", {}).get("year") or a.get("publication_date", {}).get("medline_date", "")[:4],
            language=a.get("language", ""), types=a.get("article_types", [])) for a in d["articles"]}

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--from-json", nargs="+"); args = ap.parse_args()
    sample = list(csv.DictReader((ROOT / "data/sample.csv").open(encoding="utf-8"))); got = {}
    if args.from_json:
        for f in args.from_json: got.update(parse_connector(json.load(open(f, encoding="utf-8"))))
    else:
        ids = [r["pmid"] for r in sample]
        for i in range(0, len(ids), 100):
            body = urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "id": ",".join(ids[i:i+100])}).encode()
            with urllib.request.urlopen(URL, body, timeout=60) as r: got.update(parse_xml(r.read()))
            time.sleep(0.5)  # NCBI allows 3 requests a second without a key
    missing = [r["pmid"] for r in sample if r["pmid"] not in got]
    with RECORDS.open("w", encoding="utf-8") as f:
        for r in sample:
            if r["pmid"] in got: f.write(json.dumps({"id": r["record_id"], "pmid": r["pmid"], **got[r["pmid"]]}, ensure_ascii=False) + "\n")
    print(len(sample) - len(missing), "records saved; missing:", missing or "none")

if __name__ == "__main__": main()
