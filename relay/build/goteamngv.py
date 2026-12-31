from goteaml import line
def lunarlogo(s):
 t=line(s)
 assert " ".join(t.split())==t and "] " not in t
 return 'print ['+t+']\n'
def uman(s):
 t=line(s)
 assert '"' not in t
 return '"'+t+'";\n'
def duskjac(s):
 t=line(s)
 assert "'" not in t and '\\n' not in t and '\\t' not in t
 return "println('"+t+"')\n"
def nesh(s):
 from json import dumps
 return 'print '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'nesh':nesh,'uman':uman,'duskjac':duskjac,'lunarlogo':lunarlogo}
labels={'nesh':['Nesh','thejamesnick/nesh'],'uman':['Uman','usamaroman/uman'],'duskjac':['Dusk','Jacobious52/Dusk-lang'],'lunarlogo':['Lunar Logo','felixp7/lunar-logo']}
def register(reg):
 for n,src in [('nesh','let x = 6\nprint x * 7'),('uman','создать x: число = 6; x*7;'),('duskjac','let f = |x| { x * 7 }\nprintln(f(6))'),('lunarlogo','print mul 6 7')]:
  reg(n,'goteamngv'+n,[],[(src+'\n','42\n'),(wrap[n]('abc def\n'),'abc def\n')],'github.com/'+labels[n][1])
def deepexpr(s):
 import goteamngu
 expr=goteamngu.deepexpr(s)
 assert expr.endswith(',34,96)\n')
 return expr[:-8].replace("'",'%[3]c').replace(chr(92),'%[4]c')+',34,96,39,92)\n'
def apl(s):
 return ",'"+s.replace("'","''").replace('"',"',(⎕UCS 34),'")+"'\n"
def checkmate(s):
 from json import dumps
 return 'str main() {\nreturn '+dumps(s,ensure_ascii=False)+'\n}\n'
