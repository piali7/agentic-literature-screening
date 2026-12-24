<img src="assets/banner.svg" alt="An AI agent screened 240 medical abstracts and kept every study in the final review. Two people would need an estimated 240 minutes. The agent and one person need 40." width="100%">

# Agentic AI Workflow for Literature Screening

![Python 3](https://img.shields.io/badge/Python-3-b34a1f) ![Agent: Claude](https://img.shields.io/badge/Agent-Claude-1c1411) ![Framework: WAT](https://img.shields.io/badge/Framework-Workflows%20%C2%B7%20Agents%20%C2%B7%20Tools-b34a1f) ![Data: SYNERGY+](https://img.shields.io/badge/Data-SYNERGY%2B%20%26%20PubMed-1c1411)

| | |
|---|---|
| **Problem** | To find out which treatment works, medical researchers first sort through thousands of papers by hand. Most turn out to be irrelevant. |
| **Solution** | An AI agent reads each title and abstract, decides if the paper is worth reading in full, and quotes the words behind its decision. When it is unsure, it asks a person. |
| **Result** | On 240 real papers, it kept all 24 studies that experts had chosen for their final review. Estimated screening time fell from 4 hours to 40 minutes. |

## How it works

```mermaid
flowchart LR
    A[240 papers<br>from PubMed] --> B[Tool serves<br>a batch]
    B --> C{Agent reads<br>and decides}
    C --> D[Tool checks<br>every quote]
    D -- quote not in paper --> C
    D --> E[Include: 57]
    D --> F[Exclude: 164]
    D --> G[Unsure: 19]
    G --> H((Person<br>decides))
    style C fill:#b34a1f,color:#fff,stroke:#b34a1f
    style H fill:#1c1411,color:#fff,stroke:#1c1411
```

The agent judges, and code does everything that must be exact.

| Layer | Job | Where |
|---|---|---|
| **Workflow** | The screening procedure, with seven reason codes fixed before the first paper was read | [`workflows/screen_literature.md`](workflows/screen_literature.md) |
| **Agent** | Reads, decides and quotes its evidence | [`CLAUDE.md`](CLAUDE.md) |
| **Tools** | Sample, serve, check, time and score | [`tools/`](tools) |

## Results

| Papers | Agent kept | Better when |
|---|---|---|
| Studies in the experts' final review | **24 of 24** | High |
| Other papers experts read in full | 31 of 36 | High |
| Papers experts rejected early | 21 of 180 | Low |

A plain keyword filter on the same papers kept only 20 of the 24 key studies.

**Time.** Two people at 30 seconds an abstract need 240 minutes. The agent took 2 minutes, and one person needs 38 more to check the 76 papers it kept. That is 83% less. Agent time was measured. Human time is an estimate from [published rates](https://pmc.ncbi.nlm.nih.gov/articles/PMC7268596/).

Every decision, with its quote, is in [`outputs/decisions.jsonl`](outputs/decisions.jsonl). The full write-up is [`reports/case_study.html`](reports/case_study.html): download it and open it in a browser.

## Python scripts

| Script | What it does |
|---|---|
| [`make_sample.py`](tools/make_sample.py) | Draws a shuffled sample and seals the expert answers |
| [`fetch_pubmed.py`](tools/fetch_pubmed.py) | Downloads titles and abstracts from PubMed |
| [`serve_batch.py`](tools/serve_batch.py) | Hands the agent its next batch and starts the clock |
| [`save_decisions.py`](tools/save_decisions.py) | Rejects any quote that is not in the paper, then logs the batch |
| [`review_queue.py`](tools/review_queue.py) | Lists the unsure papers for a person |
| [`evaluate.py`](tools/evaluate.py) | Opens the expert answers and scores the agent |
| [`baseline.py`](tools/baseline.py) | Scores a plain keyword filter for comparison |
| [`compare_time.py`](tools/compare_time.py) | Compares agent time with human time |
| [`build_report.py`](tools/build_report.py) | Builds the case study page |

## Try it

Needs Python 3 and no extra packages.

```bash
git clone https://github.com/piali7/agentic-literature-screening.git
cd agentic-literature-screening
python tools/evaluate.py        # score the logged run against the experts
python tools/compare_time.py    # human time against agent time
```

In VS Code, the same steps are under **Terminal > Run Task**.

<details>
<summary><b>Run the agent again from scratch</b></summary>

1. Move `outputs/` somewhere safe, so that screening starts from zero.
2. Run `python tools/fetch_pubmed.py` to download the abstracts. For a new set of papers, change `seed` in `config/review.json` and run `python tools/make_sample.py` first.
3. Open the folder in Claude Code and say: *Follow workflows/screen_literature.md and stop at the wait step.*
4. Fill in `outputs/human_review.csv`, then ask it to do step 8.

</details>

## Limits

- This is one review and one run. With 24 key studies, the true rate could be as low as 86% (95% confidence interval).
- The papers and the review are public, so the model may have seen them in training.
- The first run was done by Claude Opus 5.6 in a Claude cloud session on 24 December 2026, with papers from the PubMed connector. The parser in `fetch_pubmed.py` is tested, but its live download has not been run yet.
- Abstracts can be under copyright, so this repo holds titles and PubMed IDs only.

## Sources

- Expert decisions and criteria: [SYNERGY+](https://github.com/asreview/synergy-dataset) (CC0), van der Kuil et al., 2026
- Original review: Appenzeller-Herzog et al., [Liver International, 2019](https://doi.org/10.1111/liv.14179)
- Papers: PubMed, U.S. National Library of Medicine

Project by [Piali Sarkar](https://github.com/piali7), built with Claude. Not medical advice.
