from json import dumps
from goteaml import line
def rattled(s):
 from goteamez import rattled as original
 t=original(s)
 assert "'"*3 not in t
 return t.replace('"',"'")
def body(s):
 t=dumps(line(s),ensure_ascii=True)[1:-1]
 return "'"+t.replace(chr(92)+'"',chr(92)+'u0022').replace("'",chr(92)+'u0027')+"'"
def babalang(s):return 'print('+body(s)+');\n'
def talon(s):return 'print('+body(s)+')\n'
def mar(s):
 assert '"' not in s and chr(92) not in s
 return 'print("'+line(s)+'")\n'
def hixa(s):
 assert '"' not in s
 return 'print_kora("'+line(s)+'");\n'
def bongscript(s):
 assert '"' not in s
 return 'kaj shuru lekho ("'+line(s)+'"); kaj shesh\n'
def jonaslang(s):
 assert '```' not in s and not line(s).endswith('`')
 return 'def main()\n    print(```'+line(s)+'```)\n'
wrap={'mar':mar,'hixa':hixa,'bongscript':bongscript,'jonaslang':jonaslang}
labels={'mar':['Mar','laradeaque/mar-lang'],'hixa':['Hixa','latenightai/Hixa'],'bongscript':['BongScript','banik000/BongScript'],'jonaslang':['Simple Toy Language','JonasLoos/simple-toy-language']}
def register(reg):
 for n,f,t in [('mar','mrun','print(6 * 7)'),('hixa','hrun','print_kora(6 * 7);'),('bongscript','brun','kaj shuru lekho (6 * 7); kaj shesh'),('jonaslang','srun','def main()\n    print(add(37, 5))')]:
  reg(n,'python',['-B','/tools/goteamfa/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
