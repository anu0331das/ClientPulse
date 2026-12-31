from pathlib import Path
import hashlib, json,sys,subprocess,time
from concurrent.futures import ThreadPoolExecutor
cycles={'G':2011,'H':2013,'I':2015,'J':2017}
tables='DEMO BMX DXX DR1TOT PAQ SLQ'.split()
def name(c,t):return 'P_'+t if c=='P' else t+'_'+c
def url(c,t):return f'https://wwwn.cdc.gov/Nchs/Data/Nhanes/Public/{cycles[c]}/DataFiles/{name(c,t)}.xpt'
def fetch(pair):
    c,t=pair
    dest=root/(name(c,t)+'.xpt')
    if not dest.exists() or not dest.read_bytes().startswith(b'HEADER RECORD'):
        subprocess.run(['curl','-fsSL','--max-time','65','--retry','2',url(c,t),'-o',str(dest)])
    data=dest.read_bytes() if dest.exists() else b''
    ok=data.startswith(b'HEADER RECORD')
    print(dest.name,len(data),ok,flush=True)
    return dict(url=url(c,t),sha256=hashlib.sha256(data).hexdigest() if ok else None)
if __name__=='__main__':
    root=Path(sys.argv[1]);root.mkdir(exist_ok=True,parents=True)
    with ThreadPoolExecutor(5) as pool:
        files=list(pool.map(fetch,[(c,t) for c in cycles for t in tables]))
    Path('sources.json').write_text(json.dumps(files,indent=2))
