import json
def cduce(s):
 assert s.endswith('\n') and not any(ord(c)<32 and c not in '\n\t\r' for c in s)
 return 'let (a,b) = ('+json.dumps(s[:1],ensure_ascii=False)+','+json.dumps(s[1:],ensure_ascii=False)+')\nlet [] = print (a @ b)\n'
wrap={'cduce':cduce}
labels={'cduce':['Cduce','Original CDuce pair and sequence expressions / CPython WASI']}
controls=[('let (x,(y,z)) = ("A",("B","C"))\nlet [] = print (z @ x @ y)\n','CAB'),('let a : String = "Hello"\nlet b = a @ "!"\nlet [] = print (b @ b)\n','Hello!Hello!'),(cduce('A\\x"y"\nB\n'),'A\\x"y"\nB\n')]
def register(reg):
 reg('cduce','python',['-B','/tools/orbit59b/run.py'],controls,'www.cduce.org/examples.html')
