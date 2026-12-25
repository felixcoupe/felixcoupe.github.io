// Serves one folder of the side-sites branch as a website.
// Each folder has a manifest.json with the size and SHA-256 of every file. The Worker looks for a new manifest
// at most every five minutes, when someone visits, checks every file, and only then switches over. If anything
// is wrong it keeps serving the last good version. Needs: KV binding FILES; text bindings SITE, INDEX, CSP, GEO.
const BASE = 'https://raw.githubusercontent.com/felixcoupe/felixcoupe.github.io/side-sites/', EVERY = 300000;
const TYPES = { html: 'text/html; charset=utf-8', js: 'text/javascript; charset=utf-8', css: 'text/css; charset=utf-8', json: 'application/json; charset=utf-8', webp: 'image/webp', png: 'image/png', svg: 'image/svg+xml', txt: 'text/plain; charset=utf-8' };
let memo = null, tried = 0, busy = null;
const hex = b => [...new Uint8Array(b)].map(x => x.toString(16).padStart(2, '0')).join('');
const head = env => ({ 'content-security-policy': env.CSP, 'x-content-type-options': 'nosniff', 'referrer-policy': 'strict-origin-when-cross-origin', 'permissions-policy': `camera=(), microphone=(), geolocation=(${env.GEO === 'yes' ? 'self' : ''})`, 'strict-transport-security': 'max-age=31536000' });
const zip = t => /^(text|application)\//.test(t);
async function refresh(env) {
  tried = Date.now();
  const at = 'cur:' + env.SITE, cur = memo || await env.FILES.get(at, 'json'), r = await fetch(BASE + env.SITE + '/manifest.json', { cf: { cacheTtl: 60 } });
  if (!r.ok) throw new Error('manifest ' + r.status);
  const m = await r.json(), list = Object.entries(m.files || {});
  if (cur && cur.id === m.id) return memo = cur;
  if (!m.files['index.html'] || list.length > 40) throw new Error('manifest not valid');
  if (cur && cur.count && m.count < cur.count * .85) throw new Error('too few records: ' + m.count + ' after ' + cur.count);
  const have = new Set((await env.FILES.list({ prefix: 'f:' })).keys.map(k => k.name));
  for (const [path, f] of list) {
    if (!/^[\w.-]+$/.test(path) || !/^[0-9a-f]{64}$/.test(f.sha) || !TYPES[path.split('.').pop()]) throw new Error('bad entry ' + path);
    if (have.has('f:' + f.sha)) continue;
    const g = await fetch(BASE + env.SITE + '/' + path, { cf: { cacheTtl: 0 } });
    if (!g.ok) throw new Error(path + ' ' + g.status);
    const b = await g.arrayBuffer();
    if (hex(await crypto.subtle.digest('SHA-256', b)) !== f.sha) throw new Error('checksum ' + path);
    const t = TYPES[path.split('.').pop()];
    await env.FILES.put('f:' + f.sha, zip(t) ? await new Response(new Blob([b]).stream().pipeThrough(new CompressionStream('gzip'))).arrayBuffer() : b);
  }
  await env.FILES.put(at, JSON.stringify(m));
  return memo = m;
}
const update = env => busy ||= refresh(env).catch(e => { console.error(env.SITE, e.message); env.err = e.message; return null; }).finally(() => busy = null);
export default { async fetch(req, env, ctx) {
  const u = new URL(req.url), idx = env.INDEX === 'yes', H = head(env);
  if (req.method !== 'GET' && req.method !== 'HEAD') return new Response('Method not allowed', { status: 405, headers: { ...H, allow: 'GET, HEAD' } });
  if (u.pathname === '/robots.txt') return new Response('User-agent: *\n' + (idx ? 'Allow: /\n' : 'Disallow:\n'), { headers: { ...H, 'content-type': 'text/plain' } });
  try {
    let m = memo || await env.FILES.get('cur:' + env.SITE, 'json');
    if (m) { memo = m; if (Date.now() - tried > EVERY) { if (u.pathname === '/health') m = await update(env) || m; else ctx.waitUntil(update(env)); } } else m = await update(env);
    if (!m) throw new Error('nothing to serve yet');
    if (u.pathname === '/health') return Response.json({ ok: true, site: env.SITE, version: m.id, made: m.made, count: m.count, files: Object.keys(m.files).length }, { headers: { ...H, 'cache-control': 'no-store' } });
    const p = u.pathname === '/' ? 'index.html' : u.pathname.slice(1), f = m.files[p];
    if (!f) return new Response('Page not found. Go to ' + u.origin + '/', { status: 404, headers: { ...H, 'content-type': 'text/plain; charset=utf-8' } });
    const t = TYPES[p.split('.').pop()], z = zip(t), h = { ...H, 'content-type': t, etag: `W/"${f.sha.slice(0, 20)}"`, 'cache-control': /^maplibre|\.webp$/.test(p) ? 'public, max-age=86400' : 'public, max-age=300' };
    if (!idx) h['x-robots-tag'] = 'noindex';
    if (req.headers.get('if-none-match') === h.etag) return new Response(null, { status: 304, headers: h });
    const b = await env.FILES.get('f:' + f.sha, { type: 'arrayBuffer', cacheTtl: 86400 });
    if (!b) throw new Error('missing ' + p);
    if (req.method === 'HEAD') return new Response(null, { headers: h });
    if (!z) return new Response(b, { headers: h });
    if (/gzip/.test(req.headers.get('accept-encoding') || '')) return new Response(b, { headers: { ...h, 'content-encoding': 'gzip', vary: 'accept-encoding' }, encodeBody: 'manual' });
    return new Response(new Blob([b]).stream().pipeThrough(new DecompressionStream('gzip')), { headers: h });
  } catch (e) { console.error(e.message); return new Response('This site is briefly unavailable. Please try again in a minute.', { status: 503, headers: { ...H, 'retry-after': '60', 'content-type': 'text/plain; charset=utf-8' } }); }
} };
