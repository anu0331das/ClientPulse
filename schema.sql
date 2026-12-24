CREATE TABLE IF NOT EXISTS clients (
    alias TEXT PRIMARY KEY
);
CREATE TABLE IF NOT EXISTS checkins (
    alias TEXT REFERENCES clients(alias) ON DELETE CASCADE,
    week DATE NOT NULL,
    done INTEGER NOT NULL CHECK(done BETWEEN 0 AND 21),
    planned INTEGER NOT NULL CHECK(planned BETWEEN 0 AND 21),
    sleep NUMERIC CHECK(sleep BETWEEN 0 AND 24),
    energy INTEGER CHECK(energy BETWEEN 1 AND 5),
    PRIMARY KEY(alias,week)
);
CREATE TABLE IF NOT EXISTS lifts (
    alias TEXT NOT NULL,
    week DATE NOT NULL,
    exercise TEXT NOT NULL,
    weight NUMERIC NOT NULL CHECK(weight BETWEEN 1 AND 2000),
    reps INTEGER NOT NULL CHECK(reps BETWEEN 2 AND 10),
    PRIMARY KEY(alias,week,exercise),
    FOREIGN KEY(alias,week) REFERENCES checkins(alias,week) ON DELETE CASCADE
);
CREATE VIEW IF NOT EXISTS strength AS
SELECT *, weight*(1.0+reps/30.0) AS estimated_max_lb FROM lifts;
