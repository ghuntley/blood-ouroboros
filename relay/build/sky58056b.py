import sun56035a as n
import json,tinyfour
alphabet="6789adf012345Xecb"
def bits(i):return ''.join('@>' if c=='1' else "'" for c in bin(i)[2:])
prefix='#~'+bits(54)+'=+~'+''.join('~'+bits(ord(c))+'~;"~+~' for c in alphabet[1:])+';""'
def unit(i):
 k=alphabet.find(chr(i))
 if k<0:return '~"'+bits(i)+'=+~!"'
 if k==0:return '!'
 if k>9:
  turns='"'*(18-k)
  return '~'+turns+'~!'+turns
 return '"'*k+'!~'+'"'*k+'~'
def source(s):
 assert s.isascii()
 return n.stage(s,unit,prefix,"'\n")
def dynamic(d):return n.encode(d,unit)
def incoming(v):
 body,rules=n.pack(v)
 import collections
 chars=iter("ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz")
 # Two-character escape keys are restored in reverse order.
 a,b=body.split(n.D)
 for size in (64,24,10,5):
  phrases=collections.Counter(p[i:i+size] for p in (a,b) for i in range(0,len(p)-size+1,size))
  for word,_ in phrases.most_common(12):
   if a.count(word)+b.count(word)<1000:continue
   key="|"+next(chars)
   if "|" in word or key in a or key in b:continue
   a=a.replace(word,key);b=b.replace(word,key)
   rules.insert(0,(key,word))
 body=a+n.D+b
 q=json.dumps
 return 'considering case\nset relayText to '+q(body)+'\n'+''.join('set text item delimiters to '+q(k)+'\nset parts to text items of relayText\nset text item delimiters to '+q(y)+'\nset relayText to parts as text\n' for k,y in rules)+'return '+q(prefix)+' & relayText & "\'"\nend considering\n'
hosts={'applescript':incoming}
wrap={'bear58056':source}
labels={'bear58056':['Bear','One-row guarded courses, basket and mouth arithmetic / C WASI']}
tests={'bear58056':[("#~@>='!'",'1'),("#~@>@>=+!'",'3'),("#~@>=~++~=!'",'3'),("#~@>'''''@>=~!'",'A')]}
bad={'bear58056':'#~@@'}
def register(reg):
 def override(k,v,args,t,r):
  if k=='applescript':
   reg(k,v,['-B','/tools/sky58056b.py'],t+[('set text item delimiters to "x"\nset a to text items of "xyx"\nset text item delimiters to "abcd"\nreturn a as text\n','abcdyabcd\n')],r)
 tinyfour.register(override)
 reg('bear58056','sky58056b',[],tests['bear58056'],'esolangs.org/w/index.php?title=Bear&oldid=157623')
