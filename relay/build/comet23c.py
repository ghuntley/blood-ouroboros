import json
def output(n):
 return '.output '+n+'(IO=file, filename="/dev/stdout")\n'
def encode(s):
 if not s.endswith('\n'):raise ValueError('one terminal newline required')
 return '.decl raw(x:symbol)\n.decl msg(x:symbol)\nraw('+json.dumps(s[:-1],ensure_ascii=False)+').\nmsg(X) :- raw(X).\n'+output('msg')
wrap={'souffle':encode}
labels={'souffle':['souffle','Soufflé recursive positive Datalog and relation output / CPython WASI']}
controls=[('''.decl edge(x:number,y:number)
.decl path(x:number,y:number)
edge(1,2). edge(2,3).
path(X,Y) :- edge(X,Y).
path(X,Z) :- path(X,Y), edge(Y,Z).
'''+output('path'),'1\t2\n1\t3\n2\t3\n'),('''.decl label(n:number,s:symbol)
.decl item(x:symbol)
label(1,"old"). label(2,"new").
item(X) :- label(2,X).
'''+output('item'),'new\n'),('.decl pair(x:number,y:number) pair(3,4). pair(3,4).\n'+output('pair'),'3\t4\n'),(encode('a"b\\c\n'),'a"b\\c\n')]
def register(reg):
 reg('souffle','python',['-B','/tools/comet23c.py'],controls,'souffle-lang.github.io/directives')
