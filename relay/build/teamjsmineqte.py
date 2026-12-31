import json
def trest(s):
 assert s.endswith('\n')
 return 'печать('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'trest':trest}
labels={'trest':['Trest','poktweb/Trest / QuickJS']}
tests=[('функция twice(n){вернуть n*2} печать(twice(21))','42\n'),('пусть x=3; пока (x>0) { печать(x); x=x-1 }','3\n2\n1\n')]
def register(reg):
 reg('trest','qjs',['--std','--script','/tools/teamjsmineqte-trest.js'],tests,'github.com/poktweb/Trest/tree/46c33fe70f8f0e3529d11a603cce1524d7469bd6')
