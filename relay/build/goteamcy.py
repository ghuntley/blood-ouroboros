from goteaml import line
from json import dumps
def yarik(s):
 parts=["'"+dumps(t,ensure_ascii=False)[1:-1].replace("'","\\'")+"'" for t in line(s).split('"')]
 return 'print('+'+unicodetostr(34)+'.join(parts)+')\n'
def tableman(s):
 assert '"' not in s
 return '{ @source="'+line(s)+'"; @source }'
wrap={'tableman':tableman}
labels={'tableman':['Tableman','wingerjc/tableman-golang']}
def register(reg):
 reg('tableman','goteamcytableman',[],[('{ sum(35,7) }','42\n'),(tableman('abc\n'),'abc\n')],'github.com/wingerjc/tableman-golang')
from goteamcd import single
def dune(s):return 'fmt.print('+single(s+'\n').replace("{",r"\x7b").replace("}",r"\x7d").replace(chr(96),r'\x60')+')\n'
