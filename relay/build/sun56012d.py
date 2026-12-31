# SPDX-License-Identifier: MIT
from collections import Counter
D='__INSERT_TABLE__'
alphabet='0123456789abcdefX'
fixed=dict(zip(alphabet,[0,1,-1,3,-3,4,-4,6,-6,7,-7,8,-8,10,-10,11,-11]))
def move(n):return '('*n if n>=0 else ')'*(-n)
def output(n):return move(n)+','+move(-n)
def dyn(d,k):return d.translate({ord(c):output(n) for c,n in fixed.items()})
class Program(str):pass
def emit(s):
 raw=s.encode().decode('latin1')
 slots=fixed.copy()
 available=iter([2,-2,5,-5,9,-9,-12]+list(range(12,256)))
 for c,n in Counter(raw).most_common():
  if c not in slots:slots[c]=next(available)
 by_cell={v:c for c,v in slots.items()}
 pre='’”'+'('.join('['*ord(by_cell[i]) if i in by_cell else '' for i in range(-12,max(by_cell)+1))+move(-max(by_cell))
 data=D.join(x.translate({ord(c):output(i) for c,i in slots.items()}) for x in raw.split(D))
 result=Program(pre+data+'”’\n')
 result.pre=pre;result.slots=slots;result.raw=raw
 return result
def putney(s):
 abc='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 pool=list(abc)+['_'+x+y for x in abc for y in abc]
 index={x:x for x in alphabet}
 for x in s.slots:
  if x not in index:index[x]=pool.pop(0) if len(index)<64 else output(s.slots[x])
 text=D.join(x.translate(str.maketrans(index)) for x in s.raw.split(D))
 rules=[]
 for j,(x,n) in enumerate(Counter(text).most_common(2)):
  for m in [4096,512,64,8,4]:
   a=x*m
   if text.count(a)<64:continue
   tag='@'+abc[j]+abc[m.bit_length()]
   text=text.replace(a,tag);rules.insert(0,(tag,a))
 rules.extend((v,output(s.slots[c])) for c,v in sorted(index.items(),key=lambda p:-len(p[1])) if ',' not in v)
 pairs='|'.join(a+'='+b for a,b in rules).replace(')','!')
 return ("let t = '"+text.replace(')','!')+"' for z in split('"+pairs+"','|'): let w = split(z,'=') "
         "t = t.replace(w[0],w[1]) end say((chr(8217)+chr(8221)+'"+s.pre[2:].replace(')','!')+
         "'+t+chr(8221)+chr(8217)).replace('!',chr(41)))\n")
wrap={'array12':emit}
bridges={'putney':putney}
labels={'array12':['Arraything','Tape, counted loops, decimal and ASCII output / C WASI']}
def register(reg):
 reg('array12','sun56012d',[],[('’”[[[[] .”’','3'),('’”[[[[<([)> (.<]>.”’','40'),('’”?[!.[?[!.”’','02'),(emit('Y!'),'Y!')],'esolangs.org/w/index.php?oldid=183344')
