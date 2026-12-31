# Client Pulse

A strength coach can review attendance, compare weekly top sets and see how well a simple trend predicts next week’s estimated strength. The demo uses four fictional clients and 12 weeks of data.

[Open the live demo](https://anu0331das.github.io/ClientPulse/coach.html) · [View forecast results](RESULTS.md)

![Client Pulse dashboard showing a squat trend, attendance and six-week forecast for synthetic client C01](ClientPulse.png)

**Try it locally** — Open [docs/coach.html](docs/coach.html) after downloading the project. Select C01 and squat for a rising trend, then C03 for six weeks of flat performance. Expand Forecast accuracy to compare all three methods. The read-only demo runs locally without an account or a server.

## What the numbers mean

The sample contains 96 lift records across 48 weekly check-ins. A coach who records both squat and bench press for one client still gets one attendance count for that week. The dashboard tracks the most recent four calendar weeks, shows reporting coverage, and separates extra sessions from planned attendance.

| Next-week estimate | Mean absolute error | Root mean squared error |
|---|---:|---:|
| Repeat the last estimate | 5.10 lb | 6.19 lb |
| Average the last four weeks | 5.65 lb | 7.24 lb |
| Fit a straight line to six weeks | 3.26 lb | 4.31 lb |

Across [48 walk-forward predictions](predictions.csv), the fitted trend had 36.2% lower mean absolute error than repeating the previous value. These fictional histories repeat patterns across athletes. The comparison demonstrates how to evaluate a forecast. It cannot establish real-world accuracy or the effectiveness of a training plan. See [the analysis](RESULTS.md).

## Run the connected app

Use Python 3.11+ and an empty development database. From the project root run:

```sh
python3 server.py
```

Open http://127.0.0.1:8765 and select **Add sample data** under Data controls. Use the form to log a new Monday. Refresh to check persistence. The SQLite file is local. Reimporting matching data adds no duplicates. A conflicting submission cancels the entire import. See [CSV examples](PIPELINE.md).

To use FastAPI instead, create a virtual environment and run:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m uvicorn api:app --host 127.0.0.1 --port 8765
```

Both backends use the same SQLite database. Only run one at a time. Docker Compose is an optional local configuration. Use synthetic data only. The API has no accounts, user isolation or encrypted client storage. Publish only the read-only docs directory.

## Trace a check-in through the system

| Component | Responsibility |
|---|---|
| pulse.py and schema.sql | Validate CSV data, group rows and persist records in one transaction |
| server.py and api.py | Serve the dashboard and handle requests through shared Python code |
| features.py | Calculate rolling means, variation, trends and paired sleep correlations |
| dashboard.html | Render accessible HTML tables and SVG charts with JavaScript and CSS |
| forecast.py and research.py | Compare three estimates using only data available before each target week |
| build_demo.py | Embed synthetic fixtures and benchmark results in a self-contained HTML page |

### Database design

| Table | Unique key | Fields and relationships |
|---|---|---|
| clients | alias | One alias can have many weekly check-ins |
| checkins | alias, week | Completed and planned sessions, sleep and energy |
| lifts | alias, week, exercise | Weight and reps. Each row references one check-in |

The strength view calculates weight × (1 + reps / 30). Compare the same exercise and technique over time. A plateau flag is a review prompt. A deload, technique change or missed session can also explain a change in performance.

## Reproduce the results

With Node 22+ and the Python environment above, run the following commands.

```sh
python research.py
python build_demo.py
python -m unittest -v
python check_api.py
node check_dashboard.cjs
node check_demo.cjs
```

The API check uses a temporary database. The Node checks simulate browser controls. The public demo is built from demo.csv in memory and never reads the local sandbox database.
