"""Opens both pages of Patch notes in a real browser at every size, and tries the language switch: python3 tools/patch-notes/test.py
Saves pictures in /tmp/patch-notes to look at. If all is well it notes that in the issue file, which check.py asks for."""
import base64, functools, glob, http.server, json, os, subprocess, sys, tarfile, threading
from playwright.sync_api import sync_playwright
here = os.path.dirname(os.path.abspath(__file__)); site = here + '/../../montreal-patch-notes'; out = '/tmp/patch-notes'; os.makedirs(out, exist_ok=True)
CSP = "default-src 'none'; script-src 'self'; connect-src 'self'; style-src 'unsafe-inline' https://fonts.googleapis.com; font-src https://fonts.gstatic.com data:; img-src 'self' data:; base-uri 'none'; form-action 'none'; frame-ancestors 'none'"
css = ''  # Google Fonts are blocked in the workspace, so the same fonts come from npm
for fam, pkg in (('Barlow', 'barlow'), ('Barlow Condensed', 'barlow-condensed')):
    d = f'{out}/{pkg}'
    if not os.path.isdir(d):
        t = subprocess.run(['npm', 'pack', f'@fontsource/{pkg}', '--silent'], cwd=out, capture_output=True, text=True).stdout.split()
        if t: tarfile.open(f'{out}/{t[-1]}').extractall(d, filter='data')
    for w in (400, 500, 600, 700):
        for f in glob.glob(f'{d}/package/files/{pkg}-latin-{w}-normal.woff2'): css += f"@font-face{{font-family:'{fam}';font-weight:{w};src:url(data:font/woff2;base64,{base64.b64encode(open(f, 'rb').read()).decode()})}}"
if not css: print('NOTE: the fonts could not be fetched, so widths are only roughly right')
class H(http.server.SimpleHTTPRequestHandler):
    def end_headers(s): s.send_header('content-security-policy', CSP); s.send_header('cache-control', 'no-store'); super().end_headers()
    def log_message(s, *a): pass
srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(H, directory=site)); threading.Thread(target=srv.serve_forever, daemon=True).start(); B = f'http://127.0.0.1:{srv.server_port}/'
bad = []
LOOK = '''()=>{const R=e=>e.getBoundingClientRect(),o=[];if(document.documentElement.scrollWidth>innerWidth)o.push('scrolls sideways');
 for(const e of document.querySelectorAll('h1,h2,h3,p,.stat,figcaption,dt,dd,nav a'))if(e.scrollWidth>e.clientWidth+1)o.push('cut off: '+e.textContent.slice(0,40));
 const r=document.createRange();r.selectNodeContents(document.querySelector('h1'));const t=r.getBoundingClientRect(),n=R(document.querySelector('nav'));if(t.right>n.left&&t.bottom>n.top&&t.top<n.bottom)o.push('the title touches the language switch');
 for(const s of document.querySelectorAll('figure svg,dl svg')){const b=R(s);if(b.width<40||b.height<40)o.push('a picture is missing: '+s.getAttribute('aria-label'));
  const seen=[];for(const x of s.querySelectorAll('text')){const c=R(x);if(c.left<b.left-1||c.right>b.right+1||c.top<b.top-2||c.bottom>b.bottom+2)o.push('text runs out of its picture: '+x.textContent);for(const y of seen)if(Math.min(c.right,y.right)-Math.max(c.left,y.left)>3&&Math.min(c.bottom,y.bottom)-Math.max(c.top,y.top)>c.height*.45)o.push('texts overlap in a picture: '+x.textContent);seen.push(c)}}
 return o}'''
with sync_playwright() as pw:
    b = pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
    def tab(w, h, dark=False):
        c = b.new_context(viewport={'width': w, 'height': h}, color_scheme='dark' if dark else 'light'); g = c.new_page()
        g.route(lambda u: not u.startswith(B), lambda r: r.fulfill(body=css, content_type='text/css') if 'googleapis' in r.request.url else r.abort())
        g.on('pageerror', lambda e: bad.append(f'script error: {e}')); g.on('console', lambda m: bad.append(f'{w}: {m.text}') if m.type == 'error' else None); return c, g
    for w, h in ((360, 740), (390, 844), (640, 1100), (820, 1180), (844, 390), (1180, 820), (1440, 900), (1920, 1080), (2560, 1440)):
        for f in ('index.html', 'fr.html'):
            c, g = tab(w, h); g.goto(B + f); g.evaluate('document.fonts.ready'); g.wait_for_timeout(250); bad += [f'{f} at {w}: {x}' for x in g.evaluate(LOOK)]
            if w in (390, 820, 1440): g.screenshot(path=f'{out}/{f[:2]}-{w}.png', full_page=True)
            c.close()
    c, g = tab(820, 1180, True); g.goto(B); g.wait_for_timeout(250); g.screenshot(path=f'{out}/dark-820.png', full_page=True); c.close()
    for w in (390, 1440):  # the switch: no reload, remembered, and the reader keeps their place
        c, g = tab(w, 850); loads = []; g.on('request', lambda r: loads.append(1) if r.is_navigation_request() else None); g.goto(B); g.wait_for_timeout(300)
        lang = lambda: g.evaluate('document.documentElement.lang.slice(0,2)'); at = "[...document.querySelectorAll('article')].findIndex(a=>a.getBoundingClientRect().bottom>90)"
        g.evaluate("[...document.querySelectorAll('article')][3].scrollIntoView({behavior:'instant'})"); a = g.evaluate(at)
        g.evaluate("document.querySelector('nav a[lang=fr]').click()"); g.wait_for_timeout(300)
        if lang() != 'fr' or len(loads) != 1 or g.evaluate(at) != a: bad.append(f'{w}: the language switch does not work')
        g.reload(); g.wait_for_timeout(300)
        if lang() != 'fr': bad.append(f'{w}: the language is not remembered')
        g.evaluate("document.querySelector('nav a[lang=en]').click()"); g.wait_for_timeout(300)
        if lang() != 'en': bad.append(f'{w}: cannot switch back to English')
        c.close()
    if '--preview' in sys.argv:  # the pictures that WhatsApp shows
        for f, png, size, line in (('index.html', 'preview.png', 104, 'What got buffed, what got nerfed, and what’s still broken'), ('fr.html', 'preview-fr.png', 100, 'Les buffs, les nerfs et les bogues toujours pas corrigés')):
            c, g = tab(1200, 630); c.set_default_timeout(9000); c2 = b.new_context(viewport={'width': 1200, 'height': 630}, bypass_csp=True); g = c2.new_page(); g.route(lambda u: not u.startswith(B), lambda r: r.fulfill(body=css, content_type='text/css') if 'googleapis' in r.request.url else r.abort()); g.goto(B + f)
            g.add_style_tag(content=f'header nav{{display:none!important}}header .in{{padding-top:34px!important;margin:0 56px!important;max-width:none!important}}header h1{{font-size:{size}px!important}}header p{{font-size:30px!important;margin-top:4px!important;max-width:none!important}}header p:last-of-type{{display:none}}header svg{{height:445px!important;margin-top:0!important}}')
            g.evaluate('t=>{document.querySelector("header .ver").textContent=t}', line); g.wait_for_timeout(300); g.screenshot(path=f'{site}/{png}'); c.close(); c2.close()
    b.close()
if bad: print('PROBLEMS\n- ' + '\n- '.join(dict.fromkeys(bad))); sys.exit(1)
sys.argv = ['check', '--draft']; sys.path.insert(0, here); import check
f = check.issues[-1]; I = json.load(open(f, encoding='utf-8')); I['tested'] = check.stamp(); json.dump(I, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('Nine sizes, two languages, dark mode and the switch: no problems. Now look at the pictures in ' + out)
