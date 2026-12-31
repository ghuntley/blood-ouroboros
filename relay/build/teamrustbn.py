from json import dumps
def q(s):return dumps(s,ensure_ascii=False)
def gx(s):
 assert s.endswith('\n') and '{' not in s
 return 'agent "relay" { when started { say '+q(s[:-1])+' } }\n'
wrap={'gx':gx,'diatom':lambda s:'print('+q(s)+')'}
labels={'gx':['GX','gxlang'],'diatom':['Diatom','diatom']}
def register(reg):
 reg('gx','teamrustbn',['gx'],[('agent "relay" { when started { say 6*7 } }','42\n'),(gx('Hi\n'),'Hi\n')],'github.com/elgrhy/gx')
 reg('diatom','teamrustbn',['diatom'],[('print(6*7)','42'),('print("Hi")','Hi')],'github.com/diatom-lang/diatom')
