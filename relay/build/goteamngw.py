from goteaml import line
def mutex(s):
 t=line(s)
 assert t[0]==t[-1]=='"' and '`' not in t
 return 'echo(`'+t[1:-1]+'`);\n'
def jsop(s):
 t=line(s)
 assert '"' not in t
 return '"'+t+'"\n'
wrap={'mutex':mutex,'jsop':jsop}
labels={'mutex':['Mutex','caelondev/mutex'],'jsop':['JSOP','JunNishimura/JSOP']}
def register(reg):
 for n,src in [('mutex','var mut i = 6; i *= 7; echo(i);'),('jsop','{"command":{"symbol":"*","args":[6,7]}}')]:
  reg(n,'goteamngw'+n,[],[(src+'\n','42\n'),(wrap[n]('"abc"\n' if n=='mutex' else 'abc\n'),'"abc"\n' if n=='mutex' else 'abc\n')],'github.com/'+labels[n][1])
def willet(s):
 import teamjsminen
 return teamjsminen.willet_single(s).replace(chr(96),r'\u0060')
