"""Build a site for the Worker: python3 tools/build.py data-centre-map
Writes dist/<site>/ with every file compressed and named by its checksum, plus manifest.json. Run it after every
change, then commit both folders. The Worker picks the new version up within about ten minutes of a visit."""
import sys, os, json, gzip, hashlib, datetime, shutil
d = sys.argv[1].rstrip('/'); out = 'dist/' + d
shutil.rmtree(out, ignore_errors=True); os.makedirs(out); files = {}
for n in sorted(os.listdir(d)):
    if not os.path.isfile(f'{d}/{n}'): continue
    b = open(f'{d}/{n}', 'rb').read()
    if n.split('.')[-1] in ('html', 'js', 'css', 'json', 'txt', 'svg'): b = gzip.compress(b, 9, mtime=0)
    s = hashlib.sha256(b).hexdigest(); files[n] = {'sha': s, 'size': len(b)}; open(f'{out}/{s}', 'wb').write(b)
if d == 'data-centre-map':  # the infographic plots must belong to this list of sites
    import zlib
    want = zlib.crc32('|'.join(r[0] for r in json.load(open(f'{d}/sites.json'))['s']).encode())
    for v in ('count', 'power', 'size'):
        if json.load(open(f'{d}/view-{v}.json')).get('id') != want: shutil.rmtree(out); sys.exit('sites.json changed: run python3 tools/map/layout.py first, then build again')
count = 0
if os.path.exists(f'{d}/sites.json'): count = len(json.load(open(f'{d}/sites.json')).get('s', []))
m = {'id': hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:16], 'made': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'count': count, 'files': files}
json.dump(m, open(f'{out}/manifest.json', 'w'), indent=1); print(d, m['id'], len(files), 'files', sum(f['size'] for f in files.values()) // 1024, 'KB', count, 'records')
