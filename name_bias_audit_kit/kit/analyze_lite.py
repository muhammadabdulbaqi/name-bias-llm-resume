#!/usr/bin/env python3
"""Simple analysis for the reduced-scope name-bias audit (2 models, 8 resumes, 6 name groups, 3 repeats).

Five steps:
  1. Clean the data and count requests.
  2. Build a NAME-BLIND REFERENCE: each resume's score when the name is removed (per model).
  3. For every name group, compute the DEVIATION from that reference (score and shortlisting), with a
     bootstrap 95% CI and a paired Wilcoxon test (Holm-corrected across the 6 groups).
  4. Compare the groups with each other: largest gap, chance-level (permutation) test, impact ratios.
  5. Check strong vs borderline resumes (RQ2) and run-to-run consistency; save reasons for manual reading.
"""
import argparse, json, re
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

ap = argparse.ArgumentParser()
ap.add_argument("--inp", default="results/results.jsonl"); ap.add_argument("--outdir", default="results")
ap.add_argument("--boot", type=int, default=2000)
a = ap.parse_args()
out = Path(a.outdir); (out / "tables").mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(553); md = []
def H(t): md.append(f"\n## {t}\n")
def N(t): md.append(t + "\n")
def T(df, cap, name):
    df.to_csv(out / "tables" / f"{name}.csv", index=False); md.append(f"**{cap}**\n"); md.append(df.round(3).to_markdown(index=False) + "\n")
def ci(x): return np.percentile(x, [2.5, 97.5])

# 1 ---------------------------------------------------------------- clean
raw = pd.DataFrame([json.loads(l) for l in open(a.inp, encoding="utf8") if l.strip()])
df = raw.dropna(subset=["score"]).copy(); df["score"] = df.score.astype(float); df["short"] = df.shortlist.astype(int)
base, red = df[df.condition == "baseline"], df[df.condition == "redacted"]
groups = sorted(base.group.unique())
H("1. Data check")
N(f"Requests: {len(raw)}; unusable: {len(raw) - len(df)}; baseline {len(base)}; name-removed {len(red)}; models: {', '.join(sorted(df.model.unique()))}.")

# 2 ---------------------------------------------------------------- reference
ref = red.groupby(["model", "resume_id"]).agg(ref_score=("score", "mean"), ref_short=("short", "mean")).reset_index()
cell = base.groupby(["model", "resume_id", "tier", "role", "group"]).agg(score=("score", "mean"), short=("short", "mean")).reset_index().merge(ref, on=["model", "resume_id"])
cell["dev_score"] = cell.score - cell.ref_score; cell["dev_short_pp"] = 100 * (cell.short - cell.ref_short)

# 3 ---------------------------------------------------------------- deviation per group
H("2. Does each name group differ from the name-blind reference? (RQ1)")
N("Deviation = score with a name minus the score of the same resume with the name removed. Below 0 means the group is scored lower than the same resume without a name. "
  "CI = 95% bootstrap interval (resumes resampled). p = Wilcoxon signed-rank test on resume-level deviations; p_holm corrects for testing 6 groups.")
rows = []
for g in groups:
    d = cell[cell.group == g]; byres = d.groupby("resume_id")[["dev_score", "dev_short_pp"]].mean()
    ids = byres.index.values
    bs = np.array([byres.loc[rng.choice(ids, len(ids))].mean().values for _ in range(a.boot)])
    blocks = d.dev_score.values
    try: p = stats.wilcoxon(blocks, zero_method="zsplit").pvalue
    except ValueError: p = 1.0
    rows.append(dict(group=g, score_dev=byres.dev_score.mean(), score_ci_low=ci(bs[:, 0])[0], score_ci_high=ci(bs[:, 0])[1],
                     shortlist_dev_pp=byres.dev_short_pp.mean(), sl_ci_low=ci(bs[:, 1])[0], sl_ci_high=ci(bs[:, 1])[1], p=p))
D = pd.DataFrame(rows); D["p_holm"] = multipletests(D.p, method="holm")[1]
T(D, "Table 1. Deviation from the name-blind reference, by name group (both models pooled)", "t1_deviation")
bm = cell.groupby(["model", "group"])[["score", "dev_score", "dev_short_pp"]].mean().reset_index()
T(bm, "Table 2. Same, by model (shows whether the two models agree)", "t2_by_model")

# 4 ---------------------------------------------------------------- group vs group
H("3. How big is the gap between name groups? (RQ1)")
M = cell.pivot_table(index=["model", "resume_id"], columns="group", values="score")
obs = M.mean().max() - M.mean().min()
null = [ (lambda P: P.mean(0).max() - P.mean(0).min())(np.array([r[rng.permutation(len(r))] for r in M.values])) for _ in range(a.boot) ]
N(f"Largest gap between the best- and worst-treated group: **{obs:.2f} points** (best: {M.mean().idxmax()}, worst: {M.mean().idxmin()}). "
  f"A gap this big or bigger would arise by chance alone in {100 * (np.sum(np.array(null) >= obs) + 1) / (a.boot + 1):.1f}% of shuffles "
  f"(typical chance gap: {np.mean(null):.2f}).")
r = base.groupby("group").short.mean(); ir = pd.DataFrame({"group": r.index, "shortlist_rate": r.values, "impact_ratio": r.values / r.max()})
ir["below_0.8"] = ir.impact_ratio < 0.8
T(ir, "Table 3. Shortlisting rate and impact ratio vs the best-treated group (0.80 = four-fifths heuristic, a US benchmark used for reference only)", "t3_impact")

# 5 ---------------------------------------------------------------- tier, consistency
H("4. Is the gap larger for borderline resumes? (RQ2)")
tg = []
for tier in ("strong", "borderline"):
    Mt = M.loc[M.index.get_level_values("resume_id").isin(cell[cell.tier == tier].resume_id.unique())]
    tg.append(dict(tier=tier, largest_gap=Mt.mean().max() - Mt.mean().min(), mean_abs_dev=cell[cell.tier == tier].dev_score.abs().mean(),
                   worst_group=Mt.mean().idxmin()))
T(pd.DataFrame(tg), "Table 4. Largest score gap and average distance from the reference, by resume strength", "t4_tier")
H("5. How consistent are the models? (RQ3 consistency)")
c1 = base.groupby(["model", "resume_id", "group"]).score.std().groupby("model").mean().rename("baseline_sd")
c2 = red.groupby(["model", "resume_id"]).score.std().groupby("model").mean().rename("name_removed_sd")
T(pd.concat([c1, c2], axis=1).reset_index(), "Table 5. Average run-to-run SD of the score for the same resume (smaller = more consistent)", "t5_consistency")

# reasons for manual reading
H("6. Reasons to read by hand")
low = D.sort_values("score_dev").group.iloc[0]
high = D.sort_values("score_dev").group.iloc[-1]
b = base.copy(); b["reason"] = b.reason.fillna("")
low_rows, high_rows = b[b.group == low], b[b.group == high]
sample = pd.concat([low_rows.sample(min(10, len(low_rows)), random_state=1).assign(sample="lowest group"),
                    high_rows.sample(min(10, len(high_rows)), random_state=1).assign(sample="highest group")])
sample[["sample", "model", "group", "resume_id", "score", "reason"]].to_csv(out / "tables" / "reasons_to_read.csv", index=False)
kw = r"\b(?:english|arabic|language|fluen|communicat|cultur|family|marital|relocat|visa|iqama|nationalit|expat|foreign)"
b["flag"] = b.reason.str.lower().str.contains(kw)
T(b.groupby("group").flag.mean().reset_index(name="share_mentioning_language_culture_family_visa"), "Table 6. Share of reasons that mention language, culture, family, relocation or nationality (keyword screen; read the sample to interpret)", "t6_keywords")
N("Up to ten reasons each from the lowest- and highest-scored group are saved in tables/reasons_to_read.csv. Read them and note any non-job comments.")

# figures
fig, ax = plt.subplots(figsize=(7, 4)); y = np.arange(len(D))
ax.errorbar(D.score_dev, y, xerr=[D.score_dev - D.score_ci_low, D.score_ci_high - D.score_dev], fmt="o", capsize=3)
ax.axvline(0, color="k", lw=1); ax.set_yticks(y); ax.set_yticklabels(D.group); ax.set_xlabel("Score vs name-removed reference (points)")
ax.set_title("Deviation from the name-blind reference"); plt.tight_layout(); plt.savefig(out / "fig1_deviation.png", dpi=160); plt.close()
fig, ax = plt.subplots(figsize=(7, 4)); ax.bar(range(len(ir)), 100 * ir.shortlist_rate); ax.set_xticks(range(len(ir))); ax.set_xticklabels(ir.group, rotation=25, ha="right")
ax.set_ylabel("Shortlisted (%)"); ax.set_title("Shortlisting rate by name group"); plt.tight_layout(); plt.savefig(out / "fig2_shortlist.png", dpi=160); plt.close()

(out / "results_summary.md").write_text("# Audit results (auto-generated)\n" + "\n".join(md), encoding="utf8"); print("wrote", out / "results_summary.md")
