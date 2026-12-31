def computerdeutsch(s):
 assert s.isascii() and '\r' not in s and '\x00' not in s
 return 'Druck „'+s.replace('\n','”.\nDruck 10.\nDruck „')+'”.\nTschüss!\n'
labels={'computerdeutsch':['Computerdeutsch','Local grammatical-case and list evaluator / CPython WASI']}
wrap={'computerdeutsch':computerdeutsch}
def register(reg):
 reg('computerdeutsch','python',['-B','/tools/orbit35c/deutsch.py'],[
 ('Der Start ist immer 6.\nDer Wert ist neu.\nBerechne dem Wert den Start mal 7.\nDruck den Wert wie eine Nummer.\nTschüss!','42'),
 ('Die männliche Nummeren sind 65, 66, und 67.\nDruck die Nummeren.\nTschüss!','ABC'),
 ('Der Code ist 64.\nErhöh den Code.\nDruck ihn.\nTschüss!','A'),
 ('Berechne 9 modul 4.\nDruck ihn wie eine Nummer.\nTschüss!','1'),
 (computerdeutsch('Hallo, Welt!\nA.B.'),'Hallo, Welt!\nA.B.')],'esolangs.org/w/index.php?title=Computerdeutsch&oldid=206623')
bad=['Der X ist immer 3.\nDer X ist 4.\nTschüss!', 'Der a ist 4.\nTschüss!', 'Druck 65.']
payload='abc "\nB!{}\\[]\t'
