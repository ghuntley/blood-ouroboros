from json import dumps
from goteaml import line
def cupcake(s):
 t=line(s)
 assert '\r' not in t
 return 'show('+dumps(t,ensure_ascii=False).replace('{',chr(92)+'{')+')\n'
def liftoff(s):
 return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
def rattled(s):
 t=line(s)
 tail=''
 for i,(code,n) in enumerate([(92,4096),(92,256),(92,16),(92,4),(92,1),(123,1),(34,1)]):
  old=chr(code)*n
  if old not in t:continue
  marker='~r'+str(i)+'~'
  assert marker not in t
  t=t.replace(old,marker)
  tail+='.replace("'+marker+'",chr('+str(code)+')*'+str(n)+')'
 return 'pr """'+t+'"""'+tail+'\n'
wrap={'cupcake':cupcake,'liftoff':liftoff,'rattled':rattled}
labels={'cupcake':['Cupcake','cupcake-lang/cupcake'],'liftoff':['Liftoff','jo3-l/liftoff'],'rattled':['Rattled','JaredScar/Rattled']}
def register(reg):
 for n,f,t in [('cupcake','crun','show(6 * 7)'),('liftoff','lrun','print(mul(6, 7));'),('rattled','rrun','pr 6 * 7')]:
  reg(n,'python',['-B','/tools/goteamew/'+f+'.py'],[(t,'42\n'),(wrap[n]('a"b\nc{a}\n'),'a"b\nc{a}\n')],'github.com/'+labels[n][1])
