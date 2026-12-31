import sys,json
from pathlib import Path
import numpy as np
from sklearn.linear_model import LinearRegression,Ridge,Lasso
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import r2_score
from xgboost import XGBRegressor,DMatrix
from threadpoolctl import threadpool_limits
from cohort import build,sets,targets

def models():
    return {'OLS':LinearRegression(),'Ridge':Ridge(alpha=10),'Lasso':Lasso(alpha=0.01,max_iter=30000),
      'Forest':RandomForestRegressor(n_estimators=80,min_samples_leaf=8,max_features=0.8,n_jobs=3,random_state=47),
      'XGBoost':XGBRegressor(n_estimators=180,max_depth=4,learning_rate=.06,random_state=47,n_jobs=3)}
def fit(x,y):
    return {k:make_pipeline(StandardScaler(),v).fit(x,y) for k,v in models().items()}
def metrics(actual,pred):
    residual=pred-actual
    return dict(mae=float(abs(residual).mean()),rmse=float(np.sqrt(np.mean(residual**2))),r2=float(r2_score(actual,pred)),bias=float(residual.mean()))
def paired(test,diff):
    # Paired bootstrap over participants, descriptive for the held-out sample.
    rng=np.random.default_rng(40)
    means=[diff[rng.integers(0,len(test),(100,len(test)))].mean(axis=1) for _ in range(20)]
    return [float(diff.mean()),*np.quantile(np.concatenate(means),[.025,.975]).tolist()]
def survey(test,diff):
    # Ratio estimate with within-stratum PSU Taylor linearization, not adjusted for scan nonresponse.
    w=test.survey_weight
    est=float(np.average(diff,weights=w))
    z=(w*(diff-est)/w.sum()).groupby([test.stratum,test.psu]).sum()
    g=z.groupby(level=0)
    assert g.size().min()>=2
    se=np.sqrt((g.size()*g.var()).sum())
    return [est,float(se)]
def analyze(d,t):
    train=d[d.cycle!='J']; test=d[d.cycle=='J']
    y=test[t].to_numpy()
    stats={};errors={};groups={};effects={}
    for key,cols in sets.items():
        cv={m:[] for m in models()}
        for c in 'GHI':
            tr=train[train.cycle!=c];v=train[train.cycle==c]
            for name,m in fit(tr[cols],tr[t]).items():
                cv[name].append(float(abs(v[t]-m.predict(v[cols])).mean()))
        selected=min(cv,key=lambda name:np.mean(cv[name]))
        candidates=fit(train[cols],train[t])
        records={}
        for name,m in candidates.items():
            p=m.predict(test[cols])
            records[name]=dict(cv=float(np.mean(cv[name])),folds=cv[name],**metrics(y,p))
            if name==selected:
                errors[key]=abs(p-y)
                if key=='Tape':
                    for label,mask in {'Men':test.female==0,'Women':test.female==1,'18–29':test.age<30,'30–44':test.age.between(30,44),'45–59':test.age>=45}.items():
                        groups[label]=dict(n=int(mask.sum()),**metrics(y[mask],p[mask]))
            if key in ['Tape','Full'] and name=='XGBoost':
                features=m[0].transform(test[cols])
                values=m[1].get_booster().predict(DMatrix(features),pred_contribs=True)
                assert np.allclose(values.sum(axis=1),p,atol=1e-3)
                effects[key]=dict(zip(cols,abs(values[:,:-1]).mean(axis=0).astype(float).tolist()))
        stats[key]=dict(selected=selected,models=records)
        print(t,key,selected,records[selected]['mae'],flush=True)
    contrasts={}
    for a,b in [('BMI','Basic'),('Basic','Tape'),('Scale','Tape'),('BMI','Tape'),('Tape','Diet'),('Diet','Full'),('Tape','Full')]:
        diff=errors[a]-errors[b]
        contrasts[a+'-'+b]=dict(sample=paired(test,diff),weighted=survey(test,diff))
    return dict(stats=stats,contrasts=contrasts,groups=groups,shap=effects)
if __name__=='__main__':
    data=build(sys.argv[1])
    with threadpool_limits(1,user_api='blas'):
        results={t:analyze(data,t) for t in targets}
    Path('results.json').write_text(json.dumps(results,indent=2,allow_nan=False))
