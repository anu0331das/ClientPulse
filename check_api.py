import asyncio, json, tempfile
from unittest.mock import patch
from api import app
from pulse import HEADER


async def request(path, payload=None, expected=200):
    messages=[]
    async def send(event):
        messages.append(event)
    async def receive():
        return dict(type="http.request", body=payload or b'', more_body=False)
    await app(dict(type='http', method='GET' if payload is None else 'POST',
                   scheme='http',path=path,query_string=b'',headers=[(b'host',b'localhost'),(b'x-pulse',b'1')]),
              receive,send)
    assert messages[0]['status']==expected, messages
    return messages[1]['body']


async def run():
    assert b'Client Pulse' in await request('/')
    path='/api/checkins'
    assert json.loads(await request(path))==[]
    await request('/api/demo',b'')
    assert len(json.loads(await request(path)))==96
    def row(done):
        return json.dumps(dict(zip(HEADER,['C01','2026-12-28','','','',done,3,7,4]))).encode()
    await request(path,row(0))
    await request(path,row(0))
    await request(path,row(1),422)
    await request('/api/import',b'invalid',422)
    records=json.loads(await request(path))
    assert len(records)==97 and any(r['done']==0 and r['exercise'] is None for r in records)
    athlete = dict(zip(HEADER,['C05','2026-12-28','Squat',165,5,2,3,7,4]))
    await request(path,json.dumps(athlete).encode())
    athlete['exercise']='Bench'
    await request(path,json.dumps(athlete).encode())
    loads=json.loads(await request(path))
    assert len([r for r in loads if r['id']=='C05'])==2
    import sqlite3, server
    from contextlib import closing
    with closing(sqlite3.connect(server.DB)) as conn:
        assert conn.execute("SELECT count(*) FROM checkins WHERE alias='C05'").fetchone()==(1,)
    print('FastAPI checks passed')


if __name__=='__main__':
    with tempfile.TemporaryDirectory() as tmp, patch('server.DB',tmp+'/test.sqlite'):
        asyncio.run(run())
