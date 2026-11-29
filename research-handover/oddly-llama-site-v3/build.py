from pathlib import Path
import json
p=Path(__file__).resolve().parent
d=json.loads((p/'data.json').read_text())
assert d['updated'] and d['stage'] and d['models'] and d['milestones']
for m in d['models']:
 assert m['runs'] and all(r['pp']>0 and r['tg']>0 for r in m['runs'])
(p/'data.js').write_text('window.ODDLY_DATA = '+json.dumps(d,ensure_ascii=True)+';\n')
print('Shared snapshot rebuilt for all five pages.')
