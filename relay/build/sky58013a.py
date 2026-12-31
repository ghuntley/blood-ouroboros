from collections import Counter
from string import ascii_letters
import json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
digits={0: '', 6: 'f', 9: '9', 60: '6', 90: '~', 66: 'ff', 69: 'f9', 96: 'f~', 99: '99', 3: "9'b", 51: "6'b", 84: "~'b", 33: "99'b", 36: "9'bf", 39: "9'b9", 63: "9'b6", 93: "9'b~", 1: "9'b'", 15: "6'b'", 24: "~'fb", 21: "~'9b", 16: "9'b'f", 19: "9'b'9", 61: "9'b'6", 91: "9'b'~", 2: "9'b'b", 57: "6''bb", 12: "~'9b'", 26: "9'b'bf", 29: "9'b'b9", 62: "9'b'b6", 92: "9'b'b~", 54: '6<><>bfb', 27: "6'9'bb", 81: '~<><>b9b', 30: '~<><>b6b', 126: "~'9b'f", 87: 'f~<><>b9b', 4: "f''b'bb", 7: "9<>'b'bb", 42: "9'b'6'b", 75: "9'b'~'b", 58: "6''b'bb", 18: "~<><>b9b'", 46: "f''b'bbf", 49: "f''b'bb9", 64: "f''b'bb6", 94: "f''b'bb~", 76: "9<>'b'bbf", 79: "9<>'b'bb9", 67: "9<>'b'bb6", 97: "9<>'b'bb~", 34: "6''b'bfb", 31: "6''b'b9b", 85: "6''b'bb'", 45: "6'b<><>bfb", 78: "~'b<><>bfb", 5: "f''b<>'bbb", 8: "9<>'b<>'bbb", 48: "99<><>b6'bb", 53: "6'<>'b'bbb", 59: "6''b<>'bbb", 14: "~<><>b6b'fb", 11: "~<><>b6b'9b", 86: "~'''b'bbb", 88: "~'''bb'bb", 72: "f~<><>b~'fbb", 56: "f''b<>'bbbf", 65: "f''b<>'bbb6", 95: "f''b<>'bbb~", 89: "9<>'b<>'bbb9", 68: "9<>'b<>'bbb6", 98: "9<>'b<>'bbb~", 10: "9'b'f<><>bfb", 13: "9'b'9<><>bfb", 55: "9'b'6<><>bfb", 52: "9'b'6<><>b9b", 82: "9'b'~<><>b9b", 44: "6''b<>'bbfb", 41: "6''b<>'bb9b", 116: "~<><>b6b'9bf", 119: "~<><>b6b'9b9", 28: "~'''bb'b6b", 106: "9'b'f<><>bfbf", 109: "9'b'f<><>bfb9", 25: "9'b'6<><>b9b'", 22: "9'b'~<><>bf9b", 20: "9'b'bf<><>bfb", 17: "9'b'bf<><>b9b", 23: "9'b'b9<><>bfb", 83: "9'b'b~<><>b9b", 32: "9'b'b~<><>b6b", 120: "~'9b'f<><>bfb", 117: "~'9b'f<><>b9b", 123: "~'9b'9<><>bfb", 40: "ff<><>b9'b'bfb", 37: "ff<><>b9'b'b9b", 43: "f9<><>b9'b'bfb", 70: "f~<><>b9'b'bfb", 73: "99<><>b9'b'bfb", 100: "9'b'ff<><>bffb", 103: "9'b'f9<><>bffb", 127: "9'b'9f<><>bf9b", 105: "6'b'f<><>b6'bb", 108: "6'b'9<><>b6'bb", 74: "~'''bb<>'bbfb", 71: "~'''bb<>'bb9b", 38: "f~<><>b6''b'bbb", 35: "99'<><>b9'b'bbb", 115: "9'b'ff<><>b6'bb", 118: "9'b'f9<><>b6'bb", 112: "9'b'9f<><>b~'bb", 50: "ff<><>b9'b<>'bbfb", 47: "ff<><>b9'b<>'bb9b", 80: "f~<><>b9'b<>'bbfb", 77: "f~<><>b9'b<>'bb9b", 114: "6'b'f<><>bfb''bb", 102: "6'b'9<><>b6''bbb", 110: "~<><>b6b'9bf<><>bfb", 107: "~<><>b6b'9bf<><>b9b", 113: "~<><>b6b'9b9<><>bfb", 111: "~'9b'f<><>bfb''bb", 124: "~'9b'f<><>b9'b'bb", 104: "9'b'ff<><>b9'b'b6b", 101: "6'b'9<><>b6''b'bbb"}
for i in (121,122,125):digits[i]=digits[126]+'<<>b'+digits[126-i]+'>b'
def alias(n):return 'Y'+chr(71+n//12)+chr(71+n%12)
declarations='data Zero :: *\ndata Succ :: * -> *\ndata N :: *\ninfix : :: * -> * -> *\n'
def treehead(n):
 return declarations+''.join('data '+alias(i)+' :: *\n~ '+alias(i)+' => '+('Succ '+alias(i-1) if i else 'Zero')+'\n' for i in range(n+1))+'~ Main => DoIO (PutStr (N'
def unit(n,k):
 if k=='only13':return '#'+str(n)+' . '
 if k=='nh13':return 'OUT '+str(n)+'\n'
 if k=='rot13':return '<'+digits[n]+'>F<>bb'
 if k=='enjamb13':return 'xxxxxx\n'+chr(n)+'\n'
 if k=='tree13':return ' : '+alias(n)
 raise KeyError(k)
def table(d,k):return d.translate({ord(c):unit(ord(c),k) for c in set(d)})
def make(s,k):
 assert s.isascii()
 if k=='enjamb13':
  pool=[chr(n) for n in range(33,127) if chr(n) not in A and n not in (34,39,92,123,125)]
  letters=sorted(set(s.replace(D,''))-set(A))
  assert len(letters)<=len(pool),(len(letters),len(pool))
  tags={**dict(zip(letters,pool)),**{c:c for c in A}}
  body=D.join(part.translate(str.maketrans(tags)) for part in s.split(D))
  post=E(19,0,11)+''.join(E(5)+tag+'\n'+E(19,ord(c),1,10) for c,tag in tags.items())
  p=Program(D.join(table(t,k) for t in body.split(D))+post)
  p.raw=body;p.post=post;p.lang=k
  return p
 pre,post={'only13':('','!'),'nh13':('','EXIT'),'rot13':('<>b','j'),'tree13':('','))'),'enjamb13':('','x'*19+'\n\n'+'x'*11)}[k]
 if k=='tree13':pre=treehead(max(map(ord,s+A)))
 p=Program(pre+D.join(table(t,k) for t in s.split(D))+post+'\n')
 p.raw=s;p.lang=k;p.pre=pre;p.post=post
 return p
def pack(t):
 freq=Counter(t.raw.replace(D,'')+A)
 avoid=set(''.join(unit(ord(c),t.lang) for c in freq)+A+'q')
 letters=''.join(c for c in ascii_letters if c not in avoid)
 keys=list(letters[:-8])+[a+b for a in letters[-8:] for b in letters[:-8]]
 mp=dict(zip([c for c,num in freq.most_common()],keys))
 assert len(mp)==len(freq)
 body=D.join(x.translate(str.maketrans(mp)) for x in t.raw.split(D))
 rules=[(c,mp[c]) for c in A]
 rules.extend((mp[c],unit(ord(c),t.lang)) for c in sorted(freq,key=lambda c:(-len(mp[c]),freq[c])))
 # Run-length expansion of common static symbols.
 pairs=[]
 key=mp.get(chr(92))
 if key:
  for i,k in enumerate((65536,16384,4096,1024,256,64,16,4)):
   tag='~'+chr(65+i)
   if key*k in body or pairs:
    body=body.replace(key*k,tag)
    pairs.append((tag,('~'+chr(66+i) if k>4 else key)*4))
 if t.lang in ('tree13','nh13','rot13'):
  chunks=[]
  for k in (64,24,8):
   freq=Counter(s[i:i+k] for s in body.split(D) for i in range(0,len(s)-k+1,k))
   for text,cnt in freq.most_common(32):
    if '!' in text or body.count(text)*(k-2)<4000:continue
    tag='!'+ascii_letters[len(chunks)]
    body=body.replace(text,tag)
    chunks.append((tag,text))
    if len(chunks)>=44:break
   if len(chunks)>=44:break
  pairs=chunks[::-1]+pairs
 return body,pairs+rules
def host(t,n):
 if n=='hindsight':
  return ('let txt = '+json.dumps(t.raw)+'\nvar i = 0\nwhile i < len(txt) {\n print("xxxxxx")\n print(replace(slice(txt,i,i+500000), "", "\\nxxxxxx\\n"))\n i += 500000\n}\nprint('+json.dumps(t.post[:-1]) +')\n')
 body,rules=pack(t)
 q=json.dumps
 x=q(body)
 if n=='oxy':
  # Expand static flanks separately; numeric table keys are renamed first.
  def fixed(s):
   if not s:return '""'
   return q(s)+''.join('.replace('+q(a)+','+q(b)+')' for a,b in rules if a not in A)
  mp={c:'GHIJKLMNPQ'[i] for i,c in enumerate(A[:10])}
  dynamic=q(D)+''.join('.replace('+q(a)+','+q(b)+')' for a,b in list(mp.items())+[(mp.get(c,c),unit(ord(c),t.lang)) for c in A])
  a,b=body.split(D)
  return 'fn main() { io::println('+fixed(a)+'+'+dynamic+'+'+fixed(b)+'+"EXIT"); }\n'
 if n=='mini':
  def expr(s,rules):
   x=q(s)
   for a,b in rules:x='join(split('+x+','+q(a)+'),'+q(b)+')'
   return x
  def part(s):
   tags={c:ascii_letters[i] for i,(c,_) in enumerate(Counter(s).most_common(29))}
   text=''.join(tags.get(c) or unit(ord(c),t.lang) for c in s)
   return expr(text,[(tag,unit(ord(c),t.lang)) for c,tag in tags.items()])
  mp={c:chr(71+i) for i,c in enumerate(A[:10])}
  dynamic=expr(D,list(mp.items())+[(mp.get(c,c),unit(ord(c),t.lang)) for c in A])
  return 'show '+(' + '+dynamic+' + ').join(map(part,t.raw.split(D)))+' + "!"\n'
 init=''
 for i,(a,b) in enumerate(rules):
  if n in ('sorrel','oxy'):x+='.replace('+q(a)+','+q(b)+')'
  elif n=='silver':x='import("core:string").replace('+x+','+q(a)+','+q(b)+')'
  else:raise KeyError(n)
  if n in ('silver','oxy') and i%10==9:
   var='v'+str(i)
   if n=='oxy':init+='var '+var+' = '+x+'; '
   else:init+='let '+var+' = '+x+'\n'
   x=var
 if t.pre:x=q(t.pre)+'+'+x
 if t.post:x+='+'+q(t.post)
 if n=='silver':return init+'import("core:io").println('+x+')\n'
 if n=='oxy':return 'fn main() { '+init+'io::println('+x+'); }\n'
 if n=='sorrel':return 'print('+x+')\n'
spots=[(7,'mini only13 flt'),(22,'silver rot13 flinttx'),(14,'oxy nh13 nbcl'),(10,'sorrel tree13 belsk2')]
def E(*args):return ''.join('x'*n+'\n' for n in args)
spec={
'tree13':('Treesolang',67309,[(declarations+'~ Main => DoIO (PutChar (Succ Zero))','\1'),(treehead(66)+' : YLL : YLM))','AB'),(treehead(33)+' : YIP : YIP))','!!')],(declarations+'~ Main => DoIO (PutChar Unknown)','unknown operator')),
'only13':('ONLY STACK mini',188902,[('#65 . !','A'),('#72 #1 + . ; .','IH'),('#11 #3 * .','!')],('.','underflow')),
'nh13':('Network Headache',154193,[('SET A=9 OUT A*8','H'),('OUT 10-75','A'),('OUT 32? EXIT','`')],('OUT 256','byte')),
'rot13':('69',196355,[('9Fj','E'),("''b4j",'3'),('<f>F4','B66')],('b','underflow')),
'enjamb13':('Enjamb',146354,[(E(19,72,1),'H'),(E(19,6,19,7,16,2),'42'),(E(19,5,20,14,2),'10'),(E(6)+'L\n'+E(19,0,11,5)+'L\n'+E(19,97,1,10),'a')],(E(1),'underflow')),
}
pending={'enjamb13':spec.pop('enjamb13')}
labels={n:[label,'Independent subset / WASI SDK 35'] for n,(label,*_) in spec.items()}
wrap={k:(lambda s,k=k:make(s,k)) for k in spec}
for _,triplet in spots:
 h=triplet.split()[0];wrap[h]=(lambda t,h=h:host(t,h))
negative={k:z[-1] for k,z in spec.items()}
def register(reg):
 from urllib.parse import quote
 for k,(name,rid,tests,_) in spec.items():
  reg(k,'sky58013a_extra' if k=='tree13' else 'sky58013a',[k],tests,'esolangs.org/w/index.php?title='+quote(name.replace(' ','_'))+'&oldid='+str(rid))
