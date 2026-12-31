
from collections import Counter
def encode(s):
 alpha='0123456789abcdefX'
 avail='ghijklmnopqrstuvwxyABCDEFGHIJKLMNOPQRSTUVWY'
 D='__INSERT_TABLE__'
 keys={c:c for c in alpha}
 misc=[c for c,_ in Counter(s.replace(D,'')).most_common() if c not in alpha]
 for i,c in enumerate(misc):keys[c]=avail[i] if i<len(avail) else 'Z'+str(i)+'Z'
 rules=['('+key+'->.'+str(ord(c)) for c,key in keys.items()]
 body=D.join(''.join(keys[c] for c in part) for part in s.split(D))
 return '\n'.join(rules+['(zZz->@','.*->'+body+'zZz'])+'\n'
controls=[('(A->.65\n(B->.66\n(Q->@\n.*->ABBAQ','ABBA'),('($->AA\n(AA->.49@','1'),('(AB->C\n(C->.33@\n.*->AB','!')]
bad=['z->?','.*->.99999999@']

wrap={'arrowivy32':encode}
labels={'arrowivy32':['→','Ordered anchored rewrite and character events / CPython WASI']}
def register(reg):
 reg('arrowivy32','python',['-B','/tools/ivy50632f/main.py'],controls,'esolangs.org/w/index.php?title=%E2%86%92&oldid=169885')
