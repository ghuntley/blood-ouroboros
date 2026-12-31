from urllib.parse import quote
import json
from collections import deque
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
salo=' abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ.,!-?\' 1234567890'
assert len(salo)==70
class Source(str):pass
def rev(v):return v%2 or '5' in str(v)
def paths(n):
 p={n:''};q=deque([n])
 while q:
  v=q.popleft()
  for op,u in zip('-+|*' if rev(v) else '+-*|',(v+1,v-1,v*2,v//2)):
   if u not in p and 0<=u<140:p[u]=p[v]+op;q.append(u)
 return p
maps=[paths(i) for i in range(70)]
def vc(s,at=61):
 out=''
 for c in s:
  k=salo.index(c,1)
  out+=maps[at][k]+'='
  at=k
 return out
def pixel(c):return '66%02X22'%c
def walk(c):return vc(pixel(c))
def translate(s,f):return s.translate({ord(c):f(ord(c)) for c in set(s)})
def table(d,k):
 if k=='wikisky33':return d
 return translate(d,pixel if k=='rgbl33' else walk)
def rgbl(s):
 assert s.isascii()
 assert not s.startswith(D)
 x=Source('02'+D.join(translate(a,pixel) for a in s.split(D))[2:]+'660002000000')
 x.raw=s
 return x
def void(s):
 t=Source(maps[0][61]+D.join(vc(a) for a in s.split(D)))
 t.raw=s.raw
 return t
def wiki(body):
 return "{{infobox proglang\n|name=P\n}}\n'''P''' emits code.\n== I ==\n[[brainfuck]]\n[[Python]]\n== Program ==\n"+body+"\n[[Category:Code]]\n"
def blog(src):return '{{Load|brainfuck}}\n'+src+'\n{{Clear}}'
def pyl(src):return '{{Load|Python}}\n'+src+'\n{{Clear}}'
def emit(s):
 x=s.raw[1:]
 start=maps[0][61]+vc('02'+pixel(ord(s.raw[0]))[2:])
 assert start[0]=='+'
 end=vc('660002000000')
 pool=iter(chr(i) for i in range(33,127) if chr(i) not in abc+'@'+'?q/\\''"+_-')
 mapping=dict.fromkeys(abc)
 mapping.update({k:k for k in abc})
 for c in sorted(set(x.replace(D,''))-set(abc)):mapping[c]=next(pool)
 t=D.join(''.join(mapping[c] for c in seg) for seg in x.split(D))
 t="+"+t+"-"
 left="+-"+''.join(mapping.values())
 right=start[1:]+' '+end+' '+' '.join(walk(ord(k)) for k in mapping)
 phrase='|)~tangaza_amakuru(|bl|)~tangaza_amakuru(|Vplay '
 it=json.dumps(t)
 if x.count(phrase)>5:
  key=''.join(mapping[c] for c in phrase)
  it=json.dumps(t.replace(key,'@'))+'.replace("@","'+key+'")'
 text='t=dict(zip("'+left+'","'+right+'".split()))\nfor c in '+it+': print(t[c],end="")' 
 return wiki(blog('++++++[>+++++++<-]>+.')+'\n'+pyl(text))
parents={'aggaplo':'wikisky33 voidsky33 rgbl33'}
wrap={'rgbl33':rgbl,'voidsky33':void,'wikisky33':emit}
records={
'rgbl33':('Rgbl',160009,'RGB rasters, eight-direction traversal, mutable pixels, arithmetic, predicates and output',[
 ('024102400002000000','A'),
 ('022102800102400002000000','"'),
 ('024303000000\n000000400002','C')],'024102'),
'voidsky33':('V.O.I.D.',179568,'SaloCode, parity and rule-of-five reversals, memory, arithmetic, output and buffer',[
 ('+=','a'),('+-=*=','bd'),('+$+=#','a')],'+?'),
'wikisky33':('Esolangs.org',205740,'wiki pages, link initialization, language loading, clearing and mixed-language execution',[
 (wiki(blog('+++++++[>++++++++++<-]>+.')),'G'),
 (wiki(pyl('x=6\nprint(x*7)')),'42\n'),
 (wiki(blog('++++++++[>++++++++<-]>+.')+'\n'+pyl('print(chr(66),end="")')),'AB')],wiki('{{Load|oops}}\n{{Clear}}'))}
labels={k:[v[0],v[0]+' '+v[2]+' subset / QuickJS WASI'] for k,v in records.items()}
def register(reg):
 for k,(n,old,_,tests,bad) in records.items():
  reg(k,'qjs',['--std','--script','/tools/sky58033a/main.js',k],tests,'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(old))
