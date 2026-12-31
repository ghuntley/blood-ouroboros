from goteaml import line
from json import dumps
def hausalang(s):
 assert '"' not in s and '\n' not in s and not s.endswith(chr(92))
 return 'rubuta "'+s+'"\n'
def zpx(s):
 t=dumps(line(s),ensure_ascii=False)
 return 'print('+t.replace('${',chr(92)+'${')+')\n'
def flolang(s):
 t=line(s)
 assert '\n' not in t and '\r' not in t and chr(92) not in t
 return 'print('+dumps(t,ensure_ascii=False)+')\n'
wrap={'hausalang':hausalang,'zpx':zpx,'flolang':flolang}
labels={'hausalang':['Hausalang','mnura361234-ship-it/hausalang'],'zpx':['Zpx','M-2000-0/ZPX'],'flolang':['FloLang','ftobler/flolang']}
def register(reg):
 for n,f,t in [('hausalang','hrun','rubuta 6 * 7'),('zpx','zrun','print(6 * 7)'),('flolang','frun','print(6 * 7)')]:
  p='abc' if n=='hausalang' else 'a"b\n'
  reg(n,'python',['-B','/tools/goteamfh/'+f+'.py'],[(t,'42' if n=='hausalang' else '42\n'),(wrap[n](p),p)],'github.com/'+labels[n][1])
def pseudolang(s):
 from goteamfg import pseudolang as original
 return line(original(s)).replace('"',"'")
