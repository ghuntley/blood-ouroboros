from goteaml import line
from json import dumps
def liber(s):
 assert '"' not in s
 return 'println("'+line(s)+'")\n'
def wilkes(s):
 def arg(x):return "'"+dumps(x,ensure_ascii=False)[1:-1].replace("'","\\'")+"'"
 parts=s.split('"')
 return "printf('"+'%c'.join('%s' for _ in parts)+"',"+',34,'.join(map(arg,parts))+")\n"
wrap={'liber':liber,'wilkes':wilkes}
labels={'liber':['Liber','thotf/liber'],'wilkes':['Goblin (Wilkes)','richardwilkes/goblin']}
def register(reg):
 for n,p in [('liber','println(6*7)'),('wilkes',"printf('%d\\n',6*7)")]:
  reg(n,'goteamau'+n,[],[(p,'42\n'),(wrap[n]('abc\n'),'abc\n')],'github.com/'+labels[n][1])
