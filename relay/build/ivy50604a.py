import json,string
D='__INSERT_TABLE__'
ABC='0123456789abcdefX'
class Source(str):pass
def chunked(s,f,head='',tail=''):
 assert s.isascii() and s.count(D)==1
 t=Source(head+D.join(f(x) for x in s.split(D))+tail)
 t.raw=getattr(s,'raw',s)
 return t
def construct():
 words={n:c for n,c in enumerate('012345678n')}
 todo=list(words)
 for n in todo:
  for k,val in zip('ifIFdbDBs',[n+1,n+5,n+10,n+25,n-1,n-5,n-10,n-25,n*n]):
   if 0<=val<256 and val not in words:
    words[val]=words[n]+k;todo.append(val)
 return {n:words[n]+'a' for n in range(128)}
g=construct()
def gold(s):return s.translate(g)
def flux(s):
 assert '"' not in s and '\n' not in s
 return chunked(s,str,'<@eR,lm<"','"')
def novice(s):
 raw=s.raw
 free=iter(c for c in string.ascii_letters+string.digits+':;,.<>/?(){}[]%+$^&|' if c not in ABC)
 tags={c:c for c in ABC}
 for c in sorted(set(raw.replace(D,''))):
  if c not in tags:tags[c]=next(free)
 mem=D.join(x.translate(str.maketrans(tags)) for x in raw.split(D))
 pairs=[('!','<@eR,lm<"')]+[(v,g[ord(c)]) for c,v in tags.items()]
 rules=['~'+c+'-'+u for c,u in pairs]+['~#-"']
 labels=[x for c,u in pairs for x in [u,u+'=~']]+['"']
 return '\n'.join(['~!'+mem+'#','~']+rules+labels)+'\n'
def ala(n):
 choices=[]
 for t in range(14):
  for head in ['a'*t]+(['a'*int(t**.5)+'h'] if int(t**.5)**2==t else []):
   d=n-10*t
   choices.append('c'+head+'g'+('a'*d if d>=0 else 'b'*(-d))+'i')
 return min(choices,key=len)
al={k:ala(k) for k in range(128)}
def alb(s):return s.translate(al)
def fifo(s):return s.translate({n:'p'+chr(n)+'Q' for n in range(128)})
def umple(s):
 data=s.raw
 assert data.isascii()
 return ('class Tape { text; public static void main(String[] args) { Tape m = new Tape('+json.dumps(data)+'); '
  +'String[] code = {'+','.join(json.dumps(fifo(al[n])) for n in range(128))+'}; '
  +'System.out.print("'+fifo('aaaaaaaaaad')+'"); '
  +'for (int i=0; i<m.getText().length(); i++) { System.out.print(code[m.getText().charAt(i)]); } } }\n')
wrap={'novice04':novice,'fluxes04':flux,'goldpp':lambda s:chunked(s,gold),'umple04':umple,'queuebe':lambda s:chunked(s,fifo),'albabet':lambda s:chunked(s,alb,'aaaaaaaaaad')}
def dyn(s,k):
 if k in ('fluxes04','goldpp'):return gold(s)
 if k=='queuebe':return fifo(alb(s))
 if k=='albabet':return alb(s)
 return s
labels={
 'novice04':['Novice','Label-dependent string rewriting with printed substitutions'],
 'fluxes04':['Flux (Esolangist)','Toroidal instruction pointer, literal stacks, guards and marks'],
 'goldpp':['Goldfish++','Accumulator macros, square, arithmetic, storage and loops'],
 'umple04':['Umple','Model attributes, generated constructors and getters, embedded Java statements'],
 'queuebe':['Queue-based esolang','Single-character FIFO, discard, output and comments'],
 'albabet':['Albabet','Arithmetic with independent multiplier and ASCII output']}
urls={'novice04':'Novice&oldid=25376','fluxes04':'Flux_(Esolangist)&oldid=177780','goldpp':'Goldfish%2B%2B&oldid=205465','queuebe':'Queue-based_esolang&oldid=191276','albabet':'Albabet&oldid=189601'}
def model(decl,body):
 return 'class Box { '+decl+' public static void main(String[] args) { '+body+' } }'
tests={
 'novice04':[('a\na-Hi!_*\nHi!_*\n','Hi!\n'),('a\na=b\nb\nb-hi\nhi','hi'),('xyz\nx-none\ny-_a_b__\n_a_b__','=-_')],
 'fluxes04':[('67*.@','42'),('>0"!olleH"l,Re@'.replace('l,R','ml,R'),'Hello!'),('v  \n>23+.@','5'),('0:).@\n  >4.@','4')],
 'goldpp':[('8sia','A'),('3[od]','3\n2\n1\n'),('6sl1vo','36\n'),('2FFIia','?')],
 'umple04':[(model('name;','Box b = new Box("test"); System.out.print(b.getName().toUpperCase());'),'TEST'),(model('Integer x;','Box v = new Box(39); System.out.println(v.getX()+3);'),'42\n'),(model('String a; String b;','Box v = new Box("nil","xy"); System.out.print(v.getB()+v.getA());'),'xynil')],
 'queuebe':[('pApBpCqQQ','BC'),('p!!comment!Q','!'),('pHpip!QQQ','Hi!')],
 'albabet':[('aaaaaaaahi'+'i','@@'),('aaaaaaaaaad'+'aaaaaaga'+'aaaai','A'),('aaaaaaaaaejcaagaaaaaaaai',','),('aaaaaaaahai','A')]}
bad=dict(novice04='a\nx\nx',fluxes04='30/.@',goldpp='2[d',umple04=model('a;','Box b = new Box();'),queuebe='Q',albabet='ak')
def register(reg):
 for k in labels:
  ref='esolangs.org/w/index.php?title='+urls[k] if k in urls else 'en.wikipedia.org/w/index.php?title=Umple&oldid=1392266017'
  reg(k,'python',['-B','/tools/ivy50604a.py',k],tests[k],ref)
