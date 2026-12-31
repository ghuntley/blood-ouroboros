import json
def encode(s):
 escape={c:'\\u%04x'%c for c in [*range(32),*map(ord,'←→↑↓')]}
 escape[92]=chr(92)*2
 escape[34]=chr(92)+'"'
 text='"'+s.translate(escape)+'"'
 return 'out:'+text+'→end:<>\n'
wrap={'arrowey':encode}
labels={'arrowey':['Arrowey','Directional instruction paths and scalar expressions / CPython WASI']}
def register(reg):
 reg('arrowey','python',['-B','/tools/comet02b/arrowey.py'],[
 ('<foo>=6→out:<foo>•7→end:<>\n','42'),
 ('<nn>=2^5→<nn>=<nn>+5→out:<nn>%10→end:<>\n','7'),
 ('out:2↓\n     o\n     u\n     t\n     :\n     4\n     ↓\n     e\n     n\n     d\n     :\n     <\n     >\n','24'),
 (encode('α\n←→"\\'),'α\n←→"\\')],'https://github.com/yalpotuA/arrowey/tree/c76afd6036072ac672e295cd50365e4b58b42b5d')
