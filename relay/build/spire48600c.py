def emit(s):
 assert s.endswith('\n') and '/' not in s
 return ''.join('!WT '+x+'\n' for x in s[:-1].split('\n'))
wrap={'revaver2pi':emit}
labels={'revaver2pi':['Revaver2pi','Reversible stack machine with integer accumulator / CPython WASI']}
bad=[b'!TEST',b'PP cat']
def register(reg):
 reg('revaver2pi','python',['-B','/tools/spire48600c/main.py'],[
 ('PP 72\nPP 2\nPP 2\nSUBS\n!WC #','H'),
 ('PP 15\nSWMS 3\nPP 4\nSWMS 3\nXOR 3\nSUBS\n!WN #','12'),
 ('TEL 7\n!WT no\nTEL 7\n!WT yes','yes\n'),
 ('IEDO\nNEG\n!WN #','-1')],'esolangs.org/wiki/Revaver2pi')
