from json import dumps
from goteaml import line
def gisp(s): return 'display('+dumps(s,ensure_ascii=False)+')\n'
def jirachi(s):return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
def gokid(s):
 t=line(s)
 assert '"' not in t
 return 'print("'+t+'");\n'
def gad(s):
 t=line(s)
 assert 'zzNgL34zz' not in t and 'zzNgL96zz' not in t
 expr='`'+t.replace('"','zzNgL34zz').replace('`','zzNgL96zz')+'`'
 for k in (34,96):expr='(/zzNgL'+str(k)+'zz/).replace('+expr+',str(char('+str(k)+')))'
 return 'println('+expr+')\n'
wrap={'gisp':gisp,'jirachi':jirachi,'gokid':gokid}
labels={'gisp':['Gisp','sergev/gisp'],'jirachi':['Jirachi','IfanTsai/jirachi'],'gokid':['GoKid','xspoilt-dev/gokid']}
def register(reg):
 for n,src in [('gisp','func main() {\n var total = 40\n while total < 42 {\n total++\n }\n display(total)\n newline()\n}\nmain()'),('jirachi','add = fun(a, b) -> a + b\nprintln(add(6,36))'),('gokid','const x = 6; let mul = function(a) { return a * 7; }; print(mul(x));')]:
  reg(n,'goteamngl'+n,[],[(src+'\n','42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
