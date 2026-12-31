import string
from collections import Counter
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
class Program(str):pass
def shift(n):return ('Mi' if n>0 else 'My')+abs(n)*'a'+'w ' if n else ''
def atom(c):
 n=ord(c)-52
 if n>=24:
  return 'G'+shift(n-46)+'Meaw '+shift(46-n)+'H'
 return shift(n)+'Meaw '+shift(-n)
rules=[('HG',''),('G',shift(46)),('H',shift(-46))]
def dyn(d,k):
 r=d.translate({ord(c):atom(c) for c in set(d)})
 for a,b in rules:r=r.replace(a,b)
 return r
def stage(s):
 assert s.isascii()
 t=Program(shift(52)+D.join(dyn(p,'meaw501') for p in s.split(D))+'\n')
 t.raw=s;return t
def bsl(t):
 def q(s):return '"'+s+'"'
 def assign(name,x):code.append(name+'='+x+';')
 def replace(name,a,b):assign(name,'StrReplace('+name+','+q(a)+','+q(b)+')')
 def section(name,s):
  # Substitution alphabet excludes every instruction and temporary.
  alphabet=''.join(c for c in string.ascii_letters+string.digits if c not in 'MiyeawHGZ')
  tags=iter(list(alphabet)+['~'+c for c in alphabet]+['!'+c for c in alphabet])
  keys={c:next(tags) for c,_ in Counter(s).most_common()}
  text=s.translate(str.maketrans(keys))
  phrases=[]
  for width in (32,16,8):
   for phrase,n in Counter(text[i:i+width] for i in range(0,len(text)-width,width)).most_common(14):
    if n<18 or '_' in phrase or 'Z' in phrase or phrase not in text:continue
    key='_'+alphabet[len(phrases)]+'Z'
    text=text.replace(phrase,key)
    phrases.append((key,phrase))
  assert __import__("functools").reduce(lambda a,r:a.replace(*r),phrases,text)==s.translate(str.maketrans(keys))
  assign(name,q(text))
  for key,phrase in phrases:replace(name,key,phrase)
  for c,k in reversed(keys.items()):replace(name,k,atom(c))
  for a,b in rules:replace(name,a,b)
 code=[]
 a,b=t.raw.split(D)
 section('LeftPart',a)
 section('RightPart',b)
 assign('Body',q(D))
 # Process lowercase a before any unary sequences are generated.
 for c in 'a'+alpha.replace('a',''):
  # Reserve e for later: it occurs in Meaw tokens.
  replace('Body',c,'Z' if c=='e' else atom(c).replace('Meaw','MNaw'))
 replace('Body','Z',atom('e'))
 replace('Body','MNaw','Meaw')
 for u,v in rules:replace('Body',u,v)
 code.append('Message('+q(shift(52))+'+LeftPart+Body+RightPart);')
 return ''.join(code)+'\n'
labels={'meaw501':['MeawLang','Unary words with cyclic byte arithmetic and repeated echo / WASI C']}
wrap={'meaw501':stage}
bridges={'onecbsl':bsl}
bad={'meaw501':'Mqaaw'}
def register(reg):
 reg('meaw501','sun56001d',[],[('Miaaw Meaw','\2'),('Miaaaaw Myaw Meaaw','\3\3'),('comment Myaw Miaaw Meaw','\1'),('Mi'+'a'*65+'w Meaw','A')],'esolangs.org/w/index.php?oldid=194117')
