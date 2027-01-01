// Události v čase pro stránku osoby („Život podle let“) a časovou osu. Jen čisté funkce nad daty ze site.json,
// aby šly zkoušet samostatně (tests/web/test_udalosti.py).
const ODHAD = '(?:asi|kolem|okolo|cca|snad|nejspíš|před|po|od|do|roku|v roce|r\\.|≈|~)';
const DATUM = '(?:\\d{1,2}\\.\\s*\\d{1,2}\\.\\s*|\\d{1,2}\\s*/\\s*)?(?:1[3-9]|20)\\d\\d(?!\\d)';
// značka, datum (i odhad a rozmezí), zbytek; částka na začátku („1500 zlatých věna“) datum není
const FAKT = new RegExp(`^([*×†])?\\s*((?:${ODHAD}\\s+)*${DATUM}(?:\\s*[–-]\\s*${DATUM})?)(?!\\s*(?:zl|kop|kor|Kč|sáh|měř))[\\s,:]*(.*)$`);

/** „14. 2. 1890“, „3/1867“, „asi 1797“ → { y, m, d, odhad }; u rozmezí platí začátek. Bez roku null. */
export function datum(text) {
  const t = String(text ?? '');
  const r = t.match(/(?:(\d{1,2})\.\s*(\d{1,2})\.\s*|(\d{1,2})\s*\/\s*)?((?:1[3-9]|20)\d\d)(?!\d)/);
  if (!r) return null;
  return { y: Number(r[4]), m: Number(r[2] ?? r[3] ?? 0), d: Number(r[1] ?? 0), odhad: new RegExp(`^\\s*${ODHAD}\\s`).test(t) || /\d{4}\s*[–-]/.test(t) };
}
const cely = (a) => a.m > 0 && a.d > 0;
const den = (a) => Date.UTC(a.y, a.m - 1, a.d) / 864e5;

/** Může jít o stejnou událost? Celá data se smějí lišit o `dnu` (křest po narození, pohřeb po úmrtí), jinak stačí shoda toho, co známe. */
function sedi(a, b, dnu) {
  if (cely(a) && cely(b)) return Math.abs(den(a) - den(b)) <= dnu;
  return a.y === b.y && (!a.m || !b.m || a.m === b.m);
}

/** Věk v celých letech, jen když jsou obě data celá a nejsou odhad. */
export function vek(nar, kdy) {
  if (!nar || !kdy || !cely(nar) || !cely(kdy) || nar.odhad || kdy.odhad) return null;
  const v = kdy.y - nar.y - (kdy.m < nar.m || (kdy.m === nar.m && kdy.d < nar.d) ? 1 : 0);
  return v >= 0 ? v : null;
}
export const vekText = (v) => (v === 0 ? 'do 1 roku' : v === 1 ? '1 rok' : v < 5 ? `${v} roky` : `${v} let`);

const TYP = { '*': 'Narození', '×': 'Sňatek', '†': 'Úmrtí' };
// pořadí v rámci roku, když den neznáme: narození první, úmrtí poslední
const klic = (u) => u.kdy.y * 1e4 + (u.kdy.m ? u.kdy.m * 100 + u.kdy.d : u.znak === '*' ? 0 : u.znak === '†' ? 1300 : 1);

/**
 * Život osoby podle let: datovaná fakta, narození dětí v linii a zápisy, ve kterých osoba je.
 * Zápis, který dokládá některou událost, je u ní; ostatní (třeba sňatek dítěte) mají vlastní řádek.
 * Fakta bez data vrací zvlášť v `ostatni`, aby se na webu žádné neztratilo.
 */
export function zivot(p, people, records) {
  const udalosti = [], ostatni = [];
  for (const f of p.facts) {
    const r = f.match(FAKT);
    if (r) udalosti.push({ znak: r[1] ?? '', typ: TYP[r[1]] ?? '', kdy: datum(r[2]), datum: r[2], text: r[3], zapisy: [] });
    else ostatni.push(f);
  }
  for (const s of p.children ?? []) {
    const nar = people[s]?.facts.map((f) => f.match(FAKT)).find((r) => r?.[1] === '*');
    if (nar) udalosti.push({ znak: 'd', typ: people[s].sex === 'F' ? 'Narození dcery' : 'Narození syna', kdy: datum(nar[2]), datum: nar[2], text: '', dite: s, zapisy: [] });
  }
  const fakta = [...udalosti];
  for (const key of new Set(p.records)) {
    const z = records[key];
    const kdy = z && datum(z.date);
    if (!kdy) continue;
    const [znaky, dnu] = { N: [['*', 'd'], 31], O: [['×'], 0], Z: [['†'], 31] }[z.kind] ?? [[], 0];
    const u = fakta.find((u) => znaky.includes(u.znak) && sedi(u.kdy, kdy, dnu));
    if (u) u.zapisy.push(key);
    else udalosti.push({ znak: '', typ: '', kdy, datum: z.date, text: '', zapisy: [key], jenZapis: true });
  }
  const nar = fakta.find((u) => u.znak === '*')?.kdy;
  for (const u of udalosti) if (u.znak === '×' || u.znak === '†') u.vek = vek(nar, u.kdy);
  udalosti.sort((a, b) => klic(a) - klic(b));
  return { udalosti, ostatni };
}

/**
 * Události časové osy: všechny datované zápisy kromě rejstříků a vybrané události z data/web.json → `osa`
 * ({zapis} nebo {datum, osoby}, nadpis, text). `chyby` = položky `osa`, které nejde zobrazit.
 */
export function casovaOsa({ recordList, records, people, byK, osa }) {
  const chyby = [], vybrane = new Map(), vlastni = [];
  for (const v of Array.isArray(osa) ? osa : []) {
    const z = v?.zapis ? records[v.zapis] : null;
    const kdy = datum(v?.datum ?? z?.date);
    if (!v?.nadpis || !kdy || (v.zapis && !z)) { chyby.push(v?.nadpis || v?.zapis || JSON.stringify(v)); continue; }
    const osoby = (v.osoby ?? []).map((k) => byK[k]?.slug).filter(Boolean);
    const u = { kdy, datum: v.datum ?? z.date, nadpis: v.nadpis, text: v.text ?? '', osoby: osoby.length ? osoby : z?.people ?? [], zapis: z?.key ?? null, vybrana: true };
    if (z && !vybrane.has(z.key)) vybrane.set(z.key, u); else vlastni.push(u);
  }
  const zZapisu = recordList.filter((z) => vybrane.has(z.key) || (z.kind !== 'I' && datum(z.date)))
    .map((z) => vybrane.get(z.key) ?? { kdy: datum(z.date), datum: z.date, nadpis: z.title, text: z.summary, osoby: z.people, zapis: z.key, vybrana: false });
  const udalosti = [...zZapisu, ...vlastni].sort((a, b) => klic(a) - klic(b));
  for (const u of udalosti)
    u.rody = [...new Set(u.osoby.flatMap((s) => [people[s]?.line, ...(people[s]?.also ?? []).map((a) => a.line)]).filter(Boolean))];
  return { udalosti, chyby };
}
