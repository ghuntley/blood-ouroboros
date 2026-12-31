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
 keys=[c for c in 'ghijklmnopqrstuvwxyzBCDEFGHIKLMNOPRSTUWY ,./;<>[]()=^|%&*' if c not in reserved]
 marks=iter(keys+['~'+k for k in keys]+[':'+k for k in keys]+['?'+k for k in keys])
 codes={k:k for k in abc if k not in reserved}
 codes.update({c:next(marks) for c in chars if c not in codes})
 def pack(v):return v.translate(str.maketrans(codes))
 d=q(D)+''.join(repl(k,codes[k]) for k in abc if codes[k]!=k)
 swaps=''.join(repl(codes[c],enc(c)) for c in reversed(chars))
 body='('+q(pack(a))+'+'+d+'+'+q(pack(b))+')'+swaps
 return form.replace(quote+'X'+quote,q(prefix)+'+'+body+'+'+q(suffix[:-1]))
prefix='+'*62
suffix='\n'
def enc(c):
 n=ord(c)-62;assert -62<=n<66
 return '@'+'+'*n+'-'*(-n)+',!'
cases=[('++++++++++@(-)@!(-@!+++++++@!)!++,+,','HI'),('++@+@!,!,','\2\3'),('++(-)+,','\1'),(emit('ab4\n'),'ab4\n')]
bad=[b'!',b'+(,']

form="display('X')\n"
wrap={'queued00':emit}
labels={'queued00':['@!+-()','Byte accumulator, queue and loops / C WASI']}
def register(reg):
 reg('queued00','sun56000d',[],cases,'esolangs.org/wiki/@!%2B-()')
