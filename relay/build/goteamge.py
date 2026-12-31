from goteaml import line
from json import dumps
def osaka(s):return 'Say('+dumps(line(s),ensure_ascii=False)+');\n'
def valolang(s):
 assert not any(c in line(s) for c in ('"','{','}','\n'))
 return 'print("'+line(s)+'")\n'
def rex(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'u0022')
 for c in ("'",'{','}'):
  t=t.replace(c,chr(92)+'u%04x'%ord(c))
 return "rex.show('"+t+"')\n"
wrap={'osakapy':osaka,'valolang':valolang}
labels={'osakapy':['Osaka Lang','GeorgeBushfan/Azudaioh-Osakaprogramminglanguage'],'valolang':['Valolang','tommiseppanen/valolang']}
def register(reg):
 for n,f,t in [('osakapy','o','Say(6 * 7);'),('valolang','v','int n = 6\nprint(n * 7)')]:
  reg(n,'python',['-B','/tools/goteamge/'+f+'.py'],[(t,'42\n'),(wrap[n]('a b\n'),'a b\n')],'github.com/'+labels[n][1])
