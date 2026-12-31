# Minimal expressions for a byte using digits, doubling and addition/subtraction.
def expressions():
 import heapq
 q=[(1,str(i),i) for i in range(10)]
 heapq.heapify(q)
 done={}
 while q:
  _,expr,n=heapq.heappop(q)
  if n in done or not 0<=n<=256:continue
  done[n]=expr
  for suffix,v in [('^+',2*n)]+[(str(i)+sign,n+delta*i) for i in range(1,10) for sign,delta in [('+',1),('-',-1)]]:
   if v not in done:heapq.heappush(q,(len(expr)+2,expr+suffix,v))
 return tuple(done[i]+'!' for i in range(256))
codes=expressions()
def prelude(s):
 return ''.join(map(codes.__getitem__,s.encode()))
wrap={'prelude':prelude}
labels={'prelude':['Prelude','Local QuickJS polyphonic stack interpreter']}
def register(reg):
 reg('prelude','qjs',['--std','--script','/tools/laneprelude.js'],[
 ('8^+^+^+1+!','A'),
 ('9^+^+^+!1!','H\x01'),
 ('3(^!1-)','\x03\x02\x01'),
 ('9#!\n ^!','\x00\x09'),
 ('0(9!)4!','\x04'),
 ('4(  !\n  0)','\x04'),
 (prelude('Hello!\n'),'Hello!\n')],
 'esolangs.org/w/index.php?title=Prelude&oldid=90557')

# In a template group the anchor table is only available at execution time.
# Keep the marker while Jisp composes a Prelude program from the full target.
D='__INSERT_TABLE__'
class PreludeSource(str): pass
def grouped(s):
 if D not in s:return prelude(s)
 assert s.isascii() and s.count(D)==1
 p=PreludeSource(D.join(map(prelude,s.split(D))))
 p.target=s
 return p
def jisp(p):
 from goteamd import clean
 if not isinstance(p,PreludeSource):return '(std.out.puts '+clean(p)+')\n'
 t='(Array '+' '.join(map(clean,codes[:128]))+')'
 t=t.replace('!',r'\u0021')
 return "(std.out.puts ((fn t (Array.prototype.join.call (Array.from "+clean(p.target)+" (fn c (get t ((get c 'char\\u0043odeAt') 0)))) '')) "+t+"))\n"
wrap.update(prelude=grouped)
