"""Link own-account transfer pairs that were imported as two separate transactions.

usage: link.py <work_dir> <start YYYY-MM-DD> <end YYYY-MM-DD> [--apply]
Reads <work>/pairs.json: [{"send": "<id or 8-char prefix>", "recv": "<id or prefix>"}, ...]
  send = the outflow (amount < 0), recv = the inflow in the other account.
For each pair: set send's payee to recv account's transfer payee (Actual creates the linked inflow),
copy recv's notes onto it, delete the old recv row. If the two base-currency amounts differ
(cross-currency exchange), add an "FX spread" row on the receiving account so its balance is unchanged.
On-budget -> off-budget transfers get the configured savings category on the on-budget side.
One-sided transfers (e.g. to an investment account with no statement): use "recv_account": "<account id>"
instead of "recv", plus optional "category_name".
"""
import json, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import CONFIG, cli

work, start, end = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
apply = '--apply' in sys.argv
accts = {a['id']: a for a in cli('--refresh', 'accounts', 'list')}
tpayee = {p['transfer_acct']: p['id'] for p in cli('payees', 'list') if p.get('transfer_acct')}
cats = {c['name']: c['id'] for c in cli('categories', 'list')}
txs = [t for a in accts for t in cli('transactions', 'list', '--account', a, '--start', start, '--end', end)]


def find(ref):
    hits = [t for t in txs if t['id'].startswith(ref)]
    if len(hits) != 1:
        raise SystemExit(f'{ref}: {len(hits)} matches')
    return hits[0]


for p in json.loads((work / 'pairs.json').read_text()):
    s = find(p['send'])
    off = lambda a: accts[a]['offbudget']
    if 'recv_account' in p:
        ra = p['recv_account']
        upd = {'payee': tpayee[ra]}
        if p.get('category_name'):
            upd['category'] = cats[p['category_name']]
        print(f"{s['date']} {accts[s['account']]['name']} {s['amount']/100} -> {accts[ra]['name']} (one-sided)")
        if apply:
            cli('transactions', 'update', s['id'], data=upd)
        continue
    r = find(p['recv'])
    assert s['amount'] < 0 < r['amount'] and s['account'] != r['account'] and not s['transfer_id'] and not r['transfer_id'], p
    diff = r['amount'] + s['amount']
    print(f"{s['date']} {accts[s['account']]['name']} {s['amount']/100} -> {accts[r['account']]['name']} {r['amount']/100}  spread {diff/100}")
    if not apply:
        continue
    upd = {'payee': tpayee[r['account']]}
    if off(r['account']) and not off(s['account']):
        upd['category'] = cats[CONFIG['offbudget_transfer_category']]
    cli('transactions', 'update', s['id'], data=upd)
    linked = [t for t in cli('--refresh', 'transactions', 'list', '--account', r['account'], '--start', s['date'], '--end', s['date']) if t.get('transfer_id') == s['id']]
    assert len(linked) == 1, linked
    fix = {'notes': r.get('notes'), 'cleared': True}
    if off(s['account']) and not off(r['account']):
        fix['category'] = cats[CONFIG['offbudget_transfer_category']]
    cli('transactions', 'update', linked[0]['id'], data=fix)
    cli('transactions', 'delete', r['id'])
    if diff:
        cli('transactions', 'add', '--account', r['account'], data=[{'date': r['date'], 'amount': diff, 'payee_name': 'FX spread',
            'category': cats[CONFIG['fx_spread_category']], 'notes': f"exchange spread vs BNM, transfer {s['date']}", 'cleared': True}])
