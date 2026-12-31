from goteaml import line
from json import dumps
def tklang(s):
 return "println('"+dumps(line(s),ensure_ascii=False)[1:-1].replace("'",chr(92)+"'")+"')\n"
def naiveconcat(s):
 import re
 assert not re.search(r'(?<!\\)(?:\\\\)*"',s)
 return '"'+s+'" "msg" let msg\n'
def tgtl(s):
 return 'write '+dumps(s,ensure_ascii=False)+'\n'
wrap={'tgtl':tgtl,'naiveconcat':naiveconcat}
labels={'tgtl':['TGTL','beoran/tgtl'],'naiveconcat':['naiveconcat','brendantang/naiveconcat']}
def register(reg):
 reg('tgtl','goteamebtgtl',[],[('print "$1" [imul 6 7]\n','42'),(tgtl('abc\n'),'abc\n')],'github.com/beoran/tgtl')
 reg('naiveconcat','goteamebnaiveconcat',[],[('6 7 *\n','42'),(naiveconcat('abc\n'),'abc\n')],'github.com/brendantang/naiveconcat')
