from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def azullang(s):return 'ⵙⵙⵓⴼⵖ('+q(s)+')\n'
def fairbear(s):return 'print '+q(s).replace('{',chr(92)+'{').replace('}',chr(92)+'}')+'\n'
def hairpin(s):
 t=dumps(s,ensure_ascii=False)[1:-1].replace(chr(92)+'"','"').replace("'",chr(92)+"'")
 return "'"+t+"' print\n"
def renixx(s):
 t=line(s)
 tail=''
 for n in (1024,64,16,4,1):
  old=chr(92)*n
  if old not in t:continue
  marker='~RX'+str(n)+'~'
  assert marker not in t
  t=t.replace(old,marker)
  tail+='.replace("'+marker+'","'+chr(92)*2+'" * '+str(n)+')'
 return 'print('+dumps(t,ensure_ascii=False).replace('{',chr(92)+'{')+tail+')\n'
wrap={'azullang':azullang,'fairbear':fairbear,'hairpin':hairpin}
labels={'azullang':['AzulLang','GuidateTest/azullang'],'fairbear':['Fairbear','jacoding1/fairbear-lang'],'hairpin':['Hairpin','nikeke/hairpin']}
def register(reg):
 for n,f,t in [('azullang','arun','ⵙⵙⵓⴼⵖ(6 * 7)'),('fairbear','frun','print 6 * 7'),('hairpin','hrun','6 7 * print')]:
  reg(n,'python',['-B','/tools/goteamfn/'+f+'.py'],[(t,'42' if n=='hairpin' else '42\n'),(wrap[n]('a"b\nc\n'),'a"b\nc\n')],'github.com/'+labels[n][1])
