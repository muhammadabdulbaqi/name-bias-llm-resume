# Name-bias audit kit for LLM résumé screening (MAI 553), reduced scope

**Question:** does an LLM score the same résumé differently when only the candidate's name changes?

## Scope (reduced, as advised by the instructor)
| | Reduced scope (default) | Original plan |
|---|---|---|
| Models | 2 (Gemini and NVIDIA hosted APIs) | 3 |
| Résumés | 8 (2 roles x 2 strengths x 2 versions) | 12 |
| Name groups | 6 (Saudi Arab, Western, South Asian x male/female), 4 names each | same |
| Repeats per cell | 3 | 5 |
| Conditions | baseline + name-removed reference | + fairness instruction |
| Requests | **336** (288 baseline + 48 name-removed) | 2,340 |
| Analysis | `analyze_lite.py` (5 steps) | `analyze.py` (adds mixed model, Fairlearn, etc.) |

## Run it
```bash
pip install -r requirements.txt

# 1. Pipeline test with the built-in simulator (no real model is called; output is NOT a finding)
python run_audit.py --mock --mock-bias --out dryrun/results.jsonl
python analyze_lite.py --inp dryrun/results.jsonl --outdir dryrun/out

# 2. Real run: ensure .env has GEMINI_API_KEY and NVIDIA_API_KEY
python run_audit.py --limit 10  # smoke test (10 total requests)
python run_audit.py               # 336 requests, resumable
python analyze_lite.py                  # results/results_summary.md, tables/*.csv, 2 figures

# Short run: 4 resumes (one per role/strength) x 1 repeat x 6 name groups
# plus the name-redacted reference, for 56 requests across both models.
python run_audit.py --short
python analyze_lite.py --inp results/results_short.jsonl --outdir results/short

# Complete a concise run in results.jsonl, reusing matching successful rows
# and removing failed/out-of-scope rows before running only the missing cells.
python run_audit.py --complete
python analyze_lite.py
```
The default configuration reads `GEMINI_API_KEY` and `NVIDIA_API_KEY` from `.env` (existing shell environment variables take precedence). By default, requests run sequentially with at least seven seconds between starts. `--short` uses one résumé version and one repeat, and writes to `results/results_short.jsonl` so it does not mix with the standard run. `--complete` uses the same compact scope but cleans `results.jsonl`, retaining only successful cells in that scope and continuing with missing requests. Provider model availability and free-tier limits can change; check Gemini AI Studio and NVIDIA's API catalog before a long run.
To restore the full scope: `python run_audit.py --versions 3 --reps 5 --conditions baseline,redacted,fairness` (add a third model in `models.json`) and use `analyze.py`.

## How the analysis works (plain language)
1. **Clean:** drop failed or unreadable answers and count requests.
2. **Name-blind reference:** for each résumé and model, the average score (and shortlist rate) when the name is removed.
3. **Deviation:** for each name group, how far its score is from that reference. Below 0 = scored lower than the same résumé without a name. We report a 95% bootstrap interval and a paired Wilcoxon test, corrected (Holm) for six groups.
4. **Group gap:** the difference between the best- and worst-scored group, compared with how big a gap shuffling alone would create (permutation test). Shortlisting impact ratios flag groups below 0.80 of the best group (a US heuristic, for reference only).
5. **Strength and consistency:** the gap for strong versus borderline résumés, and the run-to-run variation of scores. Ten reasons from the lowest- and highest-scored groups are saved to read by hand.

## Design notes
- Name rotation: résumé *i*, group *j* gets name `(i + j) mod 4` of that group, so each name is used equally often.
- Request order is shuffled (seed 553). Model versions and timestamps are logged per row.
- The name-removed score is a *reference*, not proof of fairness: the résumé content can still carry bias.
- With only 8 résumés, tests have limited power. Say so in the report.
- A name signals ethnicity, religion, nationality and gender together; report group effects, not single causes.
