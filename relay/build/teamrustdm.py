from itertools import groupby
def raton(s):
 def plus(parts):
  if len(parts)==1:return parts[0]
  k=len(parts)//2
  return '('+plus(parts[:k])+' + '+plus(parts[k:])+')'
 parts=[]
 for quoted,g in groupby(s,lambda c:c=='"'):
  if quoted:parts.extend('chr(34)' for _ in g)
  else:parts.append('"'+''.join(g)+'"')
 return 'fn main() { return '+plus(parts)+'; }\n'
wrap={'raton':raton}
labels={'raton':['Ratón','finnbear/raton']}
def register(reg):
 reg('raton','teamrustdm',[],[('fn main() { return 6*7; }','42'),('fn main() { return "Hi"; }','Hi'),('fn main() { return "a" + chr(34) + "b"; }','a"b')],'github.com/finnbear/raton')
