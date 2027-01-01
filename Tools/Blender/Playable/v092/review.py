"""Reconcile the 31 legacy samples with new static mesh and bypass tests."""
import csv,json
from pathlib import Path
out=Path('docs/v092')
prev=json.loads(Path('docs/v086/testy/vysledky.json').read_text())['runtime_findings']
new=json.loads((out/'vysledky.json').read_text())['runtime_findings']
audit={(r['type'],r['id']) for r in new}
notes={
 2536:('terén','Okraj zeleně a přístup ve Vrbové. U konce přechod na polygon. Ruční kontrola výšky vstupu chybí.'),
 2681:('napojení','Osa končí uvnitř RÚIAN 14544661. Pěší vedení končí před Sokolovnou, obvodová stěna zůstává.'),
 2690:('obchozí trasa','Lavička s výsadbou ve stínu domu. Zachován mobiliář, trasa po volné straně.'),
 2797:('terén','Spád k nádraží je i ve statické síti chodníku, ve stínu stromů. Ověřit schody, do té doby nezarovnávat.'),
 2804:('pod prahem','Při opakovaném vzorkování v RC a po sjednocení pod 0,30 m.'),
 2930:('pod prahem','Při opakovaném vzorkování v RC a po sjednocení pod 0,30 m.'),
 3066:('obchozí trasa','V masce i v modelu je sloup u chodníku. Krátká odchylka pěší trasy.'),
 3140:('obchozí trasa','Kmen a lem výsadby u zebry. Trasa kolem stromu, vyžaduje kontrolu pohybu u vozovky.'),
}
for i in [3156,3157]:
 notes[i]=('obchozí trasa','Osa vede asi 0,4 m od stěny RÚIAN 14544555. Společná odchylka po volné straně. Prověřit šířku u kraje komunikace.')
for i in [2714,2717,2719,2720]:
 notes[i]=('svah','Nezpevněná cesta ve výrazném spádu. Více souvislých vzorků, bez prokázaného schodu. Ověřit sklon v terénu.')
for i in [2619,2620,2621]:
 notes[i]=('lávka','Průmět lávky protíná terén a kolejiště. Vzorek v úrovni země nevypovídá o průchodu lávkou ve výšce −7,55 m.')
for i in [2625,2626,2627,2628,2698,2699,3310,3311,3312,3313,3314,3315,3316]:
 notes[i]=('výtah','Osa u výtahu nebo uvnitř šachty. Pevná maska ponechána. Ověřeno ovládání kabiny z obou prahů.')
assert len(prev)==31
with (out/'revize.csv').open('w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['osa','typ','x','z','opakováno','zařazení','zjištění'])
 for r in prev:
  i=int(r['id'][4:])
  w.writerow([i,r['type'],r['x'],r['z'],'ano' if (r['type'],r['id']) in audit else 'ne',*notes[i]])
assert not audit-{(r['type'],r['id']) for r in prev}
