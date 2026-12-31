import teamjsax as old
import teamesoa as prior_bits
D=old.D
def invert(s):return s.translate(str.maketrans('01','10'))
def table(s):return s.translate({i:invert(old.emit(chr(i))) for i in range(128)})
def emit(s):
 assert set(s.replace(D,''))<={'0','1'}
 x=old.Program(invert(s))
 x.target=getattr(s,'target','')
 return x
def elo(p):
 # Rare symbols use two nibbles. This keeps the number of nested
 # replaceAll calls low enough for the Elo guest's evaluator.
 from collections import Counter
 s=p.follow.target
 alpha="0123456789abcdefX"
 nibbles='ABCDEFGHIJKLMNOP'
 codes={c:c for c in alpha}
 codes.update({'0':'Q','1':'R',chr(92):'S'})
 def code(c):return codes.get(c,nibbles[ord(c)%16]+nibbles[ord(c)//16])
 x=D.join(v.translate({i:code(chr(i)) for i in range(128)}) for v in s.split(D))
 for oldtext,key in [('S'*8,'T'),('S'*4,'U'),('S'*2,'V')]:
  x=x.replace(oldtext,key)
 pairs=[]
 chunks=x.split(D)
 for tag in 'Zghijl':
  hist=Counter()
  for chunk in chunks:
   hist.update(map(''.join,zip(chunk,chunk[1:])))
  pair=hist.most_common(1)[0][0]
  chunks=[chunk.replace(pair,tag) for chunk in chunks]
  pairs.append((tag,pair))
 x=old.lit('Y'+D.join(chunks),'elo')
 def repl(c,v):
  nonlocal x
  x='replaceAll('+x+','+old.lit(c,'elo')+','+old.lit(v,'elo')+')'
 for tag,pair in reversed(pairs):repl(tag,pair)
 repl('0','Q')
 repl('1','R')
 repl('T','SSSSSSSS')
 repl('U','SSSS')
 repl('V','SS')
 for i,k in enumerate(nibbles):repl(k,invert(old.emit(chr(i)))[:8])
 counts=Counter(s)
 for c in sorted(codes,key=lambda c:counts[c]+1000000*(c in alpha)):repl(codes[c],invert(old.emit(c)))
 repl('Y',invert(old.head))
 repl('0','`0')
 repl('1','`1')
 return x+"+'k'"
tables={'minebit15':table,'phonelogic':lambda d:prior_bits.runbits(table(d),'phonelogic')}
wrap={'minebit15':emit}
prior={'elo':elo}
labels={'minebit15':['Minebit','Finite bit tape, conditional skip and flip, first pass from all ones / C WASI']}
def register(reg):
 reg('minebit15','sky58015e',[],[('0101','1010'),('1 10','001'),('0000','1111'),('11-00-11','001100')],'esolangs.org/w/index.php?title=Minebit&oldid=208923')
