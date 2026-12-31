from goteaml import line
from json import dumps
def pseudolang(s):
 t=line(s)
 undo=[]
 for code,n in [(92,1024),(92,64),(92,16),(92,4),(92,1),(34,1),(39,1),(123,1),(125,1),(10,1),(32,2),(9,1)]:
  old=chr(code)*n
  if old not in t:continue
  marker='~p'+str(code)+'X'+str(n)+'~'
  assert marker not in t
  t=t.replace(old,marker)
  undo.append((marker,code,n))
 t='"'+t+'"'
 for m,c,n in undo:t='replace('+t+',"'+m+'",chr('+str(c)+')*'+str(n)+')'
 return 'print '+t+'\n'
def sauravcode(s):return 'print '+dumps(line(s),ensure_ascii=False)+'\n'
def invenio(s):return 'vacio main() { imprimir('+dumps(s,ensure_ascii=False)+'); }\n'
wrap={'pseudolang':pseudolang,'sauravcode':sauravcode,'invenio':invenio}
labels={'pseudolang':['Pseudo','sanayvarghese/pseudolang'],'sauravcode':['Sauravcode','sauravbhattacharya001/sauravcode'],'invenio':['InvenioLang','pcruzcr/invenio-lang']}
def register(reg):
 for n,f,t in [('pseudolang','prun','print 6 * 7'),('sauravcode','srun','print 6 * 7'),('invenio','irun','vacio main() { entero x = 6; imprimir(x * 7); }')]:
  reg(n,'python',['-B','/tools/goteamfg/'+f+'.py'],[(t,'42' if n=='invenio' else '42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
