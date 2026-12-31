from goteaml import line
from json import dumps
def q(s):return dumps(line(s),ensure_ascii=False)
def ashz(s):return 'show '+q(s)+';\n'
def javelin(s):return 'say '+q(s)+'\n'
def majid(s):
 t=q(s).replace('{','{{').replace('}','}}')
 return 'چاپ('+t+')\n'
def litania(s):
 assert '»' not in s
 return 'In nomine Omnissiae. Proclama «'+line(s)+'». Gloria Omnissiae.\n'
wrap={'ashz':ashz,'javelin':javelin,'majid':majid,'litania':litania}
labels={'ashz':['ASHZ','AswinVA26/ASHZ'],'javelin':['Javelin','RealAnomalyGames/Javelin'],'majid':['Majid','amiraligilnezhad/majid-lang'],'litania':['LITANIA','robi99956/litania']}
def register(reg):
 for n,f,t,a in [('ashz','arun','show 6 * 7;','42'),('javelin','jrun','say 6 * 7','42'),('majid','mrun','چاپ(6 * 7)','۴۲'),('litania','lrun','In nomine Omnissiae. Proclama VI multiplicatum per VII. Gloria Omnissiae.','XLII')]:
  reg(n,'python',['-B','/tools/goteamfm/'+f+'.py'],[(t,a+'\n'),(wrap[n]('a"b\n'),'a"b\n')],'github.com/'+labels[n][1])
