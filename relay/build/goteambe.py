from goteaml import line
from json import dumps
def kolang(s):
 assert not any(c in s for c in '«»')
 return '«'+line(s).replace('{','{{').replace('}','}}')+'» بنویس\n'
wrap={'kolang':kolang,'rez':lambda s:'func main() { print('+dumps(line(s),ensure_ascii=False)+'); }\n'}
labels={'kolang':['Kolang','faralidev/kolang'],'rez':['Rez','the1Riddle/rez']}
def register(reg):
 for n,p in [('kolang','40+2 بنویس'),('rez','func main() { print(6*7); }')]:
  reg(n,'goteambe'+n,[],[(p,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
