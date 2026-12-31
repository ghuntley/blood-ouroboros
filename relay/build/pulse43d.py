import json
def kex(s):
 assert s.endswith('\n') and '${' not in s and s.isascii()
 return 'main do\n  IO.printLine('+json.dumps(s[:-1])+')\nend\n'
wrap={'kex43':kex}
labels={'kex43':['Kex','Local Kex immutable functions and UFCS subset / CPython WASI']}
controls=[('let add(a,b) = a+b\nmain do\nIO.printLine(add(4,5))\nend','9\n'),('let twice(n) = n*2\nmain do\nlet x = 7\nIO.printLine(x.twice)\nend','14\n'),('main do\nlet name = "Kex"\nIO.printLine("Hello ${name}")\nend','Hello Kex\n'),(kex('a"b\\c\n'),'a"b\\c\n')]
def register(reg):reg('kex43','python',['-B','/tools/pulse43d/kex.py'],controls,'rosettacode.org/wiki/Category:Kex')
