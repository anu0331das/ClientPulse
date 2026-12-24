"""Weekly features as of each check-in. All windows include the cutoff."""
from datetime import date, timedelta
from statistics import correlation, mean, stdev, linear_regression

WEEK = timedelta(days=7)


def attendance(rows):
    planned = sum(r['planned'] for r in rows)
    return sum(min(r['done'], r['planned']) for r in rows)/planned if planned else None


def compute(records):
    weeks, sets = {}, {}
    for r in records:
        client, day, lift = r['id'], date.fromisoformat(r['week']), r['exercise']
        weeks[client, day] = r
        if lift:
            sets[client, lift, day] = r
    for (client, lift, day), r in sets.items():
        days = [day-WEEK*i for i in reversed(range(12))]
        history = [sets.get((client, lift, d)) for d in days]
        weekly = [weeks[client,d] for d in days[-4:] if (client,d) in weeks]
        recent = [v for v in history[-4:] if v]
        values = [v['weight']*(1+v['reps']/30) if v else None for v in history]
        f = dict(max_lb=values[-1], top_set_lb_reps=r['weight']*r['reps'],
                 sets_4w=len(recent), reported_4w=len(weekly), attendance_4w=attendance(weekly),
                 mean_lb_4w=None, sd_lb_4w=None, slope_lb_week=None, change_pct=None,
                 sleep_r=None, screen='Need six consecutive sets', block_pct=None)
        if values[-2] is not None:
            f['change_pct'] = 100*(values[-1]/values[-2]-1)
        if len(recent)==4:
            y = values[-4:]
            f.update(mean_lb_4w=mean(y), sd_lb_4w=stdev(y),
                     slope_lb_week=linear_regression(range(4), y).slope)
        pairs = [(v['sleep'],y) for v,y in zip(history,values) if v and v['sleep'] is not None]
        f['sleep_pairs'] = len(pairs)
        if len(pairs)>=6 and all(len(set(col))>1 for col in zip(*pairs)):
            f['sleep_r'] = correlation(*zip(*pairs))
        six = history[-6:]
        if all(six):
            if any(v['planned']==0 for v in six) or attendance(six)<.8:
                f['screen']='Check attendance or rest weeks'
            elif len({v['reps'] for v in six})>1:
                f['screen']='Rep counts differ'
            else:
                pct=100*(mean(values[-3:])/mean(values[-6:-3])-1)
                f['block_pct']=pct
                f['screen']='Possible plateau' if abs(pct)<2-1e-9 else ('Rising' if pct>0 else 'Declining')
        r['features']=f
    return records
