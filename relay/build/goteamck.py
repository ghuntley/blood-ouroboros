from goteaml import line
from json import dumps
import teamjsab
class Encoded(str):pass
def num(t):
 return ''.join(f'{ord(c)}π-{ord(c)} ' for c in t)
def numberscript(s):
 a,b=s.split(teamjsab.D)
 x=Encoded(num(a)+teamjsab.D+num(b)+'\n')
 x.source=s
 return x
def hangul(s):
 t=s.source
 assert t.startswith('print("') and t.endswith('")\n')
 expr=teamjsab.hangul(t[7:-3]+'\n')[3:-2]
 return ("""출력(('print("'+"""+expr+"""+'")\\n').replace(/./gs,c=>c.charCodeAt(0)+'π-'+c.charCodeAt(0)+' '))\n""").replace(chr(34),chr(92)+"x22")
def a0(s):
 assert '"' not in s
 return 'print("'+line(s)+'")\n'
def dynamic(d,n):
 t=''.join(map(teamjsab.emit,d))
 return num(t) if n=='numberscript' else t
def zen(s):return 'println('+dumps(line(s),ensure_ascii=False)+')\n'
wrap={'a0lang':a0,'numberscript':numberscript,'zenlanggo':zen}
labels={'a0lang':['A0','Mstr0A/a0-lang'],'numberscript':['Numberscript','louisbuchbinder/numberscript'],'zenlanggo':['Zen (Senither)','Senither/zen-lang']}
def register(reg):
 for n,p in [('a0lang','funky triple(x){return x*3}\nprint(triple(14))'),('zenlanggo','func triple(x){return x*3}\nprintln(triple(14));')]:
  reg(n,'goteamck'+n,[],[(p,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
 reg('numberscript','goteamcknumberscript',[],[('>10>50>52(π<)','42\n'),('65π+1π','AB')],'github.com/louisbuchbinder/numberscript')
def compact_funl(s):
 t=line(s)
 assert '@@QL@' not in t and '~Q' not in t
 t=t.replace('"','@@QL@').replace(chr(92),'~Q').replace("'","\\'").replace('\n','\\n').replace('\t','\\t')
 return "ns main\nmain = proc()\n import stdio\n import stdstr\n call(stdio.printline call(stdstr.replace call(stdstr.replace '"+t+"' '@@QL@' sprintf('%c' 34)) '~Q' sprintf('%c' 92)))\nend\nendns\n"
