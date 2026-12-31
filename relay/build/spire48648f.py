import json
def emit(s):
 assert s.endswith('\n') and s.isascii() and '\n' not in s[:-1]
 return 'say '+json.dumps(s[:-1])+'\n' 
wrap={'geah':emit}
labels={'geah':['GEAH','Variables, bitwise logic and early termination subset / QuickJS']}
def register(reg):
 reg('geah','qjs',['--std','--script','/tools/spire48648f.js'],controls,'esolangs.org/wiki/GEAH')
controls=[('let x\nam x 7\nand x 6\nsay x', '6\n'), ('am a "abc"\ngreen a', 'cba\n'), ('let k\nam k 2\nwould k\nsee k', '-1\n')]
negative='say missing'
