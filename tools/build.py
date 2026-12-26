"""Build a site for the Worker: python3 tools/build.py data-centre-map
Writes dist/<site>/ with every file compressed and named by its checksum, plus manifest.json. Run it after every
change, then commit both folders. The Worker picks the new version up within about ten minutes of a visit."""
import sys, os, json, gzip, hashlib, datetime, shutil
d = sys.argv[1].rstrip('/'); out = 'dist/' + d
if d == 'data-centre-map':  # the infographic plots must belong to this list of sites
    import zlib
    want = zlib.crc32(json.dumps([[r[0], r[1], r[2], r[8], r[10]] for r in json.load(open(f'{d}/sites.json'))['s']]).encode())
    stale = lambda: [v for v in ('count', 'power', 'size') if json.load(open(f'{d}/view-{v}.json')).get('id') != want]
    if stale() or '--layout' in sys.argv:
        import subprocess
        subprocess.run([sys.executable, 'tools/map/layout.py'], check=True)
        if stale(): sys.exit('tools/map/layout.py did not update the plots, so nothing was built')
if d == 'third-degree':  # check the puzzles first, and write nothing if one is not right
    import subprocess
    if subprocess.run([sys.executable, 'tools/third-degree/build.py']).returncode: sys.exit('nothing was built')
if d == 'montreal-patch-notes':  # an issue goes live unread, so nothing is built if one check fails
    import subprocess
    if subprocess.run([sys.executable, '-B', 'tools/patch-notes/check.py']).returncode: sys.exit('nothing was built')
shutil.rmtree(out, ignore_errors=True); os.makedirs(out); files = {}
for n in sorted(os.listdir(d)):
    if not os.path.isfile(f'{d}/{n}'): continue
    b = open(f'{d}/{n}', 'rb').read()
    if n.split('.')[-1] in ('html', 'js', 'css', 'json', 'txt', 'svg'): b = gzip.compress(b, 9, mtime=0)
    s = hashlib.sha256(b).hexdigest(); files[n] = {'sha': s, 'size': len(b)}; open(f'{out}/{s}', 'wb').write(b)
count = 0
if os.path.exists(f'{d}/sites.json'): count = len(json.load(open(f'{d}/sites.json')).get('s', []))
if d == 'third-degree': count = len(json.load(open(f'{d}/days.json'))['days'])  # the Worker refuses a version that lost days
m = {'id': hashlib.sha256(json.dumps(files, sort_keys=True).encode()).hexdigest()[:16], 'made': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%MZ'), 'count': count, 'files': files}
json.dump(m, open(f'{out}/manifest.json', 'w'), indent=1); print(d, m['id'], len(files), 'files', sum(f['size'] for f in files.values()) // 1024, 'KB', count, 'records')
