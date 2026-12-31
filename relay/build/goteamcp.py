from goteaml import line
from json import dumps
def dune(s):
 return 'fmt.println('+dumps(line(s),ensure_ascii=False).replace(chr(96),r'\x60')+') \n'
def hack(s):
 assert s.endswith(' \n') and chr(96) not in s
 return 'print('+chr(96)+s[:-2]+chr(96)+')\n'
wrap={'dunelang':dune,'hackgc':hack}
labels={'dunelang':['Dune','isgasho/dune-1'],'hackgc':['HackLang (macbinn)','gfaff/hacklang']}
def register(reg):
 reg('dunelang','goteamcpdunelang',[],[('fmt.println(6*7)','42\n'),(dune('abc\n'),'abc\n')],'github.com/isgasho/dune-1')
 reg('hackgc','goteamcphackgc',[],[('a = `hello`\nprint(a.upper())','HELLO \n'),(hack('abc \n'),'abc \n')],'github.com/gfaff/hacklang')
