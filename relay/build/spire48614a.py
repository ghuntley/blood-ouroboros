import json
def prog(s):return '@mode(host.scripted)\n'+s+'\n'
def emit(s):
 assert s.endswith('\n') and s.isascii()
 return prog('println('+json.dumps(s[:-1])+');')
labels={'loup':['Loup','Independent Loup scripted-mode integer function interpreter / CPython WASI']}
wrap={'loup':emit}
controls=[(prog('func fact(n: int): int { if (n <= 1) { return 1 } return n * fact(n - 1) } println(fact(5));'),'120\n'),
(prog('var i: int = 1 while (i <= 3) { println(i) i = i + 1 }'),'1\n2\n3\n'),
(prog('var n: int = 7 n = n * 6 println(n)'),'42\n'),
(emit('a"b\nline2\n'),'a"b\nline2\n')]
def register(reg):reg('loup','python',['-B','/tools/spire48614a/loup.py'],controls,'rosettacode.org/wiki/Factorial#Loup')
