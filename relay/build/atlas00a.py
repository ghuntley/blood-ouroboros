import json
def program(*words):
    return json.dumps({'sequence':[{'wd-name':name, **{'arg'+str(i):x for i,x in enumerate(args,1)}} for name,*args in words]},separators=(',',':'),ensure_ascii=False)
def encode(s):
    return program(('SETVAR','PRNT-OUT-DT',s),('PRNT',),('EXIT',0))
wrap={'jsonseq':encode}
labels={'jsonseq':['JSONseq','sequence VM subset / CPython WASI']}
controls=[
(program(('SETVAR','x',6),('SETVAR','y',7),('MUL','x','y','PRNT-OUT-DT'),('PRNT',)),'42'),
(program(('SETVAR','x',15),('SETVAR','y',3),('SUB','x','y','z'),('DIV','z','y','n'),('ADD','n','y','PRNT-OUT-DT'),('PRNT',)),'7'),
(program(('JUMP',2),('PRNT','wrong'),('PRNT','right'),('EXIT',0),('PRNT','wrong')),'right'),
(program(('SETVAR','a',1),('SETVAR','b',2),('ASSERT','a','b','gr',[{'wd-name':'PRNT','arg1':'bad'}]),('ASSERT','a','b','ls',[{'wd-name':'PRNT','arg1':'yes'}])),'yes')]
def register(reg):
    reg('jsonseq','python',['-B','/tools/atlas00a/jsonseq.py'],controls,'esolangs.org/w/index.php?title=JSONseq&oldid=121276')
