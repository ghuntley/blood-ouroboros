def indifferent(s):
 assert s.endswith('\n') and '"end"' not in s 
 return '"'+s+'"end"\n'
wrap={'indifferent':indifferent}
labels={'indifferent':['Indifferent','Original indexed control flow subset / CPython WASI']}
controls=[('!1?2!1 #1 $1 !2!1?1-!1 ?!1?0>{1 ]1 [1','21'),('!1?6!2 !1?42@2 ??0!6>{2 $2 }2 $6 [2','42'),(indifferent('hello\n'),'hello\n')]
negative='??1?0>{1 $1 [2'
def register(reg):
 reg('indifferent','python',['-B','/tools/pulse52c/run.py'],controls,'esolangs.org/wiki/Indifferent')
