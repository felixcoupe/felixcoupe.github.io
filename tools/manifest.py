"""Write manifest.json for a site folder: python3 tools/manifest.py data-centre-map
The Worker only serves files listed here, and only if size and checksum match. Run it after every change."""
import sys, os, json, hashlib, datetime
d = sys.argv[1].rstrip('/')
files = {}
for n in sorted(os.listdir(d)):
    if n == 'manifest.json' or not os.path.isfile(f'{d}/{n}'): continue
    b = open(f'{d}/{n}', 'rb').read(); files[n] = {'sha': hashlib.sha256(b).hexdigest(), 'size': len(b)}
count = len(json.load(open(f'{d}/sites.json'))['s']) if 's' in (json.load(open(f'{d}/sites.json')) if os.path.exists(f'{d}/sites.json') else {}) else 0
m = {'id': hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:16], 'made': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'count': count, 'files': files}
json.dump(m, open(f'{d}/manifest.json', 'w'), indent=1); print(m['id'], len(files), 'files', count, 'records')
