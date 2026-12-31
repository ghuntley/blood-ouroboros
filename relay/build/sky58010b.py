from json import dumps as q
D='__INSERT_TABLE__'
def data(s):return ''.join('_'+c for c in s)
def rooms(cmd):
 n=len(cmd)
 return '{'+cmd+'}\n)'+'/\\'*(n//2)+'|'*(n%2)+'('
class Hotel(str):
 def replace(self,k,v,*args):
  if k==D:return rooms('@'+data(self.orig).replace(data(D),v)+'"[^]')
  return super().replace(k,v,*args)
def hotel(s):
 assert s.isascii() and not {'\r','\n'}.intersection(s)
 body=D.join(map(data,s.split(D)))
 z=Hotel(rooms('@'+body+'"[^]'));z.orig=s;return z
wrap={'hotel58':hotel}
prior={}
labels={'hotel58':['Hotel','Two-floor elevator, name accumulation, cash account and stable foundations / WASI SDK 35']}
tests={'hotel58':[(rooms('@$$$%\'[^]'),'2'),(rooms('@_A@_B"="[^]'),'BA'),(rooms("@%_X'\"[^]"),'-1X')]}
def register(reg):
 reg('hotel58','sky58010b',[],tests['hotel58'],'esolangs.org/w/index.php?title=Hotel&oldid=106078')
