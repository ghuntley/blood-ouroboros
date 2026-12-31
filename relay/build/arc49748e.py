import json
def emit(s):
 assert s.endswith('\n')
 assert '|' not in s
 return '«“'+s+'”|[0|0]»\n'
wrap={'encircle48':emit}
labels={'encircle48':['Encircle','Bracket expressions, mutable counters and string bindings subset / QuickJS']}
def register(reg):
 reg('encircle48','qjs',['--std','--script','/tools/arc49748e.js'],controls,'esolangs.org/wiki/Encircle')
controls=[('([1|0]|[4|0])([1|0]|[2|0])«([1|0])|[0|0]»', '6'), ('“«[2|0]»|“text””««[2|0]»|[0|0]»', 'text'), ('«“ok”|¡[1|0]!»', 'ok')]
negative='«“open”|[0|0]'
