import string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
numerals='GCU CGU AAU GAU UGU CAA GAA GGU CAU AUU UUA AAA AUG UUU CCU UCU ACU UGG UAU GUU'.split()
def literal(i):
 assert 0<=i<400
 return 'CAA'+numerals[i//20]+numerals[i%20]+'AUU'
codes={i:literal(i) for i in range(128)}
def table(d,k):return d.translate(codes) if k=='codon59' else d
class Src(str):pass
def emit(s):
 assert s.isascii()
 v=Src('AUG'+D.join(t.translate(codes) for t in s.split(D))+'UAA')
 v.target=s
 return v
def humo(program):
 s=program.target
 letters=A+''.join(c for c in string.ascii_letters+string.punctuation if c not in A+'ACGU{};"\\@!?')
 symbols=A+''.join(sorted(set(s.replace(D,''))-set(A)))
 assert len(symbols)<=len(letters)
 keys=dict(zip(symbols,letters))
 rules=''.join(k+'{'+literal(ord(c))+'}' for c,k in keys.items())
 body=D.join(t.translate(str.maketrans(keys)) for t in s.split(D))
 return rules+'!{AUG}?{UAA}@{!'+body+'?}@'
wrap={'humo59':humo,'codon59':emit}
labels={'humo59':['Humo','Recursive production definitions and terminal expression evaluation / C WASI'],'codon59':['Codon','Base-20 register machine and Unicode output / C WASI']}
refs={'humo59':'github.com/fpetrola/humo/tree/bb4838401807f0840384992dc2a5dc0d82305b73','codon59':'esolangs.org/w/index.php?title=Codon&oldid=187371'}
tests={
 'humo59':[('a{XY}b{aa}b','XYXY'),('ab{!}to{ababa}to','!!a'),('x{ONE}y{TWO}yx','TWOONE'),('a{Q}b{R}z{abba}z','QRRQ')],
 'codon59':[('AUG CAA GAU AUG AUU UAA','H'),('AUG CAA GCU GAA CGU CAA GCU GGU UUU AUU UAA','*'),('AUG CAA GAU CAA GAU CAA GCU GCU AAU AUU UAA','A'),('AUG UGU CAA GCU AAU GGU AUG CAA UGU GCU AUU UAG','P')]}
bad={'humo59':'x{ab','codon59':'AUG CAA GCU UAA'}
def register(reg):
 for k in wrap:reg(k,'sky58059a',[k],tests[k],refs[k])
