import json
def encode(s):
 return 'PrintString('+json.dumps(s,ensure_ascii=False)+');\n'
wrap={'madlad':encode}
labels={'madlad':['MadLad','MadLad variables, conditional and loop subset / CPython WASI']}
controls=[('WHATEVER a = 3; WHATEVER b = "ahhhh"; BUTWHATFUCKINGIF (a < 5) { PrintString(b); } WHATTHEFUCKELSE { PrintString("no"); }','ahhhh'),('WHATEVER x = 0; DOTHETHING (x < 5) { BUTWHATFUCKINGIF (x % 2 == 0) { PrintString("Y"); } WHATTHEFUCKELSE { PrintString("N"); } x = x + 1; }','YNYNY'),('WHATEVER a = NO; BUTWHATFUCKINGIF (a || FINE) { PrintString("a" + "b"); }','ab'),(encode('x\\y"\n'),'x\\y"\n')]
def register(reg):
 reg('madlad','python',['-B','/tools/comet23a.py'],controls,'esolangs.org/w/index.php?title=MadLad&oldid=92284')
