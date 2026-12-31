from json import dumps
from goteaml import line
def catgo(s):
 assert '#{' not in s
 return 'puts '+dumps(line(s),ensure_ascii=False)+'\n'
wrap={'catgo':catgo}
labels={'catgo':['Cat','mehedikhan/cat + Yaegi']}
def register(reg):
 reg('catgo','goteamemcatgo',[],[('puts 6 * 7','42\n'),(catgo('abc\n'),'abc\n')],'github.com/mehedikhan/cat')
def rlang(s):
 import goteamdu
 runs=[]
 for length in (512,32,4):
  old=chr(92)*length
  if old not in s:continue
  marker='~bs'+str(length)+'~'
  assert marker not in s
  s=s.replace(old,marker)
  runs.append((marker,length))
 base=goteamdu.rlang(s)
 assert base.startswith('cat(') and base.endswith(')\n')
 v=base[4:-2]
 for marker,length in runs:
  v="gsub('"+marker+"',strrep(intToUtf8(92),"+str(length)+"),"+v+",fixed=TRUE)"
 return 'cat('+v+')\n'
