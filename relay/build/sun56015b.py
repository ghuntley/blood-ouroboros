import ivy50600c as old
D=old.D
symbols='PIL+\n'
init='D\nR'+'>'.join('+'*ord(c) for c in symbols)+'<<'
move=lambda k:'>'*k if k>=0 else '<'*(-k)
def spell(c):
 if c in symbols:
  d=symbols.index(c)-2
  return move(d)+'.'+move(-d)
 return '>>>'+('+'*ord(c))+'.[-]<<<'
def code(s):return s.translate({i:spell(chr(i)) for i in range(128)})
def table(s):return code(old.table(s))
class Program(str):pass
def emit(s):
 assert s.isascii()
 t=Program(init+D.join(map(code,s.split(D)))+"\n")
 t.raw=s
 return t
def floip(t):
 import collections,string
 alpha="0123456789abcdefX"
 raw=t.raw.raw
 counts=collections.Counter(raw.replace(D,""))
 tags={c:c for c in alpha}
 pool=[c for c in string.ascii_letters if c not in alpha+"Rq"]
 for c,_ in counts.most_common():
  if pool and c not in tags:tags[c]=pool.pop()
 tab={i:tags.get(chr(i),table(chr(i))) for i in range(128)}
 a,b=raw.split(D)
 def chars(seq):
  parts=['char('+str(ord(q))+')' for q in seq]
  while len(parts)>1:
   parts=['concatenate('+','.join(parts[i:i+16])+')' if i+1<len(parts) else parts[i] for i in range(0,len(parts),16)]
  return parts[0]
 src='substitute("'+init[2:]+a.translate(tab)+' '+D+' '+b.translate(tab)+spell('\n')+'",char(32),"")'
 for c,key in sorted(tags.items(),key=lambda it:counts[it[0]]+1000000*(it[0] in alpha)):
  src='substitute('+src+',char('+str(ord(key))+'),'+chars(table(c))+')'
 return '@(concatenate(char(68),char(10),'+src+'))\n'
wrap={'enigma2d15':emit}
prior={'floip':floip}
labels={'enigma2d15':['Enigma-2D','Directional rectangular grid with cell arithmetic and loops / C WASI']}
def register(reg):
 reg('enigma2d15','sun56015b',[],[('++++++++[>++++++++<-]>+.','A'),('D\nR'+'+'*66+'.','B'),('+++++>+++[<++>-]<.','\\x0b'.encode().decode('unicode_escape')),('++D\n.LL','\\x02'.encode().decode('unicode_escape'))],'esolangs.org/w/index.php?title=Enigma-2D&oldid=74228')
