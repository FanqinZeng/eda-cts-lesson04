from pathlib import Path
import hashlib,json
root=Path(__file__).resolve().parents[1]
proof=json.loads((root/'docs/skill-transfer.json').read_text())
assert proof['version']=='2.1.0'
for rel,digest in proof['sha256'].items():
    assert hashlib.sha256((root/proof['snapshot']/rel).read_bytes()).hexdigest()==digest,rel
print('PASS: frozen eda-lesson-studio v2.1.0 snapshot and all five source hashes')
