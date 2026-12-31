from collections import Counter
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
class Program(str):pass
def table(s):return s.translate({ord(c):enc(c) for c in set(s)})
def emit(s):
 t=Program(prefix+D.join(map(table,s.split(D)))+suffix);t.raw=s
 return t
def parent(s):
 a,b=s.raw.split(D)
 quote=form[form.index('X')-1]
 def q(z):return quote+z.replace(chr(92),chr(92)*2).replace(quote,chr(92)+quote).replace('\n',r'\n')+quote
 def repl(k,v):return '.split('+q(k)+').join('+q(v)+')'
 chars=abc+''.join(c for c,_ in Counter(a+b).most_common() if c not in abc)
 reserved=set(''.join(enc(c) for c in chars))
 keys=[c for c in 'ghijklmnopqrstuvwxyzBCDEFGHIKLMNOPRSTUWY ,.;<[]()=^|*' if c not in reserved]
 marks=iter(keys+['>'+k for k in keys]+[':'+k for k in keys]+['?'+k for k in keys])
 codes={k:k for k in abc if k not in reserved}
 codes.update({c:next(marks) for c in chars if c not in codes})
 def pack(v):return v.translate(str.maketrans(codes))
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace(quote+'X'+quote,q(prefix)+'+'+body+'+'+q(suffix[:-1]))
words='Fa Rin Gora Jyiku Nahy Zeha'.split()
paths={}
letters=abc+''.join(chr(i) for i in range(128) if chr(i) not in abc)
for i,ch in enumerate(letters):
 j=i if i<17 else 17+(i-17)//6
 path=(j//6,j%6)+(() if i<17 else ((i-17)%6,))
 paths[ch]=path
def build():
 rows=[]
 def rune(n,vs,text):rows.append('Rune '+str(n)+'['+', '.join(map(str,vs))+']: '+text+'\n')
 ids={p:i+1 for i,p in enumerate(sorted({v[:j] for v in paths.values() for j in range(1,len(v)+1)}))}
 output={p:c for c,p in paths.items()}
 slots=list(range(2001,2007))
 def helper(p):
  n=3000+2*ids.get(p,0)
  for half in range(2):
   a=[]
   for k in range(half*3,half*3+3):
    a.extend([1000+ids.get(p+(k,),1),slots[k]])
   rune(n+half,a,'Fa Giyah Rin Gora Giyah Jyiku Nahy Giyah Zeha')
  return [n,n+1]
 start=helper(())
 for p,n in ids.items():
  rune(1000+n,[],'Ne '*n)
  if p in output:
   rune(4000+n,[],'Ne '*ord(output[p]))
   rune(n,[4000+n]+start,'Fa Mizo Rin Yah Gora Yah')
  else:rune(n,helper(p),'Fa Yah Rin Yah')
 for k in slots:rune(k,[],'Ne')
 rune(5000,start,'Fa Yah Rin Yah')
 # Initial bindings via the six variables are established by invoking slot one.
 rows[-7]='Rune 2001[5000]: Fa Yah\n'
 return ''.join(rows)+'Spell [2001, 2002, 2003, 2004, 2005, 2006]: Fa Yah '
prefix=build()
suffix='Gorpdne\n'
def enc(c):return ''.join(words[i]+' Yah ' for i in paths[c])
cases=[('Rune 1[]: Ne Ne\nSpell [1]: Fa Lafi Mizo Mizo','\2\2'),('Rune 1[]: Ne\nRune 2[1]: Fa Mizo\nSpell [2]: Fa Yah','\1'),('Rune 1[]: Ne Ne\nRune 2[]: Ne\nSpell [1,2]: Fa Rin Zi Rin Mizo','\3'),(emit('Test!\n'),'Test!\n')]
bad=[b'Spell []: Mizo',b'Spell [42]: Fa Yah']

form='print("X")\n'
wrap={'runesp00':emit}
labels={'runesp00':['Runespells','Rune references, stack, length and mutable bindings / C WASI']}
def register(reg):
 reg('runesp00','sky58000a',[],cases,'esolangs.org/wiki/Runespells')
