import ivy50617a as old
import re
D='__INSERT_TABLE__'
class Code(str):pass
base='|1056789234:ASC{}[]+'
abc=''.join(dict.fromkeys(base+''.join(map(chr,range(1,128)))))
def pre(t):
 n=max([abc.index(c) for c in set(t.replace(D,''))]+[10])+1
 return 'R'.join('P'*ord(c) for c in abc[:n])+'X'
def spell(c):
 n=abc.index(c)
 return 'R'*n+'OX' if n else 'O'
lut={ord(c):spell(c) for c in abc}
def emit(s):
 assert s.isascii() and '\0' not in s
 p=Code(pre(s)+D.join(t.translate(lut) for t in s.split(D)))
 p.target=s
 return p
def table(d):return old.table(d,'skullivy').translate(lut)
def confuse(p):
 t=p.target
 def text(x):return ''.join('.'+c+'N' for c in x)
 # Confusing emits a repeated function body for each indirect cell lookup.
 v=old.confuse(t)
 assert all(not re.search(r'\.'+re.escape(x)+'N',v) for x in 'OX')
 v=re.sub(r'\.([|0-9:ASC{}\[\]+])N',lambda m:text(spell(m[1])),v)
 return text(pre(t))+v
wrap={'ellow15':emit}
prior={'confusingivy':confuse}
labels={'ellow15':['\\ELLOWOS','Tape, loop, pointer and arithmetic commands / C WASI']}
def register(reg):
 reg('ellow15','arc53815c',[],[('rpppppppppplpppppppqppo','H'),('ppprppppplqu','15'),('pppfume','321'),('ppprcpxvuru','44')],'esolangs.org/w/index.php?title=%5CELLOWOS&oldid=87353')
