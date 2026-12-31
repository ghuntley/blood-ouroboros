import json
def pcastl(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1])+')\n'
wrap={'pcastl':pcastl}
labels={'pcastl':['PCASTL','Original PCASTL C-style counted loops and R-style function subset / CPython WASI']}
controls=[('for (i = 1; i < 4; i++) print(i)','1\n2\n3\n'),('a = function()\n{\nprint("here")\n}\na()\na()','here\nhere\n'),('x = 8\nx++\nprint(x)','9\n'),(pcastl('hi\nthere\n'),'hi\nthere\n')]
negative='oops()'
def register(reg):reg('pcastl','python',['-B','/tools/spire48652e/run.py'],controls,'en.wikipedia.org/wiki/PCASTL')
