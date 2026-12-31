from json import dumps
from goteamh import safe
from goteaml import line
def aslang(s):
 assert '"' not in s
 return 'print("'+line(s)+'");\n'
def defunct(s):
 return '_[@print]['+''.join(('~' if c in ' \t\n_[]{}~' else '')+c for c in line(s)).replace('~_~_INSERT~_TABLE~_~_', '__INSERT_TABLE__')+']\n'
wrap={
 'littlelang':lambda s:'print('+dumps(line(s),ensure_ascii=False)+')\n',
 'dustlang':lambda s:safe(s)+'\n',
 'aslang':aslang,
 'defunct':defunct,
}
rows=[
 ('littlelang','littlelang','benhoyt/littlelang',('print(6*7)','42\n')),
 ('dustlang','Dust Lang','shellyln/dust-lang',('let x=6;x*7','42')),
 ('aslang','As','lczm/as',('print(6*7);','42\n')),
 ('defunct','defunct','superloach/defunct-old',('_[@print][a~ ~]b]','a ]b\n')),
]
labels={n:[name,impl] for n,name,impl,*_ in rows}
def register(reg):
 for n,_,url,a in rows:reg(n,'goteamp'+n,[],[a,(wrap[n]('abc\n'),'abc\n')],'github.com/'+url)
