"""Generate a synthetic example for the UI test without touching the sandbox."""
import json
from contextlib import closing
from features import compute
from server import QUERY
from pulse import ROOT, HEADER, connect, ingest

with closing(connect(':memory:')) as db:
    with (ROOT/'demo.csv').open() as f:
        ingest(db, f)
    print(json.dumps(compute([dict(zip(HEADER,r)) for r in db.execute(QUERY)])))
