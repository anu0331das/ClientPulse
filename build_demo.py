"""Build the offline presentation from synthetic fixtures only."""
import json
import subprocess
import sys
from pulse import ROOT

s=(ROOT/'dashboard.html').read_text()
start=s.index('const bench=')+len('const bench=')
end=s.index("$('results').innerHTML",start)
s=s[:start]+(ROOT/'simulation.json').read_text()+chr(10)+s[end:]
(ROOT/'dashboard.html').write_text(s)
data=subprocess.check_output([sys.executable,str(ROOT/'demo_features.py')],text=True)
assert len(json.loads(data))==96
s=s.replace('Client Pulse • Coach dashboard','Client Pulse | Strength analytics demo').replace('COACH DASHBOARD','COACH DASHBOARD · 12 WEEKS').replace('Synthetic demo','Synthetic demo')
s=s.replace('SQLite · synthetic sandbox','Synthetic demo')
s=s[:s.index('refresh().catch')] + """
for(const id of ['add','demo','blank','file'])if($(id))$(id).hidden=true
document.querySelector('details:last-of-type').hidden=true
data="""+data.strip()+"""
render('C01','squat')
</script></html>"""
s=s.replace('<label class=btn>Import','<label hidden class=btn>Import')
(ROOT/'docs/index.html').write_text(s)
