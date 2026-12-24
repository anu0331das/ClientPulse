"""Walk forward through the synthetic dashboard records."""
import csv
import json
from collections import defaultdict
from datetime import date
from statistics import mean
from forecast import estimates
from pulse import ROOT
from features import WEEK


def backtest(rows):
    history=defaultdict(list)
    previous={}
    for row in sorted(rows,key=lambda r:r['week']):
        key=row['id'],row['exercise']
        if not row['exercise']:
            continue
        day=date.fromisoformat(row['week'])
        if key in previous and day-previous[key]!=WEEK:
            history[key].clear()
        previous[key]=day
        strength=float(row['weight'])*(1+int(row['reps'])/30)
        if len(history[key])>=6:
            yield dict(id=key[0],exercise=key[1],week=row['week'],actual_lb=strength,
                       **estimates(history[key]))
        history[key].append(strength)


if __name__=='__main__':
    with (ROOT/'demo.csv').open() as fp:
        rows=list(backtest(csv.DictReader(fp)))
    scores={}
    for name in estimates([0]*6):
        errors=[abs(row[name]-row['actual_lb']) for row in rows]
        scores[name]=dict(mae=mean(errors),rmse=mean(e*e for e in errors)**.5)
    with (ROOT/'predictions.csv').open('w',newline='') as fp:
        writer=csv.DictWriter(fp,fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)
    (ROOT/'simulation.json').write_text(json.dumps(dict(test=scores,test_n=len(rows)),indent=2))
