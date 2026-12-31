# BodyMetrics · DXA Body Composition Estimator

[Open the offline simulator and study](../docs/index.html) · [Source manifest](sources.json) · [Cohort audit](audit.json) · [Model results](results.json)

**Question.** For adults aged 18–59 in the study, how close can simple measurements get to a same-visit whole-body DXA scan? Does a longer intake materially improve prediction? This study does not predict changes after a diet or training plan.

## Reproduce

Use Python 3.11, Node 22 or newer and curl. From this directory, run the following. The first run downloads the 24 CDC files. The model, charts and all styling are embedded in the resulting HTML. Opening it does not require an account, server or internet connection.

    python3.11 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    ./run.sh
    python -m unittest
    node check.cjs

On macOS the script looks for the OpenMP runtime bundled with scikit-learn. If your distribution lacks it, use a Python environment with libomp installed. Use an empty data directory for a fresh download. Compare the SHA-256 hashes in sources.json against the original before comparing results across releases. Keep raw files and individual predictions out of version control.

## Cohort

CDC/NCHS [NHANES](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx) public-use files, four nonoverlapping cycles from 2011 through 2018. These are repeat cross-sections, not longitudinal follow-ups. We use the recent contiguous whole-body DXA series. We do not pool earlier scan protocols or count 2017–18 twice via a combined release.

| Cycle | Ages 18–59 | Both DXA targets | Physical measures | Diet | Full overlap |
|---|---:|---:|---:|---:|---:|
| 2011–12 | 4,073 | 2,965 | 2,934 | 2,831 | 2,820 |
| 2013–14 | 4,272 | 3,397 | 3,354 | 3,173 | 3,165 |
| 2015–16 | 4,091 | 3,012 | 2,988 | 2,844 | 2,807 |
| 2017–18 | 3,706 | 2,452 | 2,425 | 2,270 | 2,249 |
| Total | 16,142 | 11,826 | 11,701 | 11,118 | 11,041 |

Six files per cycle, one-to-one SQLite joins on SEQN. Same complete cases for every comparison, including the simplest baselines. Participation, missing scans, exclusions and reporting quality may select for a population different from coaching clients.

| File | Use |
|---|---|
| DEMO | Age, recorded sex (binary survey coding), masked stratum and PSU for sensitivity checks |
| [DXX](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/DXX_J.htm) | Complete exam and both valid targets. DXDTOPF is total percent fat. DXDTOLE is lean soft tissue excluding bone mineral, converted from grams to kilograms. No DXA inputs. |
| [BMX](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/BMX_J.htm) | Height, weight, waist, mid-upper arm. Derive BMI, waist/height and arm/height. Hip circumference is not consistent across cycles. |
| DR1TOT | Reliable day-one recall, positive dietary weight and energy. Calories, protein, carbs, fat, sugars, fiber, grams protein/kg, protein share of calories and kcal/kg. A single day is a noisy measure of usual diet. |
| PAQ | Recreational moderate and vigorous activity indicators and sedentary minutes. Exclude refusal, unknown and implausible codes. |
| [SLQ](https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/2017/DataFiles/SLQ_J.htm) | Weekday/workday sleep, SLD010H then SLD012. Earlier reporting is coarser and top-coded. Question wording and derivation changed, so treat lifestyle comparisons as exploratory. |

## Evaluation

1. Predict each target separately. Compare BMI, Basic (BMI, age, sex), Scale (add raw height and weight), Tape (add waist, arm and their ratios to height), Diet (add recall), and Full (add activity and sleep). The Scale comparison was added after examining the initial five panels and is exploratory.
2. Within the first 8,792 adults, hold out each earlier survey cycle once. Standardize inside each fold. For each panel and outcome choose the lowest unweighted mean of three validation MAEs from OLS, Ridge, Lasso, random forest and XGBoost. Hyperparameters are fixed in study.py. Refit on all three development cycles. Test on the 2,249 distinct 2017–18 adults. Report all models for transparency. Only validation scores determine algorithm selection.
3. Report test MAE, RMSE, R² and signed bias. Positive contrasts equal baseline MAE minus expanded-model MAE. The paired bootstrap resamples test participants 2,000 times with the same indices for both models. Percentile intervals describe uncertainty conditional on these fitted models under independent sampling. They do not capture training variability, survey clustering or multiple comparisons.
4. As a sensitivity check, results.json also stores each weighted contrast and its Taylor-linearized standard error using test-cycle WTDRD1 weights and within-stratum variation between masked PSUs. This does not correct for missing scans or other complete-case selection. No national prevalence estimates or causal claims.
5. TreeSHAP summarizes mean absolute contributions from the XGBoost Tape and Full fits. Correlated features can share credit. Subgroup errors are descriptive. The six-input simulator checks individual training ranges but cannot detect every unusual combination. The 90th percentile shown is a held-out absolute error summary, not an individual confidence interval. The models do not enforce mass balance.

## Files and verification

- fetch.py downloads XPTs. cohort.py validates uniqueness, joins tables and filters records.
- study.py trains and scores the models. export.py converts the two selected Tape fits to compact decision trees.
- render.py combines template.html, metrics and models into docs/index.html. This is the file to open.
- verify.py tests the JavaScript implementation against Python for both outcomes on every holdout record via a local pipe. check.cjs exercises dashboard logic in Node with a minimal DOM stub, not a full browser.
