"""Cross-check offline inference on every holdout observation without saving records."""
import subprocess
from study import *
from cohort import tape
data=build(sys.argv[1])
train=data[data.cycle!='J']
test=data[data.cycle=='J']
rows=[dict(x=x) for x in test[tape].to_numpy().tolist()]
for t in targets:
    pipe=make_pipeline(StandardScaler(),models()['XGBoost']).fit(train[tape],train[t])
    for row,p in zip(rows,pipe.predict(test[tape])):
        row[t]=float(p)
subprocess.run(['node','check.cjs','parity'],input=json.dumps(rows),text=True,check=True)
