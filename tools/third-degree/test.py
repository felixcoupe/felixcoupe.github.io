"""Play days of Third Degree in a headless browser: python3 tools/third-degree/test.py 2026-12-29 [more dates]
Turns over every card, guesses every answer, and looks for script errors, cut-off text and sideways scrolling."""
import sys, os, json, time, subprocess
from playwright.sync_api import sync_playwright
HERE = os.path.dirname(os.path.abspath(__file__)); SITE = os.path.join(HERE, '..', '..', 'third-degree'); PORT = '8137'; B = f'http://127.0.0.1:{PORT}/'
srv = subprocess.Popen([sys.executable, '-m', 'http.server', PORT, '--bind', '127.0.0.1', '-d', SITE], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1); bad = []; n = 0
try:
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path='/usr/bin/google-chrome' if os.path.exists('/usr/bin/google-chrome') else None)
        for w, h in ((360, 640), (820, 1180), (844, 390), (1280, 800)):
            for d in sys.argv[1:]:
                c = b.new_context(viewport={'width': w, 'height': h}, reduced_motion='reduce'); p = c.new_page(); p.set_default_timeout(8000)
                p.route('https://**', lambda r: r.abort()); p.on('pageerror', lambda e: bad.append(str(e))); p.clock.set_fixed_time(d + 'T12:00:00Z'); p.goto(B); p.wait_for_selector('.tile')
                for t, items in json.load(open(f'{HERE}/days/{d}.json', encoding='utf-8'))['themes'].items():
                    p.evaluate(f"location.hash='#/{t}/{d}/1'")
                    for i, q in enumerate(items):
                        p.wait_for_selector('#g'); at = f'{w} {d} {t} {i + 1}'
                        if p.inner_text('.free') != q['free']: bad.append(at + ': another puzzle is shown')
                        p.evaluate("document.querySelectorAll('.card').forEach(c=>c.click())")
                        # the drawing on the back of a card is cropped on purpose, so there the label is measured: inside the card, and below the cost
                        cut = p.evaluate("[...document.querySelectorAll('.ft,.free')].filter(e=>e.scrollHeight>e.clientHeight+2||e.scrollWidth>e.clientWidth+2).map(e=>e.innerText).concat([...document.querySelectorAll('.bk')].filter(k=>{const b=k.querySelector('b'),u=k.querySelector('u');return b.offsetTop<u.offsetTop+u.offsetHeight||b.offsetTop+b.offsetHeight>k.clientHeight||b.scrollWidth>k.clientWidth-20}).map(k=>k.innerText))")
                        if cut: bad.append(f'{at}: cut off {cut}')
                        p.fill('#g', q['answer']); p.keyboard.press('Enter'); p.wait_for_selector('.done')
                        if p.evaluate('document.documentElement.scrollWidth>innerWidth'): bad.append(at + ': scrolls sideways')
                        p.evaluate("document.querySelector('[data-act=next],[data-act=result]').click()"); n += 1
                    p.wait_for_selector('.sum')
                    if p.inner_text('.big span') != '3': bad.append(f'{w} {d} {t}: wrong total')
                c.close()
finally: srv.kill()
print('PROBLEMS\n' + '\n'.join(bad) if bad else f'{n} puzzles played, no problems'); sys.exit(bool(bad))
