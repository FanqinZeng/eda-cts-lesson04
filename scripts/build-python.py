"""Build runnable workspace samples solely from this checkout."""
import json
from pathlib import Path
root=Path(__file__).resolve().parents[1]
downloads=root/'site/downloads'
reference=(downloads/'reference.py').read_text()
cases=json.loads((downloads/'examples.json').read_text())
def program(key):
    return reference+'\n\ncase = '+repr(cases[key])+'''\nanswer = solve(case)
for name, path in answer['paths'].items():
    print(name, path['length'], path['arrival'])
print('skew =', answer['skew'])
'''
samples={'reference':program('regular'),'asymmetric':program('teacher'),'exercise':(downloads/'exercise.py').read_text()}
(root/'site/python/examples.mjs').write_text('export const EXAMPLES = '+json.dumps(samples,ensure_ascii=False,indent=2)+';\nexport const RUN_TIMEOUT_MS = 5000, LIVE_DEBOUNCE_MS = 700, MAX_OUTPUT_CHARS = 64000;\n')
