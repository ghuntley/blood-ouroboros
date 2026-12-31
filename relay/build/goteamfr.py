from goteaml import line
from json import dumps
def silff(s):
 assert '"' not in s
 return 'print "'+line(s)+'";\n'
def khaton(s):
 t=dumps(line(s),ensure_ascii=False)[1:-1].replace(chr(92)+'"',chr(92)+'x22').replace("'",chr(92)+'x27')
 return "printty "+chr(92)+"''"+t+"'"+chr(92)+"'\n"
def embervs(s):return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'silff':silff,'khaton':khaton,'embervs':embervs}
labels={'silff':['SILFF','Santiago-Lopez-25/SILFF'],'khaton':['Khaton','e3e4e5hoi-star/Khaton'],'embervs':['Emberlang (Vansh4195)','Vansh4195/emberlang']}
def register(reg):
 for n,f,t in [('silff','s','var n = 6; print n * 7;'),('khaton','k','let x = 6\nlet y = 7\nmul product x y\nprintty product'),('embervs','e','let mul = fn(n) { return fn(x) { return x*n } } print(mul(6)(7))')]:
  reg(n,'python',['-B','/tools/goteamfr/'+f+'.py'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
