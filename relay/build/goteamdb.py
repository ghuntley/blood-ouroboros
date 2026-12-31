from json import dumps
from goteaml import line
def hil(s):
 assert chr(36)+'{' not in s
 return chr(36)+'{'+dumps(s,ensure_ascii=False)+'}'
def trin(s):
 return 'fn main(){print('+dumps(s,ensure_ascii=False)+');}\n'
wrap={'trin':trin,'hil':hil}
labels={'trin':['Trin','macroadster/trin'],'hil':['HashiCorp Interpolation Language','hashicorp/hil']}
def register(reg):
 reg('trin','goteamdbtrin',[],[('fn main(){println(6*7);}','42\n'),(trin('abc\n'),'abc\n')],'github.com/macroadster/trin')
 reg('hil','goteamdbhil',[],[(chr(36)+'{6*7}','42'),(hil('abc\n'),'abc\n')],'github.com/hashicorp/hil')
def compact_golem(s):
 t=line(s)
 tail=''
 for a,b in [('~gq~','"'),('~ga~',"'"),('~gb~',chr(92)),('~gs~',' '),('~gf~','/'),('~gn~',chr(10)),('~gt~',chr(9))]:
  if b not in t:continue
  assert a not in t
  t=t.replace(b,a)
  tail+=".replace('"+a+"','"+chr(92)+"u{"+format(ord(b),'x')+"}')"
 return "println('"+t+"'"+tail+")\n"
def plain_dcdb(s):
 assert all(x not in line(s) for x in ['"',chr(9),chr(10),' ','//'])
 return 'echo '+s
