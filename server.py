"""Single-user synthetic sandbox. Run with python3 server.py."""
import csv
import io
import json
import os
import sqlite3
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from features import compute
from pulse import ROOT, HEADER, connect, ingest

DB = os.environ.get("PULSE_LOCAL_DB", str(ROOT / "sandbox.sqlite"))
LIMIT = 1024 * 1024
QUERY = """SELECT c.alias,c.week,l.exercise,l.weight,l.reps,c.done,c.planned,c.sleep,c.energy
FROM checkins c LEFT JOIN lifts l USING(alias,week) ORDER BY c.alias,c.week,l.exercise"""


def dispatch(method, path, body=b''):
    if method == 'GET' and path == '/':
        return 200, 'text/html', (ROOT/'dashboard.html').read_bytes()
    try:
        with closing(connect(DB)) as db:
            if method == 'POST' and path in ('/api/checkins', '/api/import', '/api/demo'):
                if len(body) > LIMIT:
                    raise ValueError("File exceeds 1 MiB")
                if path == '/api/demo':
                    text = (ROOT/'demo.csv').read_text()
                elif path == '/api/import':
                    text = body.decode('utf-8-sig')
                else:
                    record = json.loads(body)
                    if not isinstance(record, dict) or set(record) != set(HEADER):
                        raise ValueError('Expected all nine check-in fields')
                    stream = io.StringIO()
                    writer = csv.DictWriter(stream, fieldnames=HEADER)
                    writer.writeheader()
                    writer.writerow(record)
                    text = stream.getvalue()
                result = ingest(db, io.StringIO(text))
            elif method == 'GET' and path == '/api/checkins':
                result = compute([dict(zip(HEADER,r)) for r in db.execute(QUERY)])
            else:
                return 404, 'application/json', b'{"error":"Unknown endpoint"}'
        return 200, 'application/json', json.dumps(result).encode()
    except (ValueError, csv.Error) as exc:
        return 422, 'application/json', json.dumps(dict(error=str(exc))).encode()
    except sqlite3.Error:
        return 503, 'application/json', b'{"error":"Database unavailable"}'


class Handler(BaseHTTPRequestHandler):
    def respond(self):
        host = self.headers.get('Host','')
        if host not in (f'127.0.0.1:{self.server.server_port}', f'localhost:{self.server.server_port}'):
            return self.send_error(403)
        body = b''
        if self.command == 'POST':
            if self.headers.get('X-Pulse') != '1' or self.headers.get('Origin', 'http://'+host) != 'http://'+host:
                return self.send_error(403)
            size = self.headers.get('Content-Length','0')
            if not size.isdecimal() or len(size)>8 or int(size)>LIMIT:
                return self.send_error(413)
            body = self.rfile.read(int(size))
        status, mime, data = dispatch(self.command, self.path, body)
        self.send_response(status)
        self.send_header('Content-Type', mime+'; charset=utf-8')
        self.send_header('Cache-Control','no-store')
        self.send_header('X-Frame-Options','DENY')
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = respond


if __name__ == '__main__':
    with ThreadingHTTPServer(('127.0.0.1', 8765), Handler) as http:
        print('Open http://127.0.0.1:8765', flush=True)
        http.serve_forever()
