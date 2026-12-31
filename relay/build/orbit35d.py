import json
def fortob(s):
 assert s.isascii() and (not s or s.strip(' \t\r')==s)
 lines=s.split('\n')
 assert all(line.strip(' \t\r')==line for line in lines)
 return ''.join(json.dumps(line)+'.println;\n' for line in lines[:-1])+(json.dumps(lines[-1])+'.print;\n' if lines[-1] else '')
wrap={'fortob':fortob}
labels={'fortob':['Fortob','Local recursive readcom evaluator / CPython WASI']}
def register(reg):
 reg('fortob','python',['-B','/tools/orbit35d/fortob.py'],[
 ("'2*'3+'4\\\\p;",'14\n'),
 ("$x='6\\;$x*'7\\p;",'42\n'),
 ('"A"+_+"B"\\\\.print;','A B'),
 ("'1 0-'4-'2\\\\p;",'8\n'),
 ('"hello".println;','hello\n'),
 (fortob('hi, "friend"\\n\nbye'),'hi, "friend"\\n\nbye')],'github.com/fergusq/fortob/tree/b0a255ec915b38d46caf6daa0e0e26bc846e4459')
payload='Hello "World"\\\\\n;{}[]'
bad=['.print;','"oops','$notset p;']
