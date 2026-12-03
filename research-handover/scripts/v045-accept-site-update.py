#!/usr/bin/env python3
"""Record the owner's acceptance of Inkling v0.4.5 in the research site data.json. Safe to rerun."""
import json
import sys
from pathlib import Path

p = Path(sys.argv[1]) / 'data.json'
d = json.loads(p.read_text())
for ms in d['milestones']:
    if ms['version'] == 'v0.4.5':
        ms.update(text='Accepted by the owner on 3 December 2026. All precisions pass the CPU-reference accuracy limits; TG256 +25.6%. Not yet run as a chat server. Phase 1 closed.',
                  status='Complete')
for e in d['devlog']:
    if e['id'] == 'v0-4-5-open-items':
        e['status'] = 'Measured; accepted by the owner'
        e['next'] = 'Accepted 3 December 2026. Phase 2 starts with v0.5.1 Gemma-4-12B-it-qat. The release command was not run as a chat server before acceptance.'
        for r in e['roadmap']:
            if r['version'] == 'v0.4.5':
                r['status'] = 'Complete'
            if r['version'] == 'v0.5.1':
                r['status'] = 'Planned'
        e['roadmap_note'] = 'Dated 3 December 2026, evening AWST. Inkling v0.4.5 accepted; Phase 1 closed; v0.5.1 next.'
d['stage'] = ('Phase 1 complete: the owner accepted the Inkling v0.4.5 release on 3 December 2026. Release profile: attention on the GPU, '
              'PP512 140, TG128 16.2 and TG256 16.1 tokens/s at short context, 64k context fits, one-hour soak clean. '
              'Next: v0.5.1 Gemma-4-12B-it-qat.')
p.write_text(json.dumps(d, indent=2, ensure_ascii=False) + '\n')
print('ok')
