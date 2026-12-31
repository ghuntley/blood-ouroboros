from collections import Counter
import string
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
regs=dict(zip(alpha,string.ascii_lowercase))
def send(k):return k+k+':'
def dyn(d,name):return ' '.join(map(send,map(regs.__getitem__,d)))
class Program(str):pass
def recurse(s):
 slots=regs.copy()
 for c,n in Counter(s.replace(D,'')).most_common():
  if len(slots)==25:break
  if c not in slots:slots[c]=string.ascii_lowercase[len(slots)]
 init=''.join('+'*ord(c)+r for c,r in slots.items())
 chars=sorted(set(s.replace(D,'')+alpha))
 keys=iter(c for c in string.ascii_letters+string.digits+'!%&()*+,-/:;<=>?@^|~' if c not in alpha)
 token={c:c if c in alpha else next(keys) for c in chars}
 cmd={c:send(slots[c]) if c in slots else '+'*ord(c)+'z:z'+'-'*ord(c) for c in chars}
 def text(t):return ' '.join(map(cmd.__getitem__,t))
 t=Program('['+init+' '+(' '+D+' ').join(map(text,s.split(D)))+']\n')
 t.data=D.join(part.translate(str.maketrans(token)) for part in s.split(D))
 t.init=init;t.ops={token[c]:cmd[c] for c in chars}
 return t
def taka(s):
 table=' '.join(chr(96)+c+"' ["+r+"]" for c,r in s.ops.items())
 return 'show concat ['+s.init+'] fold [concat swap] map [at swap dict ['+table+"]] graphemes "+chr(96)+s.data+"'\n"
wrap=dict(taka501=taka,rec501=recurse)
bridges={}
labels={'taka501':['Taka','Polish stack, quotations, collections and folds / CPython WASI'],'rec501':['RecurseMe','Two tapes, registers and recursive controls / CPython WASI']}
bad=dict(taka501='show [',rec501='[:]')
def register(reg):
 reg('taka501','python',['-B','/tools/sun56001a_taka.py'],[('show * 6 7','42.0\n'),('show - 2 5','3.0\n'),("show concat `a' `b'","`ab'\n"),("show fold [concat swap] map [at swap dict [`a' [ha] `b' [ho]]] graphemes `baa'",'[ho ha ha]\n')],'codeberg.org/marton/taka/src/commit/341849b800e3949255c0ca460a8c33cbbc6c1e58/rs/src/std_words.rs')
 reg('rec501','python',['-B','/tools/sun56001a_rec.py'],[('[+++a:]','\3'),('[+++a:a-a:]','\3\2'),('[+2+-b:]','\1'),('[a1#:]','\0')],'esolangs.org/w/index.php?oldid=12993')
