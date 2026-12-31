# SPDX-License-Identifier: MIT
"""Optional tape-layout optimization for Arraything. Uses the original guest."""
from collections import Counter
from sun56012d import fixed, alphabet, D, Program, output, move

def emit(s):
 raw=s.encode().decode('latin1')
 slots={}
 for i,(c,_) in enumerate(Counter(raw.replace(D,'')).most_common()):
  slots[c]=((i+1)//2)*(-1 if i%2 else 1)
 # Cells 0..22 retain the original dynamic mapping, centered on 11.
 # The next cells hold a second, frequency-ordered map of static bytes.
 center=23-min(slots.values())
 distance=center-11
 cells={i+11:c for c,i in fixed.items()}
 cells.update({i+center:c for c,i in slots.items()})
 pre='’”'+'('.join('['*ord(cells[i]) if i in cells else '' for i in range(max(cells)+1))+move(center-max(cells))
 mark=move(-distance)+D+move(distance)
 tr={ord(c):output(i) for c,i in slots.items()}
 obj=Program(pre+mark.join(t.translate(tr) for t in raw.split(D))+'”’\n')
 obj.pre=pre;obj.raw=raw;obj.distance=distance;obj.slots=slots
 return obj

def putney(s):
 abc='ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 keys=list(abc)+['_'+a+b for a in abc for b in abc]
 ix=dict(zip(s.slots,keys))
 text=('~'+D+'^').join(x.translate(str.maketrans(ix)) for x in s.raw.split(D))
 rules=[]
 for i,(c,n) in enumerate(Counter(text).most_common(2)):
  for step in [4096,512,64,8,4]:
   pat=c*step
   if text.count(pat)<64:continue
   tag='@'+abc[i]+abc[step.bit_length()]
   text=text.replace(pat,tag);rules.insert(0,(tag,pat))
 rules.extend((v,output(s.slots[c])) for c,v in sorted(ix.items(),key=lambda p:-len(p[1])))
 rules.extend((c,output(i)) for c,i in fixed.items())
 rules.extend([('~',move(-s.distance)),('^',move(s.distance))])
 pairs='|'.join(a+'='+b for a,b in rules).replace(')','!')
 return ("let t = '"+text+"' for z in split('"+pairs+"','|'): let w = split(z,'=') "
         "t = t.replace(w[0],w[1]) end say((chr(8217)+chr(8221)+'"+s.pre[2:].replace(')','!')+
         "'+t+chr(8221)+chr(8217)).replace('!',chr(41)))\n")
wrap={'array12':emit,'putney':putney}
labels={}
def register(reg):pass
