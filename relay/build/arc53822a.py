import orbit32a,itertools,string,collections
D='__INSERT_TABLE__'
A='0123456789abcdefX'
head='DONT YOU LECTURE ME WITH YOUR THIRTY DOLLAR HAIRCUT\n'
class Frame(str):pass
def frame(s,z):
 y=Frame(z);y.o=getattr(s,'o',s)
 return y
# Use a fixed table for the 17 payload characters, followed by ASCII.
alpha=A+''.join(chr(i) for i in range(1,128) if chr(i) not in A)
addr=dict(zip(alpha,map(''.join,itertools.product('123456789',repeat=3))))
def init(c):
 q,r=divmod(ord(c),9);return ('9'+addr[c])*q+(str(r)+addr[c] if r else '')
def variable22(s):
 assert s.isascii()
 start=''.join(init(c) for c in alpha if c in s or c in A)
 return frame(s,start+D.join(x.translate({ord(c):'O'+addr[c] for c in alpha}) for x in s.split(D)))
def code(c):return 'Prt 1\nOut '+addr[c]+'\n'
def neu22(s):
 start='Let 1 79\n'+''.join('Let '+addr[c]+' '+addr[c]+'\n' for c in alpha if c in s.o or c in A)
 start+=''.join('Let '+str(i+2)+' '+str(48+i)+'\n' for i in range(1,10))
 start+=''.join('Prt '+str(int(c)+2)+'\n' for c in s[:s.index('O')])
 return frame(s,start+D.join(x.translate({ord(c):code(c) for c in alpha}) for x in s.o.split(D))+'Halt')
def thirty22(s):return frame(s,head+'🗿'+s+'🗿\n🖨')
def secret22(s):
 assert '"' not in s
 return frame(s,'⎕ <- "'+s+'"')
def table(d,k):
 if k=='variable22':return d.translate({ord(c):'O'+addr[c] for c in A})
 return d.translate({ord(c):code(c) for c in A})
def live(s):
 if not hasattr(s,'o'):return orbit32a.livecode(s)
 # Static segments are compacted separately from the direct table lookup.
 z=s.o
 chars=A+''.join(c for c,n in collections.Counter(z.replace(D,'')).most_common() if c not in A)
 keys='ghijklmnqsvwxyzGHIJKLMNQSVWY!#%()*+,-./:;<=>?[]_^|~'
 keys=list(keys[:-4])+[x+y for x in keys[-4:] for y in keys[:-4]]
 mp=dict(zip(chars,keys));assert len(mp)==len(chars)
 def enc(t):return ''.join(c if c in A else mp[c] for c in t)
 a,b=z.split(D)
 prefix=s[:s.index('Prt 1\nOut ')]
 # Collapse initialization commands too. Temporary keys disjoint from expansion text.
 prefix=prefix.replace('Prt ','@').replace('\n','&').replace('Let ','$')
 def pack(x,y,available):
  subs=[]
  for token in available:
   if token in x+y:continue
   score=25;best=None
   for n in (2,3,4,6,8,12,16,20):
    c=collections.Counter(t[i:i+n] for t in (x,y) for i in range(len(t)-n+1))
    if not c:continue
    chunk=c.most_common(1)[0][0]
    v=(x.count(chunk)+y.count(chunk))*(n-1)-n
    if v>score:best=chunk;score=v
   if not best:break
   x=x.replace(best,token);y=y.replace(best,token);subs.insert(0,(token,best))
  return x,y,subs
 a,b,exp=pack(enc(a),enc(b),'prtuPoO@$&')
 prefix,_,static=pack(prefix,'','bcdefghijkmnpqsvwxyz')
 payload=a+D+b
 def expr(t):return orbit32a.livecode(t)[6:-10]
 def rep(x,y):return 'replace '+expr(x)+' with '+expr(y)+' in v\n'
 rules=exp+[(c,mp[c]) for c in A]+[(mp[c],code(c).replace('\n','&')) for c in reversed(chars)]
 def apply(rules):
  groups=[]
  for n,items in itertools.groupby(rules,key=lambda e:len(e[0])):
   text=' '.join(x+y.replace(' ','Z') for x,y in items)
   groups.append(f'repeat for each word pair in "{text}"\nreplace char 1 to {n} of pair with char {n+1} to -1 of pair in v\nend repeat\n')
  return ''.join(groups)
 return 'set the caseSensitive to true\nput '+expr(payload)+' into v\n'+apply(rules)+'put '+expr(prefix)+' & v & '+expr(s[s.rindex('Halt'):].replace('\n','&'))+' into v\n'+apply(static)+rep('Z',' ')+rep('@','Prt ')+rep('$','Let ')+rep('&','\n')+'write v to stdout'
wrap={f.__name__:f for f in (secret22,thirty22,neu22,variable22)}
labels={
 'secret22':['SecretLang','Integer statements, expressions and standard output / CPython WASI'],
 'thirty22':['DONT YOU LECTURE ME WITH YOUR THIRTY DOLLAR LANGUAGE','Queue and print profile / CPython WASI'],
 'neu22':['Neucomp','Register arithmetic and conditional output / WASI SDK 35'],
 'variable22':['Variable','3D cell operations, loops and output / WASI SDK 35']}
tests={
'secret22':[(r'\x#int; x <- 6; ⎕ <- x × 7','42'),('⎕ <- 19 mod 6','1'),(r'\x#int; x <- 15; x <- x + 3; ⎕ <- x ÷ 2','9')],
'thirty22':[(head+'🗿A🗿🗿B🗿🖨','A'),(head+'🗿A🗿🗿B🗿🖨🖨','AB'),(head+'🗿Hello, World!🗿\n🖨','Hello, World!')],
'neu22':[('Let 1 2\nLet 2 2\nALU 1 2 + 3\nOut 3','4'),('Let 1 6\nLet 2 7\nALU 1 2 * 1\nOut 1','42'),('Let 1 65\nLet 2 4\nIf 1 > 2\nPrt 1\nEnd\nHalt','A')],
'variable22':[('51115111U111','10'),('9222S3222D222U222','5'),('2111J1113121D111K111U121','6')]}
bad={'secret22':'⎕ <- y','thirty22':head+'🖨','neu22':'Let 1 a','variable22':'O012'}
def register(reg):
 def extend(k,v,args,t,r):
  if k=='livecodescript':reg(k,v,['-B','/tools/arc53822a/live.py'],t+[('put "aBa" into v\nreplace "a" with "XY" in v\nwrite v to stdout','XYBXY')],r)
 orbit32a.register(extend)
 for k in wrap:
  ref='esolangs.org/wiki/'+labels[k][0].replace(' ','_')
  if k in ('variable22','neu22'):reg(k,'arc53822a',[k],tests[k],ref)
  else:reg(k,'python',['-B','/tools/arc53822a/'+k+'.py'],tests[k],ref)
def hole(s):
 import json
 return '?[^['+json.dumps(s[::-1].replace(D[::-1],D))+']]'
