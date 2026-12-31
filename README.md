# BodyMetrics · DXA Body Composition Estimator

[Try the interactive study](https://anu0331das.github.io/ClientPulse/) · [Methods and reproduction](composition/README.md) · [Full results](composition/results.json)

**How much does a tape measure add to a trainer’s intake?** I compared estimates from six common intake fields with whole-body DXA scans. On 2,249 adults from a later survey cycle, adding waist and upper-arm measurements and their height ratios cut body-fat error by **13.4%**. Adding a diet recall and lifestyle questionnaire improved it by just another 0.06 percentage points.

## Test results

Mean absolute error on the same 2017–18 participants. Lower is better. Lean mass excludes bone mineral and includes more than muscle.

| Information available | Body fat (percentage points) | Lean soft tissue (kg) |
|---|---:|---:|
| BMI alone | 5.99 | 8.66 |
| BMI, age and recorded sex | 3.07 | 4.25 |
| Also height and weight separately | 3.07 | 2.41 |
| **Also waist and upper arm** | **2.66** | **2.17** |
| Also dietary recall | 2.64 | 2.16 |
| Also sleep and activity | 2.60 | 2.15 |

The simulator uses the six-input tape model. Its body-fat error reduction versus the scale model was 0.41 percentage points (paired 95% bootstrap interval 0.35–0.47). This additional comparison was exploratory. The results do not establish that changing habits would change body composition.

## How it works

- Joined 24 public [CDC NHANES](https://wwwn.cdc.gov/nchs/nhanes/continuousnhanes/default.aspx) files with SQL and Python. [Cohort audit](composition/audit.json) tracks the 11,041 complete adult records.
- Compared OLS, Ridge, Lasso, random forest and XGBoost across six feature sets and two targets. Selected algorithms by holding out each of the three development cycles in turn, then evaluated on 2017–18.
- Examined subgroup errors and TreeSHAP contributions. The dashboard runs offline, with no input data uploaded. Use hypothetical examples. Estimates are for education and are not medical assessments.

Open [docs/index.html](docs/index.html) locally in a browser or run the [Python pipeline](composition/README.md). The browser implementation was checked against all 4,498 Python test predictions.

The earlier [Client Pulse training demo](COACH.md) uses fictional data and is separate from this study. The repository URL is retained for existing links.
