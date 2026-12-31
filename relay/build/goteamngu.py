from goteaml import line
from json import dumps
def flinttx(s):
 return 'func main(): Void { print('+dumps(line(s),ensure_ascii=False)+') }\n'
def boq(s):
 t=line(s)
 assert '"' not in t
 return 'print("'+t+'");\n'
def deepexpr(s):
 t=line(s)
 assert '\r' not in t
 t=t.replace('%','%%').replace('"','%[1]c').replace('`','%[2]c')
 return 'sprintf(`'+t+'`,34,96)\n'
wrap={'flinttx':flinttx,'boq':boq}
labels={'flinttx':['Flint (Toxice)','Toxice/Flint'],'boq':['Boq','bosley/boq']}
def register(reg):
 for n,src in [('flinttx','func main(): Void { print(6 * 7) }'),('boq','let mul = func(x) { return x * 7; }; print(mul(6));')]:
  reg(n,'goteamngu'+n,[],[(src+'\n','42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
