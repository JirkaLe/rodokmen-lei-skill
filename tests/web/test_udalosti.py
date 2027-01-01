"""Test web/src/lib/udalosti.js (časová osa a „Život podle let“): čtení dat z faktů, přiřazení zápisů, vybrané události.
Z kořene repozitáře: python3 -I tests/web/test_udalosti.py
"""
import os, pathlib, subprocess, sys

JS = pathlib.Path(os.path.abspath("skills/rodokmen/template/web/src/lib/udalosti.js"))
KOD = """
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
const { datum, vek, vekText, zivot, casovaOsa } = await import('data:text/javascript;base64,' + readFileSync(process.argv[1]).toString('base64'));

assert.deepEqual(datum('14. 2. 1890'), { y: 1890, m: 2, d: 14, odhad: false });
assert.deepEqual(datum('3/1867'), { y: 1867, m: 3, d: 0, odhad: false });
assert.equal(datum('asi 1797').odhad, true);
assert.equal(datum('bez data'), null);
assert.equal(vek(datum('14. 2. 1890'), datum('13. 2. 1919')), 28);
assert.equal(vek(datum('1890'), datum('13. 2. 1919')), null);
assert.deepEqual([0, 1, 3, 5].map(vekText), ['do 1 roku', '1 rok', '3 roky', '5 let']);

const os = (slug, o) => ({ slug, sex: 'M', facts: [], records: [], children: [], also: [], line: 8, ...o });
const people = {
  otec: os('otec', { facts: ['* 31. 12. 1858 Holice čp. 1', 'kovář', '1500 zlatých věna', '1869 hospodář v čp. 16', 'bydliště (1870)',
    '× 1884 Holice, Anna Malá', '† asi 1921 Holice'], records: ['krest', 'svatba', 'krest_syna', 'svatba_syna', 'chybi'], children: ['syn'] }),
  syn: os('syn', { facts: ['* 14. 2. 1890 Holice'] }),
};
const z = (key, kind, date, p = ['otec']) => ({ key, kind, date, title: key, summary: '', people: p });
const recordList = [z('svatba_syna', 'O', '20. 6. 1919'), z('krest', 'N', '2. 1. 1859'), z('svatba', 'O', '5. 5. 1884'),
  z('krest_syna', 'N', '15. 2. 1890'), z('rejstrik', 'I', '1890'), z('bez_data', 'N', '')];
const records = Object.fromEntries(recordList.map((r) => [r.key, r]));
const { udalosti, ostatni } = zivot(people.otec, people, records);
assert.deepEqual(ostatni, ['kovář', '1500 zlatých věna', 'bydliště (1870)']);   // nic se neztratí
assert.deepEqual(udalosti.map((u) => [u.datum, u.typ, u.zapisy.join()]), [
  ['31. 12. 1858', 'Narození', 'krest'],            // křest až v novém roce
  ['1869', '', ''],
  ['1884', 'Sňatek', 'svatba'],
  ['14. 2. 1890', 'Narození syna', 'krest_syna'],   // křest dítěte není křest otce
  ['20. 6. 1919', '', 'svatba_syna'],               // sňatek dítěte není sňatek otce
  ['asi 1921', 'Úmrtí', ''],
]);
assert.equal(udalosti[0].text, 'Holice čp. 1');

const r = casovaOsa({ recordList, records, people, byK: { 16: people.otec }, osa: [
  { zapis: 'svatba', nadpis: 'Svatba', text: 'Text' }, { datum: '1855', osoby: [16, 999], nadpis: 'Cholera' },
  { zapis: 'neni', nadpis: 'Překlep' }, { zapis: 'krest' }, null] });
assert.deepEqual(r.udalosti.map((u) => u.nadpis), ['Cholera', 'krest', 'Svatba', 'krest_syna', 'svatba_syna']);   // bez rejstříku
assert.deepEqual(r.udalosti.map((u) => u.vybrana), [true, false, true, false, false]);
assert.deepEqual([r.udalosti[0].osoby, r.udalosti[0].rody, r.udalosti[2].osoby], [['otec'], [8], ['otec']]);
assert.equal(r.chyby.length, 3);
assert.equal(casovaOsa({ recordList: [], records: {}, people: {}, byK: {}, osa: undefined }).udalosti.length, 0);
"""
r = subprocess.run(["node", "--input-type=module", "-e", KOD, str(JS)], capture_output=True, text=True, encoding="utf-8")
if r.returncode:
    sys.exit(r.stderr)
print("OK")
