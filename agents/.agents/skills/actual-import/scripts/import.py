"""Import <work>/new/*.json into Actual. Dry run unless --apply.

usage: import.py <work_dir> [--apply] [--only key1,key2]
Rows may carry "category_name" (resolved to an id here) or "category" (id). "details" and other
helper fields are stripped. Actual's own rules (payee rename + category) run on import.
Also writes <work>/preview.tsv for the human to read.
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import account, cli

work = Path(sys.argv[1])
apply = '--apply' in sys.argv
only = sys.argv[sys.argv.index('--only') + 1].split(',') if '--only' in sys.argv else None
ALLOWED = {'date', 'amount', 'payee_name', 'notes', 'imported_id', 'cleared', 'category'}
cats = {c['name']: c['id'] for c in cli('categories', 'list')}
names = {v: k for k, v in cats.items()}
preview = ['account\tdate\tamount\tpayee\tcategory\tnotes']
for f in sorted((work / 'new').glob('*.json')):
    if only and f.stem not in only:
        continue
    rows = []
    for t in json.loads(f.read_text()):
        if t.get('category_name'):
            if t['category_name'] not in cats:
                raise SystemExit(f"Unknown category '{t['category_name']}' in {f.name}")
            t['category'] = cats[t['category_name']]
        rows.append({k: v for k, v in t.items() if k in ALLOWED and v not in (None, '')})
        preview.append('\t'.join([f.stem, t['date'], f"{t['amount']/100:.2f}", t['payee_name'], names.get(t.get('category'), ''), t.get('notes', '')]))
    if not rows:
        continue
    tmp = work / f'.import-{f.stem}.json'
    tmp.write_text(json.dumps(rows, ensure_ascii=False))
    res = cli('transactions', 'import', '--account', account(f.stem)['id'], '--file', str(tmp), *([] if apply else ['--dry-run']))
    tmp.unlink()
    print(f"{f.stem:24} {'IMPORTED' if apply else 'dry-run'}: added {len(res['added'])}, matched existing {len(res['updated'])}, errors {res['errors']}")
(work / 'preview.tsv').write_text('\n'.join(preview) + '\n')
print(f'preview: {work / "preview.tsv"}')
