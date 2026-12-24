"""Shared paths and small helpers."""
import json, re, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parent.parent
RECORDS = ROOT / "data/records.jsonl"
DECISIONS = ROOT / "outputs/decisions.jsonl"
CLOCK = ROOT / "outputs/clock.json"
CODES = {"I1": "include", "U1": "unsure", "E1": "exclude", "E2": "exclude", "E3": "exclude", "E4": "exclude", "E5": "exclude"}

PUBLIC = ROOT / "data/papers.jsonl"

def read_records():
    """Papers with abstracts if they were downloaded, else the public list, which has titles only."""
    return read_jsonl(RECORDS) or read_jsonl(PUBLIC)

def config(): return json.loads((ROOT / "config/review.json").read_text(encoding="utf-8"))
def read_jsonl(p): return [json.loads(l) for l in Path(p).read_text(encoding="utf-8").splitlines() if l.strip()] if Path(p).exists() else []
def read_clock(): return json.loads(CLOCK.read_text()) if CLOCK.exists() else []
def write_clock(c): CLOCK.parent.mkdir(exist_ok=True); CLOCK.write_text(json.dumps(c, indent=2))
def norm(s): return re.sub(r"\s+", " ", unicodedata.normalize("NFKC", s or "")).strip().lower()
