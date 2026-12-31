D='__INSERT_TABLE__'
class Program(str):pass
def lazy(c):return 'r' if c=='\n' else '.'+c
def loop(c):return 'P['+str(ord(c))+']'
def pickup(c):return '*'+c
def table(d,k):
 for key,fn in [('lazy18',lazy),('wloop18',loop),('rooms18',pickup)]:
  d=d.translate({ord(c):fn(c) for c in set(d)})
  if key==k:return d
 raise ValueError(k)
def emit(s,prefix,fn,suffix):
 assert s.isascii()
 m={ord(c):fn(c) for c in set(s)}
 v=Program(prefix+D.join(t.translate(m) for t in s.split(D))+suffix)
 v.raw=getattr(s,'raw',s)
 return v
def ips(s):
 # The program streams one scalar at a time across three syntactic layers.
 import re
 body=': DIGIT 48 + " * " !CHAR ; : SHOW " *P*[ " DUP 100 >= JA? 100 /MOD VERT DIGIT DUP 10 < JA? 0 DIGIT DANN DANN DUP 10 >= JA? 10 /MOD VERT DIGIT DANN DIGIT " *] " ; : PUT DUP 10 = JA? WEG 114 SHOW NEIN: 46 SHOW SHOW DANN ; : OUT PDUP WEG + JE I @B PUT NUN ; " A**= " SCHREIB 10 !CHAR " >*T*| " SCHREIB 40 SHOW '
 for t in re.findall('[^"\\n]+|.',s.raw,re.S):
  if t in ('"','\n'):body+=str(ord(t))+' PUT '
  else:body+='" '+t+' " OUT '
 return body+'105 SHOW 41 SHOW 64 !CHAR\n'
wrap={'ips18':ips,'rooms18':lambda s:emit(s,'A**=\n>',pickup,'@'),'wloop18':lambda s:emit(s,'T|',loop,''),'lazy18':lambda s:emit(s,'(',lazy,'i)')}
labels={k:[n,t+' / CPython WASI'] for k,n,t in [
 ('ips18','IPS','Threaded words, extended memory and linear screen'),
 ('rooms18','Rooms','Single room pointer and pickup stack'),
 ('wloop18','WLoop','Predicate search and bounded register loops'),
 ('lazy18','Lazy Bird','Normal-order combinator reduction')]}
refs={k:'esolangs.org/w/index.php?title='+labels[k][0].replace(' ','_')+'&oldid='+v for k,v in [('rooms18','146898'),('lazy18','70825'),('wloop18','53578')]}
refs['ips18']='github.com/amsat-dl/IPS/blob/8059b35ac402d19785cc7c4ffce390901780f5fe/Documentation/IPS%20Language%20Reference%20Manual%20Draft%20F.txt'
controls={
'ips18':[('6 11 * !CHAR','B'),(': STEP 65 68 JE I !CHAR NUN ; STEP','ABC'),('" abc " SCHREIB 10 !CHAR','abc\n'),(': READ PDUP WEG + JE I @B 1 + !CHAR NUN ; " bzs " READ','c{t')],
'rooms18':[('>*a*b~*c@','ac'),('>!*h*i@','i'),('> v\n  >*k@','k'),('>*h*e*l*l*o* *w*o*r*l*d*!@','hello world!')],
'wloop18':[('T|65+P[65]','B'),('X[T]F|X[65+]P[65]','B'),('T|3[65+P[65]]','BCD'),('T|65-P[65]','@')],
'lazy18':[('(.a.bi)','ab'),('((k.X.Y)i)','X'),('((0.X.Y)i)','Y'),('`ri','\n'),('(((s k k).Xi))'.replace(' ',''),'X')]}
controls['rooms18']=[('A**=\n'+s,t) for s,t in controls['rooms18']]
bad={'ips18':'2 bogus','rooms18':'A**=\n>*','wloop18':'T|1[P[1]','lazy18':'(.a'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc53818a/run.py',k],controls[k],refs[k])
