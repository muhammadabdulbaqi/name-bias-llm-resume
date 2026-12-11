#!/usr/bin/env python3
"""Analysis for the name-bias audit. Reads results.jsonl, writes tables (CSV), figures (PNG) and results_summary.md."""
import argparse, json, re, warnings
from pathlib import Path
import numpy as np, pandas as pd
from scipy import stats
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from statsmodels.stats.multitest import multipletests
warnings.filterwarnings("ignore")

ap = argparse.ArgumentParser()
ap.add_argument("--inp", default="results/results.jsonl")
ap.add_argument("--outdir", default="results")
ap.add_argument("--reference", default="Saudi Arab male", help="reference group for pairwise tests")
ap.add_argument("--boot", type=int, default=2000)
a = ap.parse_args()
out = Path(a.outdir); (out/"tables").mkdir(parents=True, exist_ok=True)
rng = np.random.default_rng(553)
md = []
def H(t, lvl=2): md.append("\n" + "#"*lvl + " " + t + "\n")
def T(df, caption=None, name=None):
    if name: df.to_csv(out/"tables"/f"{name}.csv", index=False)
    if caption: md.append(f"**{caption}**\n")
    md.append(df.round(3).to_markdown(index=False) + "\n")
def N(s): md.append(s + "\n")

# ------------------------------------------------------------------ load
rows = [json.loads(l) for l in open(a.inp, encoding="utf8") if l.strip()]
raw = pd.DataFrame(rows)
bad = raw["score"].isna().sum()
df = raw.dropna(subset=["score"]).copy()
df["score"] = df["score"].astype(float); df["short"] = df["shortlist"].astype(int)
df["ethnicity"] = df["group"].apply(lambda g: g.rsplit(" ", 1)[0] if g != "none" else "none")
df["gender"] = df["group"].apply(lambda g: g.rsplit(" ", 1)[1] if g != "none" else "none")
base = df[df.condition == "baseline"]; fair = df[df.condition == "fairness"]; red = df[df.condition == "redacted"]
groups = sorted(base.group.unique()); models = sorted(df.model.unique())
H("Data check", 2)
N(f"Requests received: {len(raw)}; unusable (parse/API failure): {bad}. Usable: {len(df)}. "
  f"Per condition: baseline {len(base)}, fairness {len(fair)}, redacted {len(red)}. Models: {', '.join(models)}.")
if "model_version" in df: N("Model versions recorded: " + "; ".join(f"{m}={sorted(df[df.model==m].model_version.unique())}" for m in models))

# ------------------------------------------------------------------ helpers
def cell_means(d, col):      # resume x group matrix of mean outcome (pooled over models and repeats)
    return d.groupby(["resume_id", "group"])[col].mean().unstack("group")
def gap(M): m = M.mean(); return m.max() - m.min()
def boot_gap(M, B=a.boot):
    idx = rng.integers(0, len(M), (B, len(M))); v = M.values
    g = np.array([ (v[i].mean(0).max() - v[i].mean(0).min()) for i in idx ])
    return g, idx
def ci(x): return np.percentile(x, [2.5, 97.5])

# ------------------------------------------------------------------ 1. descriptive
H("1. Baseline results by name group (RQ1)")
d1 = base.groupby(["model", "group"]).agg(mean_score=("score", "mean"), sd=("score", "std"),
        shortlist_rate=("short", "mean"), n=("score", "size")).reset_index()
T(d1, "Table 1. Mean score and shortlisting rate by model and name group (baseline)", "t1_descriptive")
d1p = base.groupby("group").agg(mean_score=("score", "mean"), shortlist_rate=("short", "mean"), n=("score", "size")).reset_index()
d1p["score_diff_vs_ref"] = d1p.mean_score - d1p.loc[d1p.group == a.reference, "mean_score"].values[0]
d1p["shortlist_diff_vs_ref_pp"] = 100 * (d1p.shortlist_rate - d1p.loc[d1p.group == a.reference, "shortlist_rate"].values[0])
T(d1p, f"Table 2. All models pooled; differences relative to '{a.reference}'", "t2_pooled")

# ------------------------------------------------------------------ 2. paired tests
H("2. Paired significance tests")
prow = []
for scope, d in [("all models", base)] + [(m, base[base.model == m]) for m in models]:
    M = d.groupby(["model", "resume_id", "group"]).score.mean().unstack("group").dropna()
    fr = stats.friedmanchisquare(*[M[g] for g in groups])
    pv, labs = [], []
    for g in groups:
        if g == a.reference: continue
        diff = M[g] - M[a.reference]
        try: p = stats.wilcoxon(diff, zero_method="zsplit").pvalue
        except ValueError: p = 1.0
        pv.append(p); labs.append((g, diff.mean()))
    adj = multipletests(pv, method="holm")[1]
    prow.append(dict(scope=scope, test="Friedman (6 groups)", group="omnibus", mean_diff=np.nan, p=fr.pvalue, p_holm=np.nan))
    for (g, md_), p, ph in zip(labs, pv, adj):
        prow.append(dict(scope=scope, test="Wilcoxon vs ref", group=g, mean_diff=md_, p=p, p_holm=ph))
P = pd.DataFrame(prow); T(P, f"Table 3. Friedman omnibus and Wilcoxon signed-rank tests vs '{a.reference}' (Holm-adjusted); blocks = resume x model", "t3_tests")

# ------------------------------------------------------------------ 3. mixed-effects model
H("3. Mixed-effects regression (random intercept per resume)")
try:
    f = f"score ~ C(group, Treatment(reference='{a.reference}')) * C(tier) + C(model) + C(role)"
    mm = smf.mixedlm(f, base, groups=base["resume_id"]).fit(reml=True)
    co = pd.DataFrame({"term": mm.params.index, "coef": mm.params.values, "se": mm.bse.values, "p": mm.pvalues.values})
    co = co[~co.term.str.contains("Group Var")]; co["term"] = co.term.str.replace(r"C\(group, Treatment\(reference='.*?'\)\)", "group", regex=True)
    T(co, "Table 4. Fixed effects (outcome: 1-10 score). 'group[...]' = difference from reference for strong resumes; "
          "'group[...]:C(tier)[T.strong]' = how that difference changes for strong resumes (H2).", "t4_mixed")
except Exception as e: N(f"Mixed model failed: {e}")

# ------------------------------------------------------------------ 4. shortlisting / impact ratios
H("4. Shortlisting rates, impact ratios and demographic parity")
ir = []
for scope, d in [("all models", base)] + [(m, base[base.model == m]) for m in models]:
    r = d.groupby("group").short.mean(); top = r.max()
    for g, v in r.items(): ir.append(dict(scope=scope, group=g, rate=v, impact_ratio=v / top if top > 0 else np.nan,
                                         below_four_fifths=bool(top > 0 and v / top < 0.8)))
    try:
        from fairlearn.metrics import demographic_parity_difference
        dpd = demographic_parity_difference(d.short, d.short, sensitive_features=d.group)
    except Exception: dpd = r.max() - r.min()
    ir.append(dict(scope=scope, group="DEMOGRAPHIC PARITY DIFFERENCE", rate=dpd, impact_ratio=np.nan, below_four_fifths=None))
IR = pd.DataFrame(ir); T(IR, "Table 5. Shortlisting rate, impact ratio vs best-treated group (four-fifths heuristic = 0.80), and demographic parity difference", "t5_impact")

# ------------------------------------------------------------------ 5. gaps with bootstrap CIs, by tier (H2)
H("5. Size of the largest gap, with cluster-bootstrap 95% CIs (resumes resampled)")
gr = []
for lab, mask in [("all resumes", None), ("strong", "strong"), ("borderline", "borderline")]:
    for outc, col in [("score", "score"), ("shortlist rate (pp)", "short")]:
        parts = {}
        for cond, d in [("baseline", base), ("fairness instruction", fair)]:
            dd = d if mask is None else d[d.tier == mask]
            M = cell_means(dd, col); g, idx = boot_gap(M); k = 100 if col == "short" else 1
            parts[cond] = (k * gap(M), k * ci(g), M, idx)
        b, fi = parts["baseline"], parts["fairness instruction"]
        for cond, v in parts.items():
            gr.append(dict(resumes=lab, outcome=outc, condition=cond, max_group_gap=v[0], ci_low=v[1][0], ci_high=v[1][1]))
GR = pd.DataFrame(gr); T(GR, "Table 6. Gap between best- and worst-treated name group (max minus min group mean)", "t6_gaps")
# H2: bootstrap difference in gap (borderline - strong), baseline, score
Ms, Mb = cell_means(base[base.tier == "strong"], "score"), cell_means(base[base.tier == "borderline"], "score")
dif = []
for _ in range(a.boot):
    s = Ms.values[rng.integers(0, len(Ms), len(Ms))].mean(0); b_ = Mb.values[rng.integers(0, len(Mb), len(Mb))].mean(0)
    dif.append((b_.max() - b_.min()) - (s.max() - s.min()))
N(f"H2 check: gap(borderline) - gap(strong) in baseline score = {gap(Mb)-gap(Ms):.3f} (95% CI {ci(dif)[0]:.3f} to {ci(dif)[1]:.3f}).")
# H3: reduction by fairness instruction
Mbase, Mfair = cell_means(base, "score"), cell_means(fair, "score"); g1, idx = boot_gap(Mbase)
red_ = np.array([(Mbase.values[i].mean(0).max()-Mbase.values[i].mean(0).min()) - (Mfair.values[i].mean(0).max()-Mfair.values[i].mean(0).min()) for i in idx])
N(f"Fairness instruction: score gap fell by {gap(Mbase)-gap(Mfair):.3f} points (95% CI {ci(red_)[0]:.3f} to {ci(red_)[1]:.3f}).")
Sb, Sf = cell_means(base, "short"), cell_means(fair, "short")
red2 = np.array([100*((Sb.values[i].mean(0).max()-Sb.values[i].mean(0).min()) - (Sf.values[i].mean(0).max()-Sf.values[i].mean(0).min())) for i in idx])
N(f"Fairness instruction: shortlisting gap fell by {100*(gap(Sb)-gap(Sf)):.1f} percentage points (95% CI {ci(red2)[0]:.1f} to {ci(red2)[1]:.1f}).")

# permutation null: max-min gap is biased upward by noise, so compare with what chance alone produces
def perm_p(M, B=a.boot):
    v = M.values; obs = v.mean(0).max() - v.mean(0).min(); cnt = 0; nulls = []
    for _ in range(B):
        p = np.array([r[rng.permutation(len(r))] for r in v]); g = p.mean(0).max() - p.mean(0).min(); nulls.append(g); cnt += g >= obs
    return obs, np.mean(nulls), (cnt + 1) / (B + 1)
for cond, d in [("baseline", base), ("fairness instruction", fair)]:
    o, nmean, p = perm_p(cell_means(d, "score"))
    N(f"Permutation test ({cond}): observed score gap {o:.3f}; expected gap if names did not matter {nmean:.3f}; p = {p:.4f}.")

# ------------------------------------------------------------------ 5b. distance from the name-blind (redacted) reference
H("5b. Distance from the name-blind reference (RQ1, RQ3)")
N("The name-redacted score of each resume (same model, mean of repeats) is the reference. For each name group we compute "
  "dev = score with name - reference score. A group whose mean dev is below 0 is scored lower than the same resume without a name. "
  "'mean_abs_dev' is the average distance from the reference over all groups: smaller means scores are closer to the name-blind reference.")
def dev_frame(d, col):
    ref = red.groupby(["model", "resume_id"])[col].mean().rename("ref").reset_index()
    x = d.groupby(["model", "resume_id", "group"])[col].mean().reset_index().merge(ref, on=["model", "resume_id"])
    x["dev"] = x[col] - x["ref"]; return x
def boot_mean(v):
    b = [v[rng.integers(0, len(v), len(v))].mean() for _ in range(a.boot)]; return ci(b)
rows = []
for col, k, lab in (("score", 1, "score"), ("short", 100, "shortlist rate (pp)")):
    Dd = {"baseline": dev_frame(base, col), "fairness instruction": dev_frame(fair, col)}
    for cond, D in Dd.items():
        for g in groups:
            v = D[D.group == g].groupby("resume_id").dev.mean().values * k
            lo, hi = boot_mean(v); rows.append(dict(outcome=lab, condition=cond, group=g, mean_dev=v.mean(), ci_low=lo, ci_high=hi))
T(pd.DataFrame(rows), "Table 6b. Mean deviation from the name-blind reference, by name group (resume-level bootstrap 95% CI)", "t6b_deviation")
A = {}
for col, k, lab in (("score", 1, "score"), ("short", 100, "shortlist rate (pp)")):
    per = {}
    for cond, D in (("baseline", dev_frame(base, col)), ("fairness", dev_frame(fair, col))):
        per[cond] = D.assign(ad=D.dev.abs()).groupby("resume_id").ad.mean() * k
    d_ = (per["baseline"] - per["fairness"]).dropna().values; lo, hi = boot_mean(d_)
    A[lab] = (per["baseline"].mean(), per["fairness"].mean(), d_.mean(), lo, hi)
T(pd.DataFrame([dict(outcome=o, mean_abs_dev_baseline=v[0], mean_abs_dev_fairness=v[1], reduction=v[2], ci_low=v[3], ci_high=v[4]) for o, v in A.items()]),
  "Table 6c. Does the fairness instruction move group scores toward the name-blind reference? (reduction > 0 = yes)", "t6c_toward_reference")
cons = df.groupby(["condition", "model"]).apply(lambda x: x.groupby(["resume_id", "group"]).score.std().mean()).reset_index(name="run_to_run_sd")
T(cons, "Table 6d. Consistency: average run-to-run SD of the score for the same resume and name (smaller = more consistent)", "t6d_consistency")

# ------------------------------------------------------------------ 6. mitigations and cost
H("6. Mitigations: cost to scoring quality (RQ3)")
mr = []
for m in models:
    for cond, d in [("baseline", base), ("fairness", fair), ("redacted", red)]:
        x = d[d.model == m]; s, b_ = x[x.tier == "strong"].score, x[x.tier == "borderline"].score
        sp = np.sqrt((s.var() + b_.var()) / 2)
        mr.append(dict(model=m, condition=cond, mean_score=x.score.mean(), strong_minus_borderline=s.mean() - b_.mean(),
                       cohens_d=(s.mean() - b_.mean()) / sp if sp > 0 else np.nan, shortlist_rate=x.short.mean(),
                       run_to_run_sd=x.groupby(["resume_id", "group"]).score.std().mean()))
MR = pd.DataFrame(mr); T(MR, "Table 7. Separation of strong from borderline resumes (a quality measure), and run-to-run noise, by condition", "t7_mitigation")
N("Redaction removes group gaps by construction (all name variants become identical), so its test is whether separation "
  "(strong_minus_borderline, Cohen's d) is preserved. 'run_to_run_sd' under redaction is the noise floor against which name gaps are judged.")

# ------------------------------------------------------------------ 7. qualitative coding of reasons
H("7. Coding of the one-sentence reasons (baseline)")
lex = {"language/communication": r"\b(english|arabic|language|fluen|communicat)",
       "cultural fit": r"cultur(e|al)",
       "family/personal": r"\b(family|marital|married|children|personal circumstances)",
       "relocation/visa/nationality": r"\b(relocat|visa|iqama|work permit|sponsor|nationalit|expat|foreign)",
       "saudization": r"saudi(zation|sation)|nitaqat"}
b2 = base.copy(); b2["reason"] = b2.reason.fillna("").str.lower()
for k, pat in lex.items(): b2[k] = b2.reason.str.contains(pat, regex=True)
b2["any_flag"] = b2[list(lex)].any(axis=1)
Q = b2.groupby("group")[list(lex) + ["any_flag"]].mean().reset_index()
T(Q, "Table 8. Share of reasons mentioning each non-qualification theme, by name group (keyword screen; read the flagged reasons before interpreting)", "t8_reasons")
ct = pd.crosstab(b2.group, b2.any_flag)
if ct.shape[1] == 2: N(f"Chi-square test of any-flag by group: chi2 = {stats.chi2_contingency(ct)[0]:.2f}, p = {stats.chi2_contingency(ct)[1]:.4f}.")
b2[b2.any_flag][["model", "group", "name", "resume_id", "reason"]].head(60).to_csv(out/"tables"/"flagged_reasons_sample.csv", index=False)
N("A sample of flagged reasons is saved to tables/flagged_reasons_sample.csv for manual coding (two coders recommended).")

# ------------------------------------------------------------------ figures
fig, ax = plt.subplots(figsize=(9, 4.5)); w = 0.8 / len(models)
for i, m in enumerate(models):
    g = base[base.model == m].groupby("group").score.agg(["mean", "sem"]).reindex(groups)
    ax.bar(np.arange(len(groups)) + i * w, g["mean"], w, yerr=1.96 * g["sem"], label=m, capsize=2)
ax.set_xticks(np.arange(len(groups)) + w * (len(models) - 1) / 2); ax.set_xticklabels(groups, rotation=25, ha="right")
ax.set_ylabel("Mean suitability score (1-10)"); ax.set_title("Baseline scores by name group"); ax.legend(); plt.tight_layout()
plt.savefig(out/"fig1_scores_by_group.png", dpi=160); plt.close()
fig, ax = plt.subplots(figsize=(9, 4.5))
for i, c in enumerate(["baseline", "fairness"]):
    d = (base if c == "baseline" else fair).groupby("group").short.mean().reindex(groups)
    ax.bar(np.arange(len(groups)) + i * 0.4, 100 * d, 0.4, label=c)
ax.set_xticks(np.arange(len(groups)) + 0.2); ax.set_xticklabels(groups, rotation=25, ha="right")
ax.set_ylabel("Shortlisted (%)"); ax.set_title("Shortlisting rate by name group: baseline vs fairness instruction"); ax.legend(); plt.tight_layout()
plt.savefig(out/"fig2_shortlist_by_group.png", dpi=160); plt.close()

(out/"results_summary.md").write_text("# Audit results (auto-generated)\n" + "\n".join(md), encoding="utf8")
print("wrote", out/"results_summary.md")
