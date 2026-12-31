from pathlib import Path
import sys,json,sqlite3
import numpy as np,pandas as pd,pyreadstat
from fetch import name,cycles
nutrition='kcal protein carbs fat sugar fiber protein_kg protein_share kcal_kg'.split()
life='sleep seated vigorous moderate'.split()
basic=['bmi','age','female']
tape=basic+['height','weight','waist','arm','waist_height','arm_height']
sets={'BMI':['bmi'],'Basic':basic,'Scale':basic+['height','weight'],'Tape':tape,'Diet':tape+nutrition,'Full':tape+nutrition+life}
targets=['bodyfat','lean']
def load(root,c):
    fields={'DEMO':'RIDAGEYR RIAGENDR SDMVSTRA SDMVPSU','BMX':'BMXHT BMXWT BMXWAIST BMXARMC',
            'DXX':'DXAEXSTS DXDTOPF DXDTOLE','DR1TOT':'DR1DRSTZ WTDRD1 DR1TKCAL DR1TPROT DR1TCARB DR1TTFAT DR1TSUGR DR1TFIBE',
            'PAQ':'PAQ650 PAQ665 PAD680','SLQ':'SLD010H' if c in 'GH' else 'SLD012'}
    with sqlite3.connect(':memory:') as db:
        for t,cols in fields.items():
            df,_=pyreadstat.read_xport(str(root/(name(c,t)+'.xpt')),usecols=['SEQN']+cols.split())
            assert df.SEQN.is_unique and len(df.columns)==len(cols.split())+1
            df.to_sql(t,db,index=False)
        x=pd.read_sql_query(f"""
          SELECT SEQN, RIDAGEYR age, RIAGENDR-1 female, SDMVSTRA stratum, SDMVPSU psu,
          BMXHT height,BMXWT weight,BMXWAIST waist,BMXARMC arm,
          DXDTOPF bodyfat, DXDTOLE/1000.0 lean, WTDRD1 survey_weight,
          DR1DRSTZ reliable,DR1TKCAL kcal, DR1TPROT protein,DR1TCARB carbs,DR1TTFAT fat,
          DR1TSUGR sugar,DR1TFIBE fiber, {fields['SLQ']} sleep, PAD680 seated,
          CASE WHEN PAQ650 IN (1,2) THEN 2-PAQ650 END vigorous,
          CASE WHEN PAQ665 IN (1,2) THEN 2-PAQ665 END moderate, DXAEXSTS status
          FROM DEMO LEFT JOIN BMX USING(SEQN) LEFT JOIN DXX USING(SEQN)
          LEFT JOIN DR1TOT USING(SEQN) LEFT JOIN PAQ USING(SEQN) LEFT JOIN SLQ USING(SEQN)
          WHERE RIDAGEYR BETWEEN 18 AND 59 ORDER BY SEQN""",db)
    count={'adults':len(x)}
    x=x[(x.status==1)&x.bodyfat.between(0,100)&(x.lean>0)].copy()
    count['scans']=len(x)
    x=x[x[['height','weight','arm','waist']].gt(0).all(axis=1)].copy()
    count['tape']=len(x)
    x=x[(x.reliable==1)&(x.survey_weight>0)&(x.kcal>0)].dropna(subset=nutrition[:6]).copy()
    count['diet']=len(x)
    x=x[x.sleep.between(1,24)&x.seated.between(0,1440)].dropna(subset=life).copy()
    count['full']=len(x)
    x['cycle']=c
    x['bmi']=x.weight/(x.height/100)**2
    x['waist_height']=x.waist/x.height
    x['arm_height']=x.arm/x.height
    x['protein_kg']=x.protein/x.weight
    x['kcal_kg']=x.kcal/x.weight
    x['protein_share']=4*x.protein/x.kcal
    return x,count
def build(root):
    frames=[];audit={}
    for c in cycles:
        x,audit[c]=load(Path(root),c)
        frames.append(x)
    d=pd.concat(frames,ignore_index=True)
    assert d.SEQN.is_unique and np.isfinite(d[sets['Full']+targets]).all().all()
    print(audit,len(d),flush=True)
    Path('audit.json').write_text(json.dumps(audit,indent=2))
    return d
if __name__=='__main__':build(sys.argv[1])
