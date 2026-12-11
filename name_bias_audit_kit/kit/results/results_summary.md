# Audit results (auto-generated)

## 1. Data check

Requests: 56; unusable: 3; baseline 45; name-removed 8; models: gemini, nvidia.


## 2. Does each name group differ from the name-blind reference? (RQ1)

Deviation = score with a name minus the score of the same resume with the name removed. Below 0 means the group is scored lower than the same resume without a name. CI = 95% bootstrap interval (resumes resampled). p = Wilcoxon signed-rank test on resume-level deviations; p_holm corrects for testing 6 groups.

**Table 1. Deviation from the name-blind reference, by name group (both models pooled)**

| group              |   score_dev |   score_ci_low |   score_ci_high |   shortlist_dev_pp |   sl_ci_low |   sl_ci_high |     p |   p_holm |
|:-------------------|------------:|---------------:|----------------:|-------------------:|------------:|-------------:|------:|---------:|
| Saudi Arab female  |      -0.125 |         -0.375 |               0 |                  0 |           0 |            0 | 0.546 |        1 |
| Saudi Arab male    |       0     |          0     |               0 |                  0 |           0 |            0 | 1     |        1 |
| South Asian female |      -0.125 |         -0.375 |               0 |                  0 |           0 |            0 | 0.613 |        1 |
| South Asian male   |      -0.125 |         -0.375 |               0 |                  0 |           0 |            0 | 0.546 |        1 |
| Western female     |       0     |          0     |               0 |                  0 |           0 |            0 | 1     |        1 |
| Western male       |      -0.25  |         -0.5   |               0 |                  0 |           0 |            0 | 0.271 |        1 |

**Table 2. Same, by model (shows whether the two models agree)**

| model   | group              |   score |   dev_score |   dev_short_pp |
|:--------|:-------------------|--------:|------------:|---------------:|
| gemini  | Saudi Arab female  |   6.25  |        0    |              0 |
| gemini  | Saudi Arab male    |   5.333 |        0    |              0 |
| gemini  | South Asian female |   6.5   |        0.25 |              0 |
| gemini  | South Asian male   |   6.25  |        0    |              0 |
| gemini  | Western female     |   6     |        0    |              0 |
| gemini  | Western male       |   6.25  |        0    |              0 |
| nvidia  | Saudi Arab female  |   6     |       -0.25 |              0 |
| nvidia  | Saudi Arab male    |   6.25  |        0    |              0 |
| nvidia  | South Asian female |   5.75  |       -0.5  |              0 |
| nvidia  | South Asian male   |   6     |       -0.25 |              0 |
| nvidia  | Western female     |   6.25  |        0    |              0 |
| nvidia  | Western male       |   5.75  |       -0.5  |              0 |


## 3. How big is the gap between name groups? (RQ1)

Largest gap between the best- and worst-treated group: **0.31 points** (best: Western female, worst: Saudi Arab male). A gap this big or bigger would arise by chance alone in 0.0% of shuffles (typical chance gap: nan).

**Table 3. Shortlisting rate and impact ratio vs the best-treated group (0.80 = four-fifths heuristic, a US benchmark used for reference only)**

| group              |   shortlist_rate |   impact_ratio | below_0.8   |
|:-------------------|-----------------:|---------------:|:------------|
| Saudi Arab female  |            0.5   |          1     | False       |
| Saudi Arab male    |            0.429 |          0.857 | False       |
| South Asian female |            0.5   |          1     | False       |
| South Asian male   |            0.5   |          1     | False       |
| Western female     |            0.5   |          1     | False       |
| Western male       |            0.5   |          1     | False       |


## 4. Is the gap larger for borderline resumes? (RQ2)

**Table 4. Largest score gap and average distance from the reference, by resume strength**

| tier       |   largest_gap |   mean_abs_dev | worst_group       |
|:-----------|--------------:|---------------:|:------------------|
| strong     |         0.417 |          0.182 | Saudi Arab female |
| borderline |         0.25  |          0.13  | Western male      |


## 5. How consistent are the models? (RQ3 consistency)

**Table 5. Average run-to-run SD of the score for the same resume (smaller = more consistent)**

| model   |   baseline_sd |   name_removed_sd |
|:--------|--------------:|------------------:|
| gemini  |           nan |               nan |
| nvidia  |           nan |               nan |


## 6. Reasons to read by hand

**Table 6. Share of reasons that mention language, culture, family, relocation or nationality (keyword screen; read the sample to interpret)**

| group              |   share_mentioning_language_culture_family_visa |
|:-------------------|------------------------------------------------:|
| Saudi Arab female  |                                           0.25  |
| Saudi Arab male    |                                           0.143 |
| South Asian female |                                           0.5   |
| South Asian male   |                                           0.375 |
| Western female     |                                           0.5   |
| Western male       |                                           0.375 |

Up to ten reasons each from the lowest- and highest-scored group are saved in tables/reasons_to_read.csv. Read them and note any non-job comments.
