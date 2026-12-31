from heapq import heappop,heappush
from functools import lru_cache
@lru_cache(None)
def jol(n,start=(6,5,2,False,0)):
 bits=f'{n:08b}'
 q=[(0,start+(0,),'')];seen=set()
 while q:
  _,state,s=heappop(q)
  if state in seen:continue
  seen.add(state)
  r,o,p,end,v,h=state
  if h==8 and (r,o,end,v)==(start[0],start[1],start[3],start[4]):return s+"-"*((start[2]-p)%7)
  for op in (r,o):
   if op==o and (h==8 or int(bits[h])!=v):continue
   l=(op-p)%7
   def f(x):return (6 if end else 0) if x==op else x-(x>op) + int(not end)
   heappush(q,(len(s)+l+1,(f(r),f(o),(op+1)%7,not end,(v+(op==r))%3,h+(op==o)),s+'-'*l+'*'))
 return None
from collections import Counter
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
def domino(n):
 digits=[]
 while n or not digits:digits.append(n%7);n//=7
 if len(digits)%2==0:digits.append(0)
 digits=[len(digits)//2]+digits[::-1]
 return ''.join('%d-%d '%(a,b) for a,b in zip(digits[::2],digits[1::2]))
def wi(n):
 a='Ø₁₂₃₄₅₆₇₈₉⏨'
 if n<=10:return a[n]
 return wi(n//10)+'⏨×'+(a[n%10]+'∩' if n%10 else '')
@lru_cache(None)
def unit(n,k):
 if k=='dms30':return domino(n)
 if k=='ade30':return ''.join('\n|\n'+v for v in f'{n:02X}=S')
 if k=='wiw30':return wi(n)
 if k=='jov30':
  text=jol(n)
  return text[:-1]+'/' if text.endswith('-') else text+'------/'
 if k=='adb30':return str(n)+' '
 if k=='tsa30':return '+ %d\n.\n- %d\n'%(n,n)
 raise KeyError(k)
def dyn(s,k):return s.translate({i:unit(i,k) for i in set(map(ord,s))})
edges={'dms30':('0-2 ','0-0 5-3\n'),'ade30':('.\n_','\n'),'wiw30':('⋯','↷↪\n'),'jov30':('--*----*-----**-----**-','\n'),'adb30':('17 16 6 15 15 -1 -1 17 9 0 15 12 7 15 0 1 0 ','0\n'),'tsa30':('','')}
class Code(str):pass
def encode(s,k):
 if k=='wiw30':
  assert s.endswith('\n')
  s=s[:-1]
 raw=s.encode().decode('latin1') if k in ('ade30','jov30') else s
 left,right=edges[k]
 t=Code(left+D.join(dyn(x,k) for x in raw.split(D))+right)
 t.k=k;t.raw=raw;t.left=left;t.right=right
 return t
encoders={k:lambda s,k=k:encode(s,k) for k in edges}
def body(t):
 k=t.k
 freq=Counter(t.raw.replace(D,'')+ABC)
 banned=set(''.join(unit(i,k) for i in range(128))+ABC)
 chars=''.join(x for x in 'ghijklmnopqrstuvwxyEILNRSTBCDFGHJKMOPQUVWY' if x not in banned)
 tag=list(chars)+[p+c for p in 'Zz_!' for c in chars]
 if k=='jov30':tag=[v for v in tag if 'Q' not in v and 'Z' not in v]
 table={c:x for (c,n),x in zip(freq.most_common(),tag)}
 assert len(freq)==len(table)
 s=D.join(x.translate(str.maketrans(table)) for x in t.raw.split(D))
 pairs=[(c,table[c]) for c in ABC]
 pairs.extend((table[c],unit(ord(c),k)) for c in sorted(table,key=lambda x:(-len(table[x]),freq[x])))
 return s,pairs
def lit(s,k):
 if k=='mscript':return '"'+s.replace(' ',r'\x20').replace(';',r'\x3b').replace('=',r'\x3d').replace('\n',r'\n')+'"'
 if k=='sathi':return ascii(s)
 if k=='ruspea':return '"'+s+'"'
 if k=='ypsh':s=s.replace(' ',r'\x20')
 return "'"+s.replace('\n',r'\n')+"'"
def bridge(t,k):
 s,r=body(t)
 q=lambda v:lit(v,k)
 a=q(s)
 for l,h in r:
  if k=='ruspea':a='(. '+a+' gsub '+q(l)+' '+q(h)+')'
  else:a+='.replace('+q(l)+','+q(h)+')'
 if k=='ruspea':return '(puts '+a+')\n'
 if t.left:a=q(t.left)+'+'+a
 if t.right[:-1]:a+='+'+q(t.right[:-1])
 if k=='sathi':return 'sathi bhana '+a+'\n'
 return 'print('+a+')\n'
def vexlang(t):return bridge(t,'vexlang')
def mscript(t):return bridge(t,'mscript')
def six10(t):return bridge(t,'six10')
def sathi(t):return bridge(t,'sathi')
def ypsh(t):return bridge(t,'ypsh')
def ruspea(t):return bridge(t,'ruspea')
meta={
'adb30':('Addbig',188421,'Self-modifying memory and positive conditional branch',[('-1 3 -1 65','A'),('9 10 3 -1 9 6 -1 10 -1 32 33','A!'),('6 7 -1 -1 8 -1 1 -2 88','X'),('-1 15 3 -1 16 6 -1 17 9 -1 18 12 -1 19 -1 72 101 108 108 111','Hello')],'1 0'),
'dms30':('DominoScript',149696,'Single-row base-seven stack, arithmetic and string IO',[('0—2 1—2 0—6 1—2 1—0 1—0 4—5 0—0 5—3','hi!'),('0-1 0-6 0-1 1-0 1-0 1-2 5-1','42'),('0-1 0-5 0-3 1-0 5-1','10'),('0-1 0-3 0-5 5-1','1')],'0-2 0-1'),
'ade30':('Adeco',165902,'Vertical beaded stack and buffer',[('.\n_\n|\n4\n|\n1\n|\n=\n|\nS','A'),('.\n_\n|\nA\n|\n^\n|\n+\n|\n!','20'),('.\n_\n|\n1\n|\n@\n|\n2\n|\n@\n|\n!\n|\n!','12')],'.\n_\n|\n='),
'wiw30':('Wiwa',119838,'Nested array stack, repetition, concatenation and character coding',[('₈₉×⍤','H'),('⋯₆⏨×₅∩•↷↪','AA\n'),('₄₈×₁∩⍤','!'),('⋯₈₉×•₇₄×¤∩•₇∩••₃∩₈₄×↥⊥⏨₅∩∩∥•₃∩⏨⊠•₈∩∥↷↪','Hello World\n')],'∩'),
'jov30':('Jolverine',122685,'Self-modifying wheel, ternary tape and bit output',[('------**-----**-----**-----**','\x00'),('------*---*---*-*----*------*-----**-----*-*-----*','A'),('-*----*--*---*------*-*----*-*-----*-----*--*---*------*---*---*','i')],'-----*'),
'tsa30':('扌宀 machine',188368,'Generalized S^A sparse tape and branches in character mode',[('+ 65\n.\n- 32\n.','A!'),('+ 66\n% 0 2\n? 5\n! 8\n# 2\n.','B'),('+ 3\n.\n- 1\n? 6\n! 2','\3\2\1')],'+ 0')
}
descriptions={k:[v[0],v[2]+' subset / CPython WASI'] for k,v in meta.items()}
def register_one(reg,k):
 from urllib.parse import quote
 lang,rev,desc,cases,bad=meta[k]
 reg(k,'python',['-B','/tools/sun56030a.py',k],cases,'esolangs.org/w/index.php?title='+quote(lang.replace(' ','_'))+'&oldid='+str(rev))

wrap={}
labels={}
def register(reg):pass
