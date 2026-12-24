# Client Pulse · data foundation
Use synthetic data only. This is a local single-coach development build. It has no login, privacy controls or live connection between the HTML and Python yet.

Use demo.csv to reproduce the dashboard example.

## Run from this folder with Python 3.11+
    python3 -m unittest -v
    python3 pulse.py --db demo.sqlite --csv demo.csv --preview
    python3 pulse.py --db demo.sqlite --csv demo.csv --through 2026-12-21

Preview creates empty tables if needed and rolls back the data. Run the last command again to verify unchanged counts. Use --through with a Monday for the four calendar weeks ending that Monday inclusive. The HTML has its own older per-lift attendance calculation. For full weekly reporting use the CLI. 

## Weekly input
One row per top set. Repeat the same weekly values for each lift. Example with a missed week and a planned rest week:

    id,week,exercise,weight,reps,done,planned,sleep,energy
    C01,2026-12-07,Squat,185,5,2,3,7.5,4
    C01,2026-12-07,Bench press,135,5,2,3,7.5,4
    C01,2026-12-14,,,,0,3,6,2
    C01,2026-12-21,,,,0,0,,

Use alias IDs, Mondays, weight in pounds, 2–10 reps, completed and planned sessions, optional average nightly sleep hours and optional energy 1–5. Blank lift fields are supported by the Python importer only. Missing weeks remain unknown. Attendance counts completed planned sessions once per week and lists extras separately. The report lists clients with at least one log in the selected period.

Aliases and exercises are case insensitive. Identical records collapse. Conflicts reject the whole batch. Check the reported values and correct the source before retrying. Stored records cannot be edited through this importer. Use separate demo databases for independent scenarios.

## Optional PostgreSQL path
Install psycopg 3 with its binary extra in a virtual environment. Set PULSE_DB to a secure PostgreSQL connection URI for a dedicated empty development database and omit --db. The application initializes schema.sql and adapts view creation for PostgreSQL. This path needs integration testing. SQLite needs no packages.
