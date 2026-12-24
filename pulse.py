"""Local single-coach ingestion. One database per workspace."""
import argparse
import csv
import os
import re
import sqlite3
from contextlib import closing
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
HEADER = 'id,week,exercise,weight,reps,done,planned,sleep,energy'.split(',')


def connect(path):
    if str(path).startswith(('postgres://', 'postgresql://')):
        import psycopg
        db = psycopg.connect(path)
    else:
        db = sqlite3.connect(path, isolation_level=None)
        db.execute('PRAGMA foreign_keys=ON')
    with closing(db.cursor()) as cur:
        for command in (ROOT / 'schema.sql').read_text().split(';'):
            if command.strip():
                if not isinstance(db, sqlite3.Connection):
                    command = command.replace('CREATE VIEW IF NOT EXISTS', 'CREATE OR REPLACE VIEW')
                cur.execute(command)
    db.commit()
    return db


def number(value, low, high, decimal=False, optional=False):
    if optional and not value:
        return None
    if not re.fullmatch(r'[0-9]+(?:\.[0-9])?' if decimal else r'[0-9]+', value):
        raise ValueError('invalid number')
    n = float(value) if decimal else int(value)
    if not low <= n <= high:
        raise ValueError(f'expected {low} to {high}')
    return n


def parse(stream):
    reader = csv.reader(stream, strict=True)
    if next(reader, None) != HEADER:
        raise ValueError('expected ' + ','.join(HEADER))
    weekly, lifts = {}, {}
    for line, row in enumerate(reader, 2):
        try:
            alias, week, lift, weight, reps, done, plan, sleep, energy = map(str.strip, row)
            if not re.fullmatch('[A-Za-z][A-Za-z0-9_]{0,23}', alias):
                raise ValueError('invalid alias')
            d = date.fromisoformat(week)
            if d.weekday() or d.isoformat() != week:
                raise ValueError('week must be a Monday in YYYY-MM-DD')
            key = alias.upper(), week
            values = (number(done, 0, 21), number(plan, 0, 21),
                      number(sleep, 0, 24, True, True), number(energy, 1, 5, optional=True))
            if weekly.setdefault(key, values) != values:
                raise ValueError(f'conflicting weekly data {weekly[key]} vs {values}')
            if not any((lift, weight, reps)):
                continue
            if not values[0] or not re.fullmatch('[A-Za-z][A-Za-z0-9 ]{0,30}', lift):
                raise ValueError('a lift requires a valid exercise and a completed session')
            lk = (*key, ' '.join(lift.lower().split()))
            pair = number(weight, 1, 2000, True), number(reps, 2, 10)
            if lifts.setdefault(lk, pair) != pair:
                raise ValueError(f'conflicting top sets {lifts[lk]} vs {pair}')
        except ValueError as exc:
            raise ValueError(f'line {line}: {exc}') from exc
    if not weekly:
        raise ValueError('empty import')
    return weekly, lifts


def ingest(db, stream, preview=False):
    weekly, lifts = parse(stream)
    local = isinstance(db, sqlite3.Connection)
    marker = '?' if local else '%s'
    counts = {}
    try:
        if local:
            db.execute('BEGIN IMMEDIATE')
        for alias in sorted({k[0] for k in weekly}):
            db.execute(f'INSERT INTO clients VALUES ({marker}) ON CONFLICT DO NOTHING', (alias,))
        for table, fields, columns, records in [
                ('checkins', 'done,planned,sleep,energy', ['alias','week'], weekly),
                ('lifts', 'weight,reps', ['alias','week','exercise'], lifts)]:
            added = 0
            for k, v in records.items():
                where = ' AND '.join(c+'='+marker for c in columns)
                prior = db.execute(f'SELECT {fields} FROM {table} WHERE {where}', k).fetchone()
                if prior:
                    if tuple(None if x is None else float(x) for x in prior) != v:
                        raise ValueError(f'{k}: stored {fields} {prior} conflicts with {v}')
                    continue
                params = ','.join([marker]*len(k+v))
                db.execute(f'INSERT INTO {table} VALUES ({params})', k+v)
                added += 1
            counts[table] = dict(new=added, unchanged=len(records)-added)
        if preview:
            db.rollback()
        else:
            db.commit()
        return counts
    except Exception:
        db.rollback()
        raise


def report(db, end):
    if end.weekday():
        raise ValueError('select a Monday')
    token = '?' if isinstance(db, sqlite3.Connection) else '%s'
    return db.execute(f'''SELECT alias, count(*), sum(CASE WHEN done>planned THEN planned ELSE done END),
        sum(planned), sum(CASE WHEN done>planned THEN done-planned ELSE 0 END)
        FROM checkins WHERE week BETWEEN {token} AND {token}
        GROUP BY alias ORDER BY alias''', ((end-timedelta(weeks=3)).isoformat(), end.isoformat())).fetchall()


if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('--db', default=os.getenv('PULSE_DB', 'pulse.sqlite'))
    p.add_argument('--csv', type=Path)
    p.add_argument('--preview', action='store_true')
    p.add_argument('--through', type=date.fromisoformat)
    args = p.parse_args()
    with closing(connect(args.db)) as db:
        if args.csv:
            with args.csv.open(encoding='utf-8-sig', newline='') as f:
                print('Preview' if args.preview else 'Saved', ingest(db, f, args.preview))
        for table in ('clients','checkins','lifts'):
            print(table, db.execute('SELECT count(*) FROM '+table).fetchone()[0])
        if args.through:
            for alias, weeks, kept, planned, extra in report(db, args.through):
                rate = f'{kept/planned:.0%}' if planned else 'no plan'
                print(f'{alias}: {weeks}/4 weeks reported, {kept}/{planned} planned sessions ({rate}), {extra} extra')
