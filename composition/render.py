from pathlib import Path
import json
data={k:json.loads(Path(k+'.json').read_text()) for k in ['audit','results','export']}
page=Path('template.html').read_text().replace('/*DATA*/',json.dumps(data,separators=(',',':'),allow_nan=False))
Path('../docs/index.html').write_text(page)
