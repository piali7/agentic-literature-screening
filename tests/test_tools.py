import sys, pathlib, csv
import pytest
ROOT = pathlib.Path(__file__).resolve().parent.parent; sys.path.insert(0, str(ROOT / "tools"))
import save_decisions, fetch_pubmed, evaluate
from common import read_jsonl, RECORDS, DECISIONS, norm
R = {"R1": {"id": "R1", "title": "Zinc in Wilson's disease", "abstract": "We treated 9 patients.", "types": ["Letter"], "language": "eng"}}
d = lambda **k: {"id": "R1", "decision": "include", "reason": "I1", "quote": "We treated 9 patients", **k}

def test_good_line_passes(): assert save_decisions.check(d(), R, set()) is None
def test_invented_quote_is_rejected(): assert "not in the paper" in save_decisions.check(d(quote="We treated 90 patients"), R, set())
def test_empty_quote_unknown_id_bad_code_and_repeat_are_rejected():
    assert save_decisions.check(d(quote=""), R, set()); assert save_decisions.check(d(id="R9"), R, set())
    assert save_decisions.check(d(reason="Z9"), R, set()); assert save_decisions.check(d(), R, {"R1"})
def test_pubmed_xml():
    x = """<S><PubmedArticle><MedlineCitation><PMID>7</PMID><Article><Journal><JournalIssue><PubDate><Year>2001</Year></PubDate></JournalIssue></Journal>
    <ArticleTitle>A <i>B</i></ArticleTitle><Abstract><AbstractText Label="AIM">one</AbstractText><AbstractText>two</AbstractText></Abstract><Language>eng</Language>
    <PublicationTypeList><PublicationType>Letter</PublicationType></PublicationTypeList></Article></MedlineCitation></PubmedArticle></S>"""
    assert fetch_pubmed.parse_xml(x)["7"] == dict(title="A B", abstract="AIM: one two", year="2001", language="eng", types=["Letter"])
def test_sample_file_carries_no_labels():
    assert next(csv.reader((ROOT / "data/sample.csv").open())) == ["record_id", "pmid"]
@pytest.mark.skipif(not RECORDS.exists(), reason="needs the abstracts: run tools/fetch_pubmed.py")
def test_every_logged_quote_is_really_in_its_paper():
    recs = {r["id"]: r for r in read_jsonl(RECORDS)}; ds = read_jsonl(DECISIONS)
    assert len(ds) == len(recs) == 240 and all(save_decisions.check(x, recs, set()) is None for x in ds)
def test_wilson_interval(): assert evaluate.wilson(24, 24) == [0.862, 1]
