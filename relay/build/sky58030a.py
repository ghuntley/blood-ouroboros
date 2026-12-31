from collections import Counter
from functools import lru_cache
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
@lru_cache(None)
def unit(n,k):
 if k=='datu30':return '(1:char)='+str(n)+';'
 if k=='lazp30':return ' output 44 output '+str(n)
 if k=='astx30':return '*'*n+' '
 if k=='hanl30':
  bits=bin(n)[2:]
  return '.,...'+ ''.join(("';" if i else '')+(';' if bit=='1' else '') for i,bit in enumerate(bits))+'"\''
 if k=='pig30':
  _,a,b,c=min((a+b+c,a,b,c) for a in range(26) for b in range(8) if (c:=(97+a*10+b*100-n)%256)<22)
  return 'drink drink eat drink '+'eat '*a+'drink '+'eat '*b+'drink '+'eat '*c+'stand drink drink eat '
 raise ValueError(k)
def dyn(s,k):return s.translate({i:unit(i,k) for i in set(map(ord,s))})
class Code(str):pass
def encode(s,k):
 if k=='lazp30':
  assert s[0]=='1' and s.endswith('\n')
  raw=D.join(''.join(chr(int(n)) for n in a.split(' 44 ')[1:]) for a in s[1:-1].split(D))
  assert s=='1'+D.join(''.join(' 44 '+str(ord(c)) for c in x) for x in raw.split(D))+'\n'
  l,r='output 1','\n'
 else:
  raw=s.encode().decode('latin1')
  l,r=('drink '*6 if k=='pig30' else ''),'\n'
 t=Code(l+D.join(dyn(x,k) for x in raw.split(D))+r)
 t.k=k;t.raw=raw;t.left=l;t.right=r
 return t
def body(t):
 freq=Counter(t.raw.replace(D,'')+ABC)
 banned=set(''.join(unit(i,t.k) for i in range(128))+ABC)
 chars=''.join(x for x in 'ghijklmnopqrstuvwxyEILNRSTBCDFGHJKMOPUVWY' if x not in banned)
 tag=list(chars)+[p+c for p in 'z_!' for c in chars]
 table={c:x for (c,n),x in zip(freq.most_common(),tag)}
 assert len(freq)==len(table),(len(freq),len(table))
 s=D.join(x.translate(str.maketrans(table)) for x in t.raw.split(D))
 pairs=[(c,table[c]) for c in ABC]
 pairs.extend((table[c],unit(ord(c),t.k)) for c in sorted(table,key=lambda x:(-len(table[x]),freq[x])))
 return s,pairs
def kql(t):
 import json
 return 'print text=strcat("output 1 output 44 output ",strcat_array(unicode_codepoints_from_string('+json.dumps(t.raw)+')," output 44 output "))\n'
def bridge(t,k):
 s,r=body(t)
 def lit(x):
  return "'"+x.replace("'",r'\x27').replace('"',r'\x22')+"'"
 a=lit(s)
 for l,h in r:a+='.replace('+lit(l)+','+lit(h)+')'
 if t.left:a=lit(t.left)+'+'+a
 if k=='ceasy':return 'print('+a+'); \n'
 if k=='bifrost':return 'pipeline main:\n  max('+a+')\n  -> print()\n'
 if k=='tapo':return 'println('+a+')\n'
 raise ValueError(k)
def bifrost(t):return bridge(t,'bifrost')
def ceasy(t):return bridge(t,'ceasy')
def tapo(t):return bridge(t,'tapo')
meta={
'datu30':('Datums',109118,'Byte memory, indirect addresses, arithmetic, suspend and resume',[('(1:char)=65;','A'),('(11:char)=7;(11:char)*=6;(1:char)=(11:char);','*'),('!1 (1:char)=48; >(10:char)=20;(20:char)=66;(1:char)=[10:char];','B')],'(256:char)=4;'),
'hanl30':('Hanoi Love',89291,'Rotating stacks and byte register',[(';;;"\'','\3'),(';'*34+'\';"\'','D'),(';"\'.,...;"\'','\1\1')],'"'),
'pig30':('Skinny pig',82747,'Instruction wheel and stack',[('drink eat stand','a'),('drink eat drink eat poop','k'),('eat eat eat drink drink eat drink eat drink drink eat eat','qq')],'scratch'),
'lazp30':('Lazy Prefix',119826,'Lazy arithmetic, decimal output and branches',[('output * 6 7','42\n'),('output if 1 + 2 3 / 1 0','5\n'),('output if 0 output 77 - 15 7','8\n')],'output + 1'),
'astx30':('ΔςTΞRΙςκ',198299,'Unary accumulator, emit and reset',[('*'*65+' ','A'),('** * ','\2\1'),(' '+'*'*10+' ','\0\n')],'*? ')}
encoders={k:lambda s,k=k:encode(s,k) for k in meta}
descriptions={k:[v[0],v[2]+' subset / CPython WASI'] for k,v in meta.items()}
def register_one(reg,k):
 from urllib.parse import quote
 lang,rev,desc,cases,bad=meta[k]
 reg(k,'python',['-B','/tools/sky58030a.py',k],cases,'esolangs.org/w/index.php?title='+quote(lang.replace(' ','_'))+'&oldid='+str(rev))
wrap={}
labels={}
def register(reg):pass
def kittenscript(t):
 s,r=body(t)
 a='`'+s+'`'
 for l,h in r:a='replace('+a+',`'+l+'`,`'+h+'`)'
 return 'print(`'+t.left+'`+'+a+')\n'
