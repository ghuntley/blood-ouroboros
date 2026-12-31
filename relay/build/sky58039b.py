# SPDX-License-Identifier: 0BSD
import string,json
from collections import Counter
D='__INSERT_TABLE__'
AB='0123456789abcdefX'
def adjust(n):
 q,r=divmod(abs(n),4)
 return ('Q' if n>0 else 'q')*q+('+' if n>0 else '-')*r
# Leave cell 0 at a high-frequency symbol. Reset pointer after each output.
vals=[49,54,98,88,34,65,111,116,92,10,32,123,67,0,80,105]
pre='}'.join(map(adjust,vals))+'/'
def spell(n):
 return min(('}'*j+adjust(n-v)+','+adjust(v-n)+('/' if j else '') for j,v in enumerate(vals)),key=len)
codes={n:spell(n) for n in range(256)}
def table(d):return d.translate(codes)
class Program(str):pass
def emit(t):
 x=t.encode().decode('latin1')
 r=Program(pre+D.join(table(y) for y in x.split(D))+'E\n');r.src=x
 return r
def host(t):
 import spr52011a
 safe=''.join(c for c in string.ascii_letters+' :;._|?@%~' if c not in AB+'QqE')
 safe=''.join(sorted(safe,key=lambda c:len(spr52011a.codes['ipck11'][ord(c)])))
 slots=list(safe[:-6])+[a+b for a in safe[-6:] for b in safe[:-6]]
 seq=[c for c,_ in Counter(t.src.replace(D,'')+AB).most_common()]
 mp=dict(zip(seq,slots));assert len(mp)==len(seq)
 rules=[(x,mp[x]) for x in AB]+[(mp[x],codes[ord(x)]) for x in sorted(mp,key=lambda x:-len(mp[x]))]
 text=pre+D.join(z.translate(str.maketrans(mp)) for z in t.src.split(D))+'E'
 body=json.dumps(text)
 for a,b in rules:body='Replace('+body+','+json.dumps(a)+','+json.dumps(b)+')'
 return '<trans> WriteToOperationLog('+body+') </trans>\n'
hosts={'jitterbit':host}
wrap={'unsky39':emit}
labels={'unsky39':['Unpl','50,000-cell tape, arithmetic, reset, comments and output / C WASI']}
cases={'unsky39':[('QQ+@','9'),('!x!QQQ}++@/@','212'),('Q'*16+'+,E','A'),('QQq-@','3')]}
negative={'unsky39':'{'}
def register(reg):
 reg('unsky39','sky58039b',['unsky39'],cases['unsky39'],'esolangs.org/w/index.php?title=Unpl&oldid=88671')
