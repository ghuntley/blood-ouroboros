# SPDX-License-Identifier: 0BSD
import string,json
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
def fragment(i):return 'p.'+(format(i,'b') if i else '')+'.'+'..'*4
def tagged(t):
 return ''.join('p'+t[i:i+220]+'\n' for i in range(0,len(t),220))
def dyn(d):
 return d.translate({ord(c):'call w'+c+' className\n' for c in abc})
def emit(s):
 declarations=[];aliases={}
 def define(cls,alias):
  if cls not in aliases:
   aliases[cls]=alias
   declarations.extend(['call Object Derive '+cls,'call '+cls+' Create '+alias])
  return aliases[cls]
 for i,c in enumerate(abc):define(fragment(i),'w'+c)
 def dispatch(chunk):
  return ''.join('call '+define(t,'u'+str(len(aliases)))+' className\n' for t in chunk.splitlines())
 program=D.join(map(dispatch,s.split(D)))
 return '\n'.join(declarations)+'\n'+program
def bridge(s):
 pool=iter(sorted(set(string.ascii_letters)-set(s+D+abc)))
 changes=[]
 for t in ['.'*32,'.'*8,'.'*4,'..1..','..10..','..11..','---11','---1','..']:
  if s.count(t)<50:continue
  k=next(pool)
  s=s.replace(t,k);changes.append((k,t))
 def rep(expr,a,b):return 'FindReplaceStrings('+expr+','+json.dumps(a)+','+json.dumps(b)+')'
 def static(t):
  v=json.dumps(t)
  for a,b in changes[::-1]:v=rep(v,a,b)
  return v
 x,y=s.split(D)
 d=json.dumps(D)
 for c in ('a','c','e'):d=rep(d,c,c.upper())
 for c in abc:d=rep(d,c.upper() if c in 'ace' else c,dyn(c))
 return 'PUT '+static(x)+','+d+','+static(y)+';\n'
wrap={'woosh55':emit}
labels={'woosh55':['Woosh','Object dispatch, creation, class inheritance and lookup / C WASI']}
negative='call Object Derive Child\ncall Child Create obj\ncall obj none\n'
def register(reg):
 reg('woosh55','sky58055c',[],[
 ('call Object Create o\ncall o className\n','Object\n'),
 ('call Object Derive T\ncall T Derive U\ncall U Create v\ncall v className\n','U\n'),
 ('call Object Derive Leaf\ncall Leaf Create x\ncall Leaf Create y\ncall y className\ncall x className\n','Leaf\nLeaf\n')
 ],'woosh.sourceforge.net/')
