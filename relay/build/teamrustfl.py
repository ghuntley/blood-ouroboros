import re
def chronos(s):
 assert s.isascii()
 atoms=['ascii'+str(ord(p)) if p in ('"','\\','\n') else '"'+p+'"' for p in re.split(r'(["\\\n])',s) if p]
 def concat(xs):
  if len(xs)==1:return xs[0]
  m=len(xs)//2
  return '('+concat(xs[:m])+' + '+concat(xs[m:])+')'
 return concat(atoms)+'\n'
wrap={'chronos':chronos}
labels={'chronos':['Chronos','dlamei/Chronos']}
def register(reg):
 reg('chronos','teamrustfl',[],[('6*7','42'),('"foo"*3','foofoofoo'),('"a" + ascii34 + "b"','a"b')],'github.com/dlamei/Chronos')
