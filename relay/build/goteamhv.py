import goteamck
from goteaml import line
def wumbo(s):
 t=line(s)
 assert not any(x in t for x in ('(',')',"'",';','\n','int','out'))
 y=goteamck.Encoded("out('"+t+"');\n")
 y.encoded=s
 return y
def hangul(s):
 base=goteamck.hangul(s.encoded)
 assert base.startswith('출력(') and base.endswith(')\n')
 return "출력('out(\\x27'+("+base[3:-2]+")+'\\x27);')\n"
wrap={'wumbo':wumbo}
labels={'wumbo':['Wumbo','techsprinx/wumbo']}
def register(reg):
 reg('wumbo','goteamhvwumbo',[],[("int a = 42;out( a);","42\n"),("int b = 15;\nout( b);\nout('ok');","15\nok\n"),(wumbo('a b\n'),'a b\n')],'github.com/techsprinx/wumbo')
