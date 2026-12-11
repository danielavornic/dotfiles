"""Drop rows already in Actual; flag what needs a human decision.

usage: dedupe.py <work_dir>
Reads <work>/converted, writes <work>/new/<key>.json and <work>/review.txt.
A row counts as already present when Actual has the same imported_id, or an unmatched transaction
with the same sign within 4 days and the same amount (exact for base-currency accounts, within 4%
for converted ones, since manual entries used other rates).
review.txt lists, per account: rows on/before the last pre-existing Actual entry that did not match
(possible duplicates of manual/combined entries), and Actual entries in the period that matched
nothing (schedule-posted estimates, combined entries, or genuine extras).
"""
import json, sys
from datetime import date, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import CONFIG, account, cli

work = Path(sys.argv[1])
base = CONFIG['base_currency']
(work / 'new').mkdir(exist_ok=True)
payees = {p['id']: p['name'] for p in cli('--refresh', 'payees', 'list')}
D = date.fromisoformat
review = []
for f in sorted((work / 'converted').glob('*.json')):
    acct = account(f.stem)
    rows = json.loads(f.read_text())
    if not rows:
        continue
    start = (D(min(t['date'] for t in rows)) - timedelta(days=7)).isoformat()
    end = (D(max(t['date'] for t in rows)) + timedelta(days=7)).isoformat()
    existing = [t for t in cli('transactions', 'list', '--account', acct['id'], '--start', start, '--end', end) if not t.get('is_parent')]
    by_iid = {t['imported_id']: t['id'] for t in existing if t.get('imported_id')}
    used = {by_iid[t['imported_id']] for t in rows if t['imported_id'] in by_iid}
    new = []
    exact = acct['currency'] == base
    for t in rows:
        if t['imported_id'] in by_iid:
            continue
        best = None
        for o in existing:
            if o['id'] in used or (o['amount'] > 0) != (t['amount'] > 0):
                continue
            dd = abs((D(o['date']) - D(t['date'])).days)
            tol = 0 if exact else max(abs(t['amount']) * 0.04, 100)
            if dd <= 4 and abs(o['amount'] - t['amount']) <= tol and (best is None or dd < best[0]):
                best = (dd, o)
        if best:
            used.add(best[1]['id'])
        else:
            new.append(t)
    lo = min(t['date'] for t in rows)
    manual = [o for o in existing if o['date'] >= lo and not o.get('imported_id')]
    last_manual = max((o['date'] for o in manual), default=None)
    orphans = [o for o in existing if o['date'] >= lo and o['id'] not in used and o.get('imported_id') not in {t['imported_id'] for t in rows}]
    suspicious = [t for t in new if last_manual and t['date'] <= last_manual]
    (work / 'new' / f.name).write_text(json.dumps(new, ensure_ascii=False, indent=1))
    print(f"{f.stem:24} file {len(rows):4}  new {len(new):4}  already-in-actual {len(rows) - len(new):4}  review {len(suspicious) + len(orphans)}")
    if suspicious or orphans:
        review.append(f'== {f.stem} ({acct["name"]})')
        for o in orphans:
            review.append(f"  IN ACTUAL ONLY  {o['date']} {o['amount']/100:>10.2f} {payees.get(o.get('payee'), '?')} | {o.get('notes') or ''} | id={o['id']}{' schedule' if o.get('schedule') else ''}")
        for t in suspicious:
            review.append(f"  NEW, OVERLAPS MANUAL PERIOD  {t['date']} {t['amount']/100:>10.2f} {t['payee_name']} | {t.get('notes', '')} | imported_id={t['imported_id']}")
(work / 'review.txt').write_text('\n'.join(review) + '\n')
print(f"\nreview items written to {work / 'review.txt'}" if review else '\nnothing to review')
