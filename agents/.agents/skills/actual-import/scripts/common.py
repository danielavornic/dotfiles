import json
import os
import subprocess
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
CONFIG = json.loads((SKILL / 'config.json').read_text())
HOME = os.path.expanduser('~')


def cents(s):
    return round(float(s.replace(' ', '').replace(',', '')) * 100)


def token_env():
    env = dict(os.environ)
    if 'ACTUAL_SESSION_TOKEN' not in env:
        tok = subprocess.run(['security', 'find-generic-password', '-s', CONFIG['keychain_token'], '-w'], capture_output=True, text=True)
        if tok.returncode:
            raise SystemExit(f"No Keychain entry '{CONFIG['keychain_token']}'. Store a session token from the browser (X-ACTUAL-TOKEN header) with: security add-generic-password -U -a \"$USER\" -s {CONFIG['keychain_token']} -w")
        env['ACTUAL_SESSION_TOKEN'] = tok.stdout.strip()
    return env


def cli(*args, data=None):
    cmd = ['actual', *args] + (['--data', json.dumps(data, ensure_ascii=False)] if data is not None else [])
    out = subprocess.run(cmd, capture_output=True, text=True, cwd=HOME, env=token_env())
    if out.returncode:
        raise SystemExit(f'actual {" ".join(args)} failed: {out.stderr.strip()}')
    return json.loads(out.stdout) if out.stdout.strip() else None


def rates_cache(work):
    return Path(work) / 'bnm-rates.json'


def rate_mdl(work, date, ccy):
    """MDL per 1 unit of ccy on date, BNM official rate."""
    if ccy == 'MDL':
        return 1.0
    path = rates_cache(work)
    cache = json.loads(path.read_text()) if path.exists() else {}
    if date not in cache:
        y, m, d = date.split('-')
        url = f'https://www.bnm.md/en/official_exchange_rates?get_xml=1&date={d}.{m}.{y}'
        root = ET.fromstring(urllib.request.urlopen(url, timeout=15).read())
        cache[date] = {v.findtext('CharCode'): float((v.findtext('Value') or '0').replace(',', '.')) / int(v.findtext('Nominal') or 1) for v in root}
        path.write_text(json.dumps(cache))
    return cache[date][ccy]


def rate(work, date, ccy, base):
    """Units of base per 1 unit of ccy."""
    return rate_mdl(work, date, ccy) / rate_mdl(work, date, base)


def account(key):
    if key not in CONFIG['accounts']:
        raise SystemExit(f"No account mapping for '{key}' in {SKILL / 'config.json'}. Add it (id from `actual accounts list`).")
    return CONFIG['accounts'][key]
