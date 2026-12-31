import collections,string,json,teamrust
D='__INSERT_TABLE__';A='0123456789abcdefX'
class Frame(str):pass
def code(c):
 if c=='0':return '+'
 if c=='\n':return '&'
 if c=='\0':return '/'
 return '.'*(137-ord(c))+'/*'
def table(d,k):return d.translate({ord(c):code(c) for c in set(d)})
def goog(s):
 assert s.isascii()
 z=Frame(D.join(table(t,None) for t in s.split(D))+'\n');z.raw=s;return z
def duck(x):
 if not hasattr(x,'raw'):return teamrust.wrap['duckscript'](x)
 chars=[c for c,n in collections.Counter(x.raw.replace(D,'')+A).most_common()]
 pool=[c for c in string.ascii_letters+'!%~?@_-' if c not in A+"!?FGJKQW/|YZio"]
 keys=pool[:-5]+[a+b for a in pool[-5:] for b in pool[:-5]]
 mp=dict(zip(chars,keys));assert len(mp)==len(chars)
 body=D.join(t.translate(str.maketrans(mp)) for t in x.raw.split(D))
 pairs=[(c,mp[c]) for c in A]+[(mp[c],code(c)) for c in reversed(chars)]
 return 's = set "'+body+'"\n'+''.join('s = replace ${s} "'+a+'" "'+b+'"\n' for a,b in pairs)+'echo ${s}\n'
prior={'duckscript':duck}
wrap={'goog58022':goog}
labels={'goog58022':['Goog','Wrapped decrement counters, stack and ASCII output / WASI C']}
bad={'goog58022':']','duckscript':'x = replace foo'}
def register(reg):
 def update(k,v,args,t,r):
  if k=='duckscript':reg(k,'python',['-B','/tools/sky58022c/duck.py'],t+[('y = replace "abba" b cc\necho ${y}','acccca\n')],r)
 teamrust.register(update)
 reg('goog58022','sky58022c',[],[('.+[...+]+','-1-3-1'),('.........+&goog','128\ngoog...'),('.\n+.*+','00'),('.'*72+'/','A')],'esolangs.org/wiki/Goog')
