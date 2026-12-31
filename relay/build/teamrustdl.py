from json import dumps
def tstnt(s):
 assert s.endswith('\n')
 return 'do main { print('+dumps(s[:-1],ensure_ascii=False).replace('{','"+"{"+"')+') }\n'
wrap={'tstnt':tstnt}
labels={'tstnt':['TSTNT','tstnt-lang/tstnt']}
def register(reg):
 reg('tstnt','teamrustdl',[],[('do main { print(6*8) }','48\n'),('do main { print("Hi") }','Hi\n'),('do main { print("a"+"{"+"b}") }','a{b}\n')],'github.com/tstnt-lang/tstnt')
