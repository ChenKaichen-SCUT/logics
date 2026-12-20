"""Optional import from the reviewed archive, without executing its programs."""
import json
import sys
import zipfile
from pathlib import Path

root = Path(__file__).resolve().parent
archive = Path(sys.argv[1]) if len(sys.argv) > 1 else root.parent / 'g12-proof.zip'
with zipfile.ZipFile(archive) as f:
    lines = []
    for row in f.read('g12/repairs.jsonl').splitlines():
        item = json.loads(row)
        changes = ' '.join(''.join('0123456789ABC'[x] for x in (i, j, v, *(w or [])))
                           for i, j, v, w in item['edits'])
        lines.append(f"{item['m']}\t{item['code']}\t{changes}\n")
    (root/'cert12.tsv').write_text(''.join(sorted(lines)), encoding='ascii', newline='\n')
    for name in ['table16.tsv', 'fixed16.tsv']:
        (root/name).write_bytes(f.read('g12/'+name).replace(b'\r\n', b'\n'))
