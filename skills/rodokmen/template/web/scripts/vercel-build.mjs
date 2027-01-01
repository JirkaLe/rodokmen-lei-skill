// Sestavení webu při nasazení z GitHubu (Vercel Git integrace, viz ../../vercel.json):
// data (s přihlašovací bránou) + Astro build do web/dist. Přihlašovací brána pro Vercel je soubor middleware.js
// v kořeni repozitáře (Vercel ho musí najít už před sestavením). Obsahuje jen otisk odpovědi; když neodpovídá
// aktuální odpovědi z data/web.json, soubor se přepíše a na Vercelu sestavení skončí chybou – je třeba ho uložit
// do gitu (`cd web && node scripts/vercel-build.mjs` lokálně, pak commit).
import { spawnSync } from "node:child_process";
import { existsSync, readFileSync, writeFileSync } from "node:fs";
import { fileURLToPath } from "node:url";

const web = fileURLToPath(new URL("..", import.meta.url));
const run = (cmd, args) => {
  const r = spawnSync(cmd, args, { cwd: web, stdio: "inherit" });
  if (r.status !== 0) process.exit(r.status ?? 1);
};

run("npm", ["run", "data", "--", "--nasazeni"]);

const edge = web + "netlify/edge-functions/brana.js";
const hash = existsSync(edge) && readFileSync(edge, "utf8").match(/const HASH = '([0-9a-f]{64})'/)?.[1];
if (!hash) { console.error("CHYBA: chybí otisk odpovědi brány – je v data/web.json nastavená prihlaseni.odpoved?"); process.exit(1); }
const mw = web + "../middleware.js";
const want = readFileSync(web + "vercel/middleware.sablona.js", "utf8").replace("{{HASH}}", hash);
if (!existsSync(mw) || readFileSync(mw, "utf8") !== want) {
  writeFileSync(mw, want);
  console.error("CHYBA: middleware.js v kořeni repozitáře neodpovídal aktuální odpovědi – přepsán, uložte ho do gitu.");
  if (process.env.VERCEL) process.exit(1);
}

run("npm", ["run", "build"]);

// Otisk verze na přihlašovací stránce: podle něj skill kolo pozná, ze kterého commitu web běží (i bez přihlášení).
const verze = process.env.VERCEL_GIT_COMMIT_SHA;
if (verze) {
  const login = web + "dist/prihlaseni.html";
  writeFileSync(login, readFileSync(login, "utf8").trimEnd() + `\n<!-- verze ${verze} -->\n`);
}
