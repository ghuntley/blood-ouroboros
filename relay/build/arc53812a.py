# SPDX-License-Identifier: MIT
import json
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def adj(a,b):
 d=(b-a)%16
 return '+<'*d if d<9 else '-<'*(16-d)
def nib(n):
 h,l=divmod(n,16)
 return adj(0,h)+'v<'+adj(15-h,l)+'v<.'+adj(15-l,0)
def cata(n):return ':!O'+''.join('C'+'D'*int(z) for z in str(n)[::-1])+';'
def shop(n):return f'Person {n+1} will pay for his order\n'
def hai(n):return f'|{n:04d}\n$1!oooo\nooooo\n'
def body(c):return 'ps'+''.join('w'+'s'*int(i) for i in bin(ord(c))[3:])+'o'
def header(nums):
 return 'Welcome to C-Shop\nThe big C costs $16\nThe small c costs $1\n'+''.join(f"Person {i+1} buys {i//16} big C's and {i%16} small c's\n" for i in nums)
def sdo(c):return '['+chr(c)+']'
enc={'cata12':cata,'hai12':hai,'nib12':nib,'shop12':shop,'sdo12':sdo}
def dyn(d,k):return (d[::-1] if k=="cata12" else d).translate({n:enc[k](n) for n in range(256)})
class Src(str):pass
def generate(k,raw):
 raw=raw.encode().decode('latin1');assert raw.count(D)==1
 pre=''
 if k=='shop12':pre=header(sorted(set(map(ord,raw+alpha))))
 r=Src(pre+D.join(p.translate({i:enc[k](i) for i in range(256)}) for p in raw.split(D))+("\n" if k in ("cata12","nib12") else ""))
 r.raw=raw;r.pre=pre;r.k=k
 return r
spec={
 'nib12':('Niblet',90801,'Tape, nibble merge and conditional skip',[(nib(65),'A'),('+<v<.','\x10'),('+<+<v<+<v<.','.')]),
 'cata12':('CATASTROPHICA',191511,'Decimal positions and variable updates',[(':BCDD;:B{D}DCD;:OB{D};','3'),(':OCDCDD;','21'),(':BCDD;:B{D}E;:B{DD}!DCD;:OB{DD};','1')]),
 'hai12':('Haifuckqueue',191844,'Stack, arithmetic and 5/7/5 stanzas',[(hai(79),'O'),('|2p|3\n+d3!ooo\nooooo','5'),('|9p|8\n*d3!ooo\nooooo','72')]),
 'shop12':('C-Shop',116325,'Purchases and account totals',[(header([65])+shop(65),'A'),(header([66,67])+shop(67)+shop(66),'CB'),(header([33])+"Person 34 buys 2 big C's and 0 small c's\n"+shop(33),'A')]),
 'sdo12':('SDOTOS',118061,'Hexagon, Stopwatch and function calls',[('ssww!','8'),('h[$]sswg[$][$]!','12'),('iAfptiBf','AB')])}
wrap={k:(lambda raw,k=k:generate(k,raw)) for k in spec}
bridges={}
labels={k:[name,desc+' subset / C WASI'] for k,(name,rev,desc,tests) in spec.items()}
def register(reg):
 for k,(name,rev,desc,tests) in spec.items():reg(k,'arc53812a',[k],tests,'esolangs.org/w/index.php?oldid='+str(rev))

# One Stopwatch routine per data byte. Lane 32 optionally adds Splaytime.
def sdo14(s):
 combined=hasattr(s,'orig')
 raw=s.orig.data if combined else s.data
 def emit(t):
  if combined:t=''.join('{0|'+str(ord(c))+'.' for c in t)
  return ''.join(map(body,t))
 def code(c):return emit(str(ord(c))+' !$ ')
 assert raw.isascii()
 keys=list('ghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ')+list('!@#$%^&*()_+-=;:,.<>/?{}|~')
 mapping={c:c for c in alpha}
 for c in sorted(set(raw)):
  if c not in mapping:mapping[c]=keys.pop(0) if keys else None
 defs=''.join('h['+v+']'+code(c)+'g' for c,v in mapping.items() if v)
 trans={ord(c):'['+v+']' if v else code(c) for c,v in mapping.items()}
 return defs+D.join(x.translate(trans) for x in raw.split(D))+emit('\n')+(body('\n') if combined else '')+'\n'
def agena(s):
 a,b=s[:-1].split(D)
 return "s := '"+D+"';"+''.join("s := replace(s,'"+c+"','["+c+"]');" for c in alpha)+"print('"+a+"' & s & '"+b+"');\n"
wrap['sdo12']=sdo14
bridges['agena']=agena

# Keep the slot alphabet intact. Expand multi-character keys before single keys.
def pack(s):
 import collections
 abc='ghijklmnpqrstuwxyzABEFGHIJKLMNPQRSTUVWYZ'
 if s.k=="cata12":abc=abc.replace("mn","mno")
 keys=list(abc)+['_'+x+y for x in abc for y in abc]
 index={x:x for x in alpha}
 if s.k=="cata12":index[chr(96)]=chr(96)
 for c,_ in collections.Counter(s.raw).most_common():
  if c not in index:index[c]=keys.pop(0)
 text=D.join(x.translate(str.maketrans(index)) for x in s.raw.split(D))
 rules=[(v,enc[s.k](ord(k))) for k,v in sorted(index.items(),key=lambda item:-len(item[1]))]
 return text,rules

# Restore Stopnotstop order at runtime with the native SREVERSE function.
def taql(s):
 text,rules=pack(s)
 expr='SREVERSE("'+text[::-1].replace(D[::-1],D)+'")'
 assert chr(96)+'22'+D in expr
 for a,b in rules:expr="REPLACE("+expr+", '"+a+"', '"+b+"')" 
 return "CALC "+expr+'\n'
bridges["taql02"]=taql

# Remap table characters before expanding account lookups containing decimal digits.
def saurav(s):
 from collections import Counter
 raw=s.raw
 assert raw.endswith('\n')
 raw=raw[:-1]
 abc='ABCDEFGHIJKLMNOQRSTUVWYZgjkmqtuvxz'
 pool=list(abc)+['_'+x+y for x in abc for y in abc]
 index={c:pool.pop(0) for c,_ in Counter(raw+alpha).most_common()}
 text=D.join(x.translate(str.maketrans(index)) for x in raw.split(D))
 rules=[]
 for i,n in enumerate([8192,1024,128,16,4]):
  if chr(92) not in index:break
  pat=index[chr(92)]*n
  if text.count(pat)<50:continue
  tag='!'+abc[i]
  text=text.replace(pat,tag)
  rules.insert(0,(tag,pat))
 rules.extend((c,index[c]) for c in alpha)
 rules.extend((v,shop(ord(c))) for c,v in sorted(index.items(),key=lambda item:-len(item[1])))
 return ('s = "'+text+'"\n'+''.join('s = replace (s) '+json.dumps(a)+' '+json.dumps(b)+'\n' for a,b in rules)+'print '+json.dumps(s.pre)+' + s + '+json.dumps(shop(10)[:-1])+'\n')
bridges['sauravcode']=saurav
def cupcake(s):
 text,rules=pack(s)
 return 's = "'+text+'"\n'+''.join('s = replace(s, "'+a+'", "'+b+'")\n' for a,b in rules)+'show(s)\n'
bridges['cupcake']=cupcake

# Emit stanzas via a template. Character indexing limits upstream quoting costs.
def compact(s):
 from collections import Counter
 abc='ghijklmnopABCDEFGHIJKLMNOQRSTUVWYZ'
 letters='qrstuvwxyz'
 translate=str.maketrans('0123456789',letters)
 def block(c):return hai(ord(c))[:5].translate(translate)+'~'
 index={c:c for c in alpha}
 for c,n in Counter(s.raw).most_common():
  if c not in index:index[c]=abc[len(index)-len(alpha)] if len(index)-len(alpha)<len(abc) else block(c)
 text=D.join(x.translate(str.maketrans(index)) for x in s.raw.split(D))
 runs=[]
 for i,n in enumerate((1024,128,16,4)):
  tag='@'+abc[i]
  p=index['^']*n
  if text.count(p)>4:
   text=text.replace(p,tag);runs.insert(0,(tag,p))
 alphabet=alpha+abc+letters+'!*?'
 def key(c):return '(a character: '+str(alphabet.index(c)+1)+')'
 def replace(v,x,y):return v+' replace: '+x+' with: '+y+'. '
 def literal(s):return "['"+s+"']"
 code=">> s := "+literal(text)+". >> a := "+literal(alphabet)+". >> b := ['|q!*?~']. "
 for x,y in runs:code+=replace('s',literal(x),literal(y))
 for c,x in index.items():
  if len(x)>1:continue
  code+=">> t := b. "
  for mark,z in zip('!*?',block(c)[2:5]):code+=replace('t',key(mark),key(z))
  code+=replace('s',key(x),'t')
 for i,c in enumerate(letters):code+=replace('s',key(c),key(str(i)))
 return code+"s replace: ['~'] with: ['\\n$1!oooo\\nooooo\\n']. Out write: s.\n"
bridges['citrine']=compact
