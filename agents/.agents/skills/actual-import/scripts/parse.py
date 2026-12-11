"""Parse bank statements into per-account JSON in each account's own currency.

usage: parse.py <work_dir> [statements_dir]
File stem (lowercased, spaces -> '-') picks the parser and account key:
  maib-*.pdf  MAIB "Extras de cont" PDF       -> key = stem
  bt-*.pdf    Banca Transilvania extras PDF   -> key = stem
  vb-*.xls    Victoriabank HTML-as-xls export -> key = stem (suffix = currency)
  revolut*.csv Revolut CSV                    -> key = revolut-<product>-<ccy>
Writes <work>/parsed/<key>.json and prints a self-check per file.
"""
import collections, csv, hashlib, html.parser, json, re, subprocess, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from common import CONFIG, cents

NUM = r'-?\d{1,3}(?:[ ,]\d{3})*\.\d{2}'


def finalize(prefix, txs):
    seen = collections.Counter()
    for t in txs:
        key = f"{t['date']}|{t['amount']}|{t.get('payee_name', '')}"
        seen[key] += 1
        t['imported_id'] = f"{prefix}-" + hashlib.sha1(f"{key}|{seen[key]}".encode()).hexdigest()[:12]
    return txs


def pdftext(p):
    return subprocess.run(['pdftotext', '-layout', str(p), '-'], capture_output=True, text=True, check=True).stdout


def clean(s):
    return re.sub(r'^PayU\*', '', re.sub(r'\s+', ' ', s).strip())


def parse_maib(path, key):
    txt = pdftext(path)
    opening = re.search(r'Sold ini\S+:\s+(' + NUM + r')', txt)
    final = re.search(r'Sold final:\s+(' + NUM + r')', txt)
    row = re.compile(r'^\s*(\d{4}-\d{2}-\d{2})\s+(?:(\d{4}-\d{2}-\d{2})\s+)?(.+?)\s{2,}(' + NUM + r') ([A-Z]{3})\s+(' + NUM + r')')
    pending, txs, last = False, [], None
    for line in txt.splitlines():
        if 'Tranzac' in line and 'procesare' in line:
            pending = True
            continue
        m = row.match(line)
        if m:
            d, _, desc, orig, ccy, acc = m.groups()
            t = {'date': d, 'amount': cents(acc) * (-1 if orig.startswith('-') else 1), 'payee_name': desc.strip(),
                 'notes': '' if ccy == 'MDL' else f'{orig.replace(" ", "")} {ccy}', 'cleared': not pending}
            txs.append(t)
            last = t
            continue
        s = line.strip()
        if last and s and re.match(r'^\s{20,}\S', line) and len(s) < 30 and not re.search(r'din \d|Sf.r|tranzac|ie.iri|sold', s):
            last['payee_name'] += ' ' + s
        else:
            last = None
    pend = [t for t in txs if not t['cleared']]
    drop = set()
    for i, a in enumerate(pend):
        for j, b in enumerate(pend):
            if i < j and not {i, j} & drop and a['amount'] == -b['amount'] and a['payee_name'] == b['payee_name']:
                drop |= {i, j}
    cleared = [t for t in txs if t['cleared']]
    keep = cleared + [t for k, t in enumerate(pend) if k not in drop]
    for t in keep:
        t['payee_name'] = clean(t['payee_name'])
    ok = cents(opening.group(1)) + sum(t['amount'] for t in cleared) == cents(final.group(1)) if opening and final else False
    return finalize(key, keep), f"opening {opening and opening.group(1)} + tx = final {final and final.group(1)}: {'OK' if ok else 'MISMATCH'}; pending kept {len(keep) - len(cleared)}"


def bt_payee(kind, details):
    d = ' '.join(details)
    m = re.search(r'TID[: ]?\S+ (.+?) (?:RO|[A-Z]{2}) \d{8}', d) or re.search(r'TID[: ]?\S+ (.+?) RRN', d)
    if m:
        return clean(m.group(1))
    if details:
        parts = [p.strip() for p in details[0].split(';') if p.strip()]
        parts = [p for p in parts if not re.fullmatch(r'[\d\s]+', p) and not re.match(r'^[A-Z]{2}\d{2}[A-Z]{4}', p) and 'VORNIC DANIELA' not in p and not p.startswith('Cont ')]
        if parts:
            return parts[1] if len(parts) > 1 else parts[0]
    return kind


def parse_bt(path, key):
    txs, cur, date, split, tot_d, tot_c = [], None, None, 112, 0, 0
    for line in pdftext(path).splitlines():
        if line.startswith('Data') and 'Debit' in line and 'Credit' in line:
            split = (line.index('Debit') + 5 + line.index('Credit') + 6) // 2
            continue
        m = re.match(r'^\s(\d{2})/(\d{2})/(\d{4})\s+(.*)$', line)
        body = line
        if m:
            date = f'{m.group(3)}-{m.group(2)}-{m.group(1)}'
            body = ' ' * 17 + m.group(4)
        s = body.strip()
        if s.startswith('RULAJ ZI'):
            nums = re.findall(NUM, s)
            tot_d += cents(nums[0]); tot_c += cents(nums[1])
            cur = None
            continue
        if re.match(r'^(SOLD|RULAJ|TOTAL|din care|Fonduri|Credit neutilizat)', s):
            cur = None
            continue
        if re.search(r'bancatransilvania|C\.U\.I\.|Capitalul social', body):
            continue
        am = re.search(r'(' + NUM + r')\s*$', body)
        if am and re.match(r'^\s{15,19}\S', body) and body[:am.start()].strip() and 'ECHIVALENT' not in body and 'valoare tranzactie' not in body:
            cur = {'date': date, 'amount': (-1 if am.end() <= split else 1) * cents(am.group(1)), 'kind': body[:am.start()].strip(), 'details': []}
            txs.append(cur)
            continue
        if cur and re.match(r'^\s{15,19}\S', body):
            if s.startswith('REF:'):
                cur = None
            else:
                cur['details'].append(s)
    txt = pdftext(path)
    held_block = txt.split('aveti urmatoarele sume blocate:')[-1] if 'sume blocate' in txt else ''
    held_block = held_block.split('TOTAL DISPONIBIL')[0]
    held = []
    for m in re.finditer(r'-\s*(' + NUM + r') RON aferenta tranzactiei\s+E?POS (\d{2})/(\d{2})/(\d{4})(.*?)valoare', held_block, re.S):
        amt, dd, mm, yy, rest = m.groups()
        pm = re.search(r'TID:?\s*\S+\s+(.+?)\s+(?:[A-Z]{2}\s+)?\d{8}', ' '.join(rest.split()))
        held.append({'date': f'{yy}-{mm}-{dd}', 'amount': -cents(amt), 'payee_name': clean(pm.group(1)) if pm else 'BT pending',
                     'notes': '', 'cleared': False, 'details': 'held (sume blocate) ' + ' '.join(rest.split())})
    out = []
    for t in txs:
        pm = re.search(r'POS (\d{2})/(\d{2})/(\d{4})', ' '.join(t['details']))
        out.append({'date': f'{pm.group(3)}-{pm.group(2)}-{pm.group(1)}' if pm else t['date'], 'amount': t['amount'],
                    'payee_name': bt_payee(t['kind'], t['details']), 'notes': '', 'cleared': True,
                    'details': ' '.join([t['kind']] + t['details'])[:250]})
    sd = -sum(t['amount'] for t in out if t['amount'] < 0)
    sc = sum(t['amount'] for t in out if t['amount'] > 0)
    ok = sd == tot_d and sc == tot_c
    return finalize(key, out + held), f"debits {sd/100} vs {tot_d/100}, credits {sc/100} vs {tot_c/100}: {'OK' if ok else 'MISMATCH'}; held (uncleared) {len(held)}"


class Table(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(); self.rows = []; self.row = None; self.cell = None
    def handle_starttag(self, tag, attrs):
        if tag == 'tr': self.row = []
        elif tag in ('td', 'th'): self.cell = ''
    def handle_endtag(self, tag):
        if tag in ('td', 'th') and self.row is not None and self.cell is not None:
            self.row.append(' '.join(self.cell.split())); self.cell = None
        elif tag == 'tr' and self.row is not None:
            r = [c for c in self.row if c]
            if r: self.rows.append(r)
            self.row = None
    def handle_data(self, data):
        if self.cell is not None: self.cell += data


def parse_vb(path, key):
    ccy = key.rsplit('-', 1)[-1].upper()
    p = Table(); p.feed(path.read_text(encoding='cp1252'))
    rows, i, out, in_ccy, begin, end = p.rows, 0, [], None, None, None
    dre = re.compile(r'^\d{2}/\d{2}/\d{2}$')
    while i < len(rows):
        r = rows[i]
        if len(r) == 2 and re.fullmatch(r'[A-Z]{3}', r[0]):
            in_ccy = r[0]
            if in_ccy == ccy: begin = r[1]
        if r[0].startswith(f'TOTAL this Currency ({ccy})') and i + 1 < len(rows):
            end = rows[i + 1][-1]
        if dre.match(r[0]) and len(r) == 2 and dre.match(r[1]) and i + 1 < len(rows):
            r = [r[0], *rows[i + 1][:3], r[1], *rows[i + 1][3:]]
            i += 1
        if dre.match(r[0]) and len(r) == 7 and in_ccy == ccy:
            d, details, oamt, occy, _, _, acc = r
            dd, mm, yy = d.split('/')
            out.append({'date': f'20{yy}-{mm}-{dd}', 'amount': cents(acc), 'cleared': True, 'details': details,
                        'payee_name': clean(re.sub(r'^Plata fara numerar (ROU|MDA) \S+ ', '', details, flags=re.I)),
                        'notes': '' if occy == ccy else f'{oamt.replace(" ", "")} {occy}'})
        i += 1
    ok = begin is not None and end is not None and cents(begin) + sum(t['amount'] for t in out) == cents(end)
    return finalize(key, out), f"begin {begin} + tx = end {end}: {'OK' if ok else 'MISMATCH'}"


def parse_revolut(path):
    groups = collections.defaultdict(list)
    for x in csv.DictReader(open(path)):
        if x['State'] != 'COMPLETED':
            continue
        key = f"revolut-{x['Product'].lower()}-{x['Currency'].lower()}"
        groups[key].append({'date': x['Started Date'][:10], 'amount': cents(x['Amount']) - cents(x['Fee']),
                            'payee_name': x['Description'], 'notes': f"fee {x['Fee']}" if float(x['Fee']) else '',
                            'cleared': True, 'details': x['Type']})
    res = {}
    for key, txs in groups.items():
        if 'deposit' in key:
            interest = [t for t in txs if t['details'] == 'Interest']
            months = collections.defaultdict(list)
            for t in interest:
                months[t['date'][:7]].append(t)
            txs = sorted([t for t in txs if t['details'] != 'Interest'] + [
                {'date': max(t['date'] for t in ts), 'amount': sum(t['amount'] for t in ts), 'payee_name': 'Revolut',
                 'notes': f'Interest {m} ({len(ts)} days)', 'cleared': True, 'details': 'Interest'}
                for m, ts in sorted(months.items())], key=lambda t: t['date'])
        res[key] = (finalize(key, txs), 'no totals in CSV: count only')
    return res


def main():
    work = Path(sys.argv[1]); work.mkdir(parents=True, exist_ok=True)
    src = Path(sys.argv[2] if len(sys.argv) > 2 else CONFIG['statements_dir']).expanduser()
    (work / 'parsed').mkdir(exist_ok=True)
    results = {}
    for f in sorted(src.iterdir()):
        key = f.stem.lower().replace(' ', '-')
        if f.suffix == '.pdf' and key.startswith('maib'):
            results[key] = parse_maib(f, key)
        elif f.suffix == '.pdf' and key.startswith('bt'):
            results[key] = parse_bt(f, key)
        elif f.suffix == '.xls' and key.startswith('vb'):
            results[key] = parse_vb(f, key)
        elif f.suffix == '.csv' and key.startswith('revolut'):
            results.update(parse_revolut(f))
        elif not f.name.startswith('.'):
            print(f'SKIPPED (unknown format/name): {f.name}')
    for key, (txs, check) in results.items():
        (work / 'parsed' / f'{key}.json').write_text(json.dumps(txs, ensure_ascii=False, indent=1))
        dates = [t['date'] for t in txs]
        mapped = '' if key in CONFIG['accounts'] else '  (NO ACCOUNT MAPPING)'
        print(f"{key:24} {len(txs):4} tx {min(dates) if dates else '-'}..{max(dates) if dates else '-'}  {check}{mapped}")


if __name__ == '__main__':
    main()
