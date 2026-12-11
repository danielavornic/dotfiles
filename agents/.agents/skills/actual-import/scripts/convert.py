"""Convert parsed account-currency amounts to the budget base currency (BNM daily rate).

usage: convert.py <work_dir>
Reads <work>/parsed, writes <work>/converted. Accounts already in base currency pass through.
Notes on converted rows: "<amount> <CCY> @ <rate>", keeping short original-currency or interest labels.
"""
import json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import CONFIG, account, rate

work = Path(sys.argv[1])
base = CONFIG['base_currency']
(work / 'converted').mkdir(exist_ok=True)
for f in sorted((work / 'parsed').glob('*.json')):
    ccy = account(f.stem)['currency']
    txs = json.loads(f.read_text())
    if ccy != base:
        for t in txs:
            r = rate(work, t['date'], ccy, base)
            orig = t['amount']
            t['amount'] = round(orig * r)
            keep = t.get('notes', '')
            keep = keep if keep.startswith('Interest') or re.fullmatch(r'-?[\d.]+ [A-Z]{3}|fee [\d.]+', keep) else ''
            t['notes'] = f'{orig / 100:.2f} {ccy} @ {r:.4f}' + (f' | {keep}' if keep else '')
    (work / 'converted' / f.name).write_text(json.dumps(txs, ensure_ascii=False, indent=1))
    print(f"{f.stem:24} {ccy}->{base}  {len(txs):4} tx  net {sum(t['amount'] for t in txs) / 100:>12.2f} {base}")
