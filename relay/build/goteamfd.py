from goteaml import line
from json import dumps
def snarklang(s):
 assert '"' not in s and chr(0) not in s
 return 'obviously "'+line(s)+'";\n'
def seshat(s):return 'print('+dumps(line(s),ensure_ascii=False)+');\n'
def memesis(s):
 t=dumps(line(s),ensure_ascii=False)
 assert chr(13) not in s
 return 'wow '+t.replace('{',chr(92)+'{').replace('}',chr(92)+'}')+'\n'
wrap={'snarklang':snarklang,'seshat':seshat,'memesis':memesis}
labels={'snarklang':['SnarkLang','arpansanap1-stack/Snark-Lang'],'seshat':['Seshat','Horus-Hands-h2c/seshat'],'memesis':['Memesis','tasdongyro/memesis']}
def register(reg):
 for n,f,t in [('snarklang','nrun','obviously 6 * 7;'),('seshat','srun','print(6 * 7);'),('memesis','mrun','wow 6 * 7')]:
  reg(n,'python',['-B','/tools/goteamfd/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
def choobin(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1]
 return "say '"+t.replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')+"'\n"
