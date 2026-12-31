from json import dumps
def box(name,*ops):
 return '/- '+name+' ------\\\n'+''.join('| '+op+' |\n' for op in ops)+'\\-------------/\n'
def emit(s):return box('Main','print '+dumps(s),'exit')
wrap={'boxes':emit}
labels={'boxes':['Boxes','Boxes named calls, values, arithmetic, branching and stack subset / CPython WASI']}
negative=box('Main','get','exit')
def register(reg):
 reg('boxes','python',['-B','/tools/spire48655a/main.py'],[
 (box('Main','assign 6','openwith Times','print this','exit')+box('Times','multiply 7','return'),'42'),
 (box('Main','push 7','push 8','swap','get','println this','exit'),'7\n'),
 (box('Main','assign 3','openwith Loop','exit')+box('Loop','print this','decrease 1','if this is 0 open Stop')+box('Stop','exit'),'321'),
 (emit('a"b\nc'),'a"b\nc')],'esolangs.org/wiki/Boxes')
