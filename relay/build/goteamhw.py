from goteaml import line
def sandpl(s):
 assert '"' not in s
 return 'stdio.logln("'+line(s)+'");\n'
wrap={'sandpl':sandpl}
labels={'sandpl':['Sand','BenDev3-main/Sand-PL']}
def register(reg):
 reg('sandpl','goteamhwsandpl',[],[('var x = 42; stdio.logln(x);','42\n'),('var name = "user"; stdio.logln(name);','user\n'),(sandpl('a b\n'),'a b\n')],'github.com/BenDev3-main/Sand-PL')

import goteamhv, goteamck
def sand_encoded(s):
 y=goteamck.Encoded(sandpl(s))
 y.wumbo=s
 return y
def hangul(s):
 base=goteamhv.hangul(s.wumbo)
 assert base.startswith('출력(') and base.endswith(')\n')
 return "출력('stdio.logln(\\x22'+("+base[3:-2]+")+'\\x22);')\n"
wrap['sandpl']=sand_encoded
