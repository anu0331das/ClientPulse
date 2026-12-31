"""Bundle the preselected tape estimators for offline, client-side inference."""
from study import *
from cohort import tape
def export(root):
    data=build(root)
    results=json.loads(Path('results.json').read_text())
    train=data[data.cycle!='J']
    test=data[data.cycle=='J']
    out=dict(bounds={k:[float(v.min()),float(v.max())] for k,v in train[tape].items()},features=tape)
    for t in targets:
        choice=results[t]['stats']['Tape']['selected']
        print(t,choice)
        pipe=make_pipeline(StandardScaler(),models()[choice]).fit(train[tape],train[t])
        pred=pipe.predict(test[tape])
        err=abs(pred-test[t])
        assert abs(err.mean()-results[t]['stats']['Tape']['models'][choice]['mae'])<1e-4
        model=dict(mean=pipe[0].mean_.tolist(),scale=pipe[0].scale_.tolist(),p90=float(err.quantile(.9)))
        if choice=='XGBoost':
            tree=pipe[-1].get_booster()
            model['base']=float(json.loads(tree.save_config())['learner']['learner_model_param']['base_score'].strip('[]'))
            def pack(n):
                if 'leaf' in n:return n['leaf']
                kids={c['nodeid']:c for c in n['children']}
                return [int(n['split'][1:]),n['split_condition'],pack(kids[n['yes']]),pack(kids[n['no']])]
            model['trees']=[pack(json.loads(s)) for s in tree.get_dump(dump_format='json')]
        else:
            model.update(base=float(pipe[-1].intercept_),coef=pipe[-1].coef_.tolist())
        out[t]=model
    Path('export.json').write_text(json.dumps(out,separators=(',',':')))
if __name__=='__main__':export(sys.argv[1])
