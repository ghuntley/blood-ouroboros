from json import dumps
def line(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return s[:-1]
def derp(s):
 assert ':' not in s
 return 'ou:'+line(s)+':\n'
def nova(s):
 return 'out: "'+line(s)+'"\n'
def luacode(s):
 return 'print('+dumps(line(s),ensure_ascii=False)+')\n'
def lorth(s):
 return dumps(line(s),ensure_ascii=False)+' print\n'
wrap={'nova':nova,'derplang':derp,'erde':luacode,'mooncake':luacode,'lorth':lorth}
rows=[('nova','Nova','oberondart/Nova','let x: add 6 36\nout x\n'),('derplang','Derplang','jessefromearth/derplang','mu:x:6:7:ou:x:\n'),('erde','Erde','erde-lang/erde','local function twice(n) { return n*2 } print(twice(21))'),('mooncake','Mooncake','lalawue/mooncake','fn twice(n) { return n*2 } print(twice(21))'),('lorth','Lorth','sty00A4/lorth','6 7 * print')]
labels={n:[label,repo] for n,label,repo,t in rows}
def register(reg):
 for n,label,repo,t in rows:
  reg(n,'lua',['/tools/teamluaa/'+n+'.lua'],[(t,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+repo)
def erde(s):
 return "print('"+line(s).replace(chr(92),chr(92)*2).replace("'",chr(92)+"'")+"')\n"
wrap['erde']=erde
