// The language switch. It fetches the other language quietly in the background, then swaps
// the words in place when someone presses the button. The page never reloads.
// If this file fails to load, the button still works as an ordinary link to the other page.
{
  const files = { en: './', fr: 'fr.html' }, ready = {}, root = document.documentElement;
  let now = root.lang.slice(0, 2);

  // Keep a copy of a language: its words, its title and its exact language code.
  const keep = (lang, doc) => ready[lang] = { body: doc.body.innerHTML, title: doc.title, code: doc.documentElement.lang };
  const load = async lang => {
    if (ready[lang]) return;
    const answer = await fetch(files[lang]);
    if (!answer.ok) throw new Error('could not load ' + lang);
    keep(lang, new DOMParser().parseFromString(await answer.text(), 'text/html'));
  };

  // Both languages have the same blocks in the same order, so block 7 in one is block 7 in the other.
  const blocks = () => [...document.querySelectorAll('header, h2, article, dl > div, footer')];

  async function show(lang) {
    if (lang === now) return;
    await load(lang);
    const old = blocks(), i = Math.max(0, old.findLastIndex(b => b.getBoundingClientRect().top <= 80)), box = old[i].getBoundingClientRect();
    const part = box.top / box.height; // how far into that block the reader is
    document.body.innerHTML = ready[lang].body;
    document.title = ready[lang].title;
    root.lang = ready[lang].code;
    now = lang;
    const same = blocks()[i].getBoundingClientRect();
    if (scrollY > 0) scrollBy({ top: same.top - part * same.height, behavior: 'instant' });
  }

  // Remember the choice, and put it in the address so that a copied link opens in the same language.
  const remember = lang => {
    try { localStorage.language = lang; } catch {}
    history.replaceState(null, '', './' + (lang === 'fr' ? '#fr' : ''));
  };

  document.addEventListener('click', async e => {
    const link = e.target.closest('nav a');
    if (!link || e.metaKey || e.ctrlKey || e.shiftKey) return;
    e.preventDefault();
    const lang = link.getAttribute('href') === files.fr ? 'fr' : 'en';
    try { await show(lang); remember(lang); document.querySelector('nav [aria-current]').focus({ preventScroll: true }); }
    catch { location.href = link.href; }
  });

  // On arrival: the address decides first, then the last choice. Opening fr.html directly is always French.
  let last = ''; try { last = localStorage.language; } catch {}
  const asked = location.hash === '#fr' ? 'fr' : now === 'fr' ? 'fr' : last;
  if (asked === 'fr' && now === 'en') root.style.visibility = 'hidden'; // no flash of the wrong language
  addEventListener('hashchange', () => { if (location.hash === '#fr') show('fr').catch(() => {}); });
  document.addEventListener('DOMContentLoaded', async () => {
    keep(now, document);
    try { if (asked === 'fr' && now === 'en') { await show('fr'); remember('fr'); } } catch {}
    root.style.visibility = '';
    load(now === 'en' ? 'fr' : 'en').catch(() => {});
  });
}
