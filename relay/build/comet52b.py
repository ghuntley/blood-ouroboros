import json
def call(op,*args):return dict(operator=op,arguments=args)
def code(x):return json.dumps(x,separators=(',',':'),ensure_ascii=False)+'\n'
def jasp(s):
 assert s.endswith('\n')
 return code(call('display',call('+',dict(operator='quote',value=s[:1]),dict(operator='quote',value=s[1:-1]))))
wrap={'jasp':jasp}
labels={'jasp':['Jasp','Original lexical JSON interpreter / CPython WASI']}
fact={'operator':'lambda','arguments':['n'],'body':{'operator':'if','predicate':call('=','$n',0),'then':1,'else':call('*','$n',call('f',call('-','$n',1)))}}
controls=[(code([dict(operator='define',name='f',value=fact),call('display',call('f',6))]),'720\n'),(code([dict(operator='define',name='v',value=6),dict(operator='set!',name='v',value=call('*','$v',7)),call('display','$v')]),'42\n'),(jasp('$hello "x"\nZ\n'),'$hello "x"\nZ\n')]
negative=code(call('display','$missing'))
def register(reg):
 reg('jasp','python',['-B','/tools/comet52b/run.py'],controls,'github.com/TurtleKitty/Jasp/tree/b78d210b6fabc05f2a71ba4458ea00002de7a0f5')
