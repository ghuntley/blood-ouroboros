import re
def kari(s):
 def emit(t):
  if '"' in t or chr(92) in t:return ':'+t+' to_list unwrap print'
  return '"'+t+'" print'
 return '\n'.join(emit(x) for x in re.findall(r'\s+|\S+',s))+'\n'
wrap={'kari':kari}
labels={'kari':['Kari','kari-lang/kari']}
def register(reg):
 reg('kari','teamrustkari',[],[('2 4 + 7 * print','42'),('1 2 swap print print','12'),(kari('Hi "foo"\nπ\n'),'Hi "foo"\nπ\n')],'github.com/kari-lang/kari')
