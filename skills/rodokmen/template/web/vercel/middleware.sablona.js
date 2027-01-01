// Přihlašovací brána pro Vercel (Routing Middleware). Soubor middleware.js z této šablony vyrábí
// web/scripts/vercel-build.mjs – ručně neupravovat. Odpověď na rodinnou otázku tu není, jen její otisk (SHA-256),
// který přihlašovací stránka uloží do cookie (stejně jako brána pro Netlify).
const HASH = '{{HASH}}';

export const config = { matcher: '/((?!prihlaseni\\.html).*)' };

export default async function middleware(request) {
  const cookie = request.headers.get('cookie') || '';
  const m = cookie.match(/(?:^|;\s*)rodokmen=([^;]+)/);
  if (m && m[1] === HASH) return;   // přihlášený – pokračovat na statickou stránku
  // Adresy jednotlivých nasazení chrání i sám Vercel a přesměrovávají na svou přihlašovací stránku (600 kB). Tu nestahovat
  // a neposílat dál: dřív to při každém nasazení spotřebovalo 80–90 MB z limitu přenosu.
  const login = await fetch(new URL('/prihlaseni.html', request.url), { redirect: 'manual' });
  const stranka = login.status === 200 ? await login.text() : 'Přihlášení je jen na hlavní adrese webu.';
  return new Response(stranka, {
    status: 401,
    headers: { 'content-type': 'text/html; charset=utf-8', 'cache-control': 'no-store', 'x-robots-tag': 'noindex, nofollow' },
  });
}
