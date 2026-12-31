import string,collections
D='__INSERT_TABLE__'
class Src(str):pass
def ins(c):
 t=str(ord(c))
 return t[::-1]+'!'+'%'*len(t)
def table(d,k):return d.translate({ord(c):ins(c) for c in set(d)})
def emit(s):
 assert s.isascii()
 p=Src(D.join(table(t,'') for t in s.split(D))+'@\n')
 p.target=s
 return p
def worm(p):
 s=p.target
 abc='0123456789abcdefX'
 letters=[c for c,n in collections.Counter(s.replace(D,'')).most_common() if c not in abc]
 pool=[c for c in string.ascii_letters+string.punctuation if c not in abc+'!%@$#&~"\'\\`']
 lut=dict(zip(letters,pool+['~'+c for c in pool]))
 assert len(letters)==len(lut)
 expr='`'+D.join(t.translate(str.maketrans(lut)) for t in s.split(D))+'@`'
 rules=[]
 def sub(a,b):
  rules.append('(`'+a+'`,`'+b+'`)')
 for c in abc[:10]:sub(c,'~'+c)
 for c in abc[:10]:sub('~'+c,ins(c).replace('!%%','&'))
 for c in sorted(letters,key=lambda c:-len(lut[c]))+list(abc[10:]):sub(lut.get(c,c),ins(c).replace('!%%','&'))
 sub('&','!%%')
 return 'fn main() ! io { print(fold(['+','.join(rules)+'], '+expr+', fn(acc, (a,b)) => replace(acc, a, b))) }\n'
wrap={'knight59':emit}
bridges={'worm':worm}
labels={'knight59':['KnightJump','Toroidal knight steps, diagonal integers, stack machine / C WASI']}
tests={'knight59':[('2 3+;@','5\n'),('27!@','H'),('8$*;@','64\n'),('S  @\n  ; \n 4 ','4\n')]}
bad={'knight59':'%@'}
refs={'knight59':'github.com/artemiyblosch/KnightJump/tree/2e86b15988aa0e05516153ab3f138623bcffb857'}
def register(reg):reg('knight59','sky58059c',[],tests['knight59'],refs['knight59'])
