D='__INSERT_TABLE__'
class Text(str):pass
def frame(s,src):
 x=Text(s);x.src=src
 return x
def fcode(s):return s.encode().decode('latin1').translate({i:'p '+str(i)+' ' for i in range(256)})
def table(d,k):
 if k=="photon60":return d.translate({ord(c):pcode(c) for c in set(d)})
 if k=="cyio60":return cyseq(d)
 if k=='floor60':return fcode(d)
 if k=='xenon60':return xen(d)
 return d
pre='p: a b -> a+256*b\nf: -> '
def floor(s):
 return frame(pre+D.join(map(fcode,s.split(D)))+'0\n',s)
def arrows(t):
 from ivy50611a import table as mat
 from goteamngx import arrows as old
 q=old(t.payload.src+'\n')[7:-1]
 def enc(s):return mat(s,'matag11')
 a=':'.join(enc(fcode(chr(i))) for i in range(128))
 return "con <- '[["+enc(pre)+"'+(function(a){return "+q+".replace(/[^]/g,function(c){return a[c.charCodeAt(0)]})})('"+a+"'.split(':'))+'"+enc("0\n")[:-1]+"]]\\n\\n>'\n"
wrap={'floor60':floor}
hosts={'arrows':arrows}
labels={'floor60':['Floor','Rational function evaluation in little-endian string mode']}
refs={'floor60':'esolangs.org/w/index.php?oldid=110714'}
samples={'floor60':[('f: -> 2645608968345021733469237830984','Hello, World!'),('sq: x -> x^2\nf: -> sq 8+1','A'),('f: -> 67+floor (-1/2)','B'),('f: -> 0/0+2^6','A')]}
bad={'floor60':'f: -> missing 0'}
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sky58060a.py',k],samples[k],refs[k])
def masked(s,mask):
 return s.encode().decode('latin1').translate({i:format(i&mask,'08b') for i in range(256)})
x0='010001010111'
x1='11000010011010111'
x2='110001000110'
def xen(s):
 if not s:return ''
 return x0+masked(s,170)+x1+masked(s,85)+x2
def xenon(s):
 return frame(D.join(xen(part) for part in s.split(D))+'00100\n',s)
def spaced(t):
 from worldlane06 import key
 def quote(x):return '"'+x+'"[s]("")[j]([]+[])'
 a,b=t.src.split(D)
 alphabet='ABCDEFGHIJKLMNOP'
 def hexletters(x):return x.encode().hex().translate(str.maketrans('0123456789abcdef',alphabet))
 words=['2f'+sign+'3'+digit for sign in ('2b','2d') for digit in '1234567890']+['2f2b3','2f2d3']
 aliases='QRSTUVWXYZabcdefghijkl'
 def assign(v,text):
  expr=hexletters(text);steps=''
  for c,w in zip(aliases,words):
   keycode=hexletters(w)
   if expr.count(keycode)>8:
    expr=expr.replace(keycode,c)
    steps+='[r]("'+c+'"[1],'+quote(keycode)+')'
  return v+'='+quote(expr)+steps+';'

 def convert(v,chars,vals):
  return v+''.join('[r]("'+c+'"[1],'+quote(val)+')' for c,val in zip(chars,vals))
 def chunk(v):
  def bits(mask):
   if v=='d':
    keys='23456789abcdefXGH'
    return convert('d[r]("0"[1],"G"[1])[r]("1"[1],"H"[1])',keys,[masked(x,mask) for x in keys[:-2]+'01'])
   return convert(v,alphabet,[format(n&mask,'04b') for n in range(16)])
  return '+'.join([quote(x0),bits(170 if v=='d' else 10),quote(x1),bits(85 if v=='d' else 5),quote(x2)])
 prologue='s='+key('split')+';j='+key('join')+';r='+key('replaceAll')+';'
 return prologue+assign('a',a)+'d='+quote(D)+';'+assign('b',b)+'+'.join(chunk(v) for v,txt in [('a',a),('d',D),('b',b)] if txt)+'+'+quote('00100')+'\n'
wrap['xenon60']=xenon
hosts['spaced']=spaced
labels['xenon60']=['Xenon','Binary register instructions, bitwise operations, byte-aligned ASCII output']
refs['xenon60']='esolangs.org/w/index.php?oldid=197850'
samples['xenon60']=[('0100010101110100000111000 1000110 00100','A'),('0100010101110100000111000 0111010101110000001111000 1000110 00100','B'),('0100010101110100001111000 0000110101110100001011000 1000110 00100','B'),(xen('Hi!')+'00100','Hi!')]
bad['xenon60']='010001010111010101'
def numeric(n):
 q,r=divmod(n,9)
 if q<=9:x='[#9,#%d>*]\n'%q
 else:x='[#9,#%d>+]\n[:$,#9>*]\n'%(q-9)
 return x+('[:$,#%d>+]\n'%r if r else '')
regchars='abcdefXghi'
pstart=''.join(numeric(ord(c))+'[:%d,:$>=]\n'%i for i,c in enumerate(regchars))
def pcode(c):
 if c in '0123456789':return '[#'+c+',:->_]\n'
 if c in regchars:return '[:%d,:->@]\n'%regchars.index(c)
 if c=='\n':return '[:-,:->~]\n'
 if c in 'jklmnopqr':return '[:9,#%d>+]\n[:$,:->@]\n'%(ord(c)-105)
 return numeric(ord(c))+'[:$,:->@]\n'
def photon(s):
 assert s.isascii()
 return frame(pstart+D.join(part.translate({i:pcode(chr(i)) for i in range(128)}) for part in s.split(D)),s)
def septima(t):
 from collections import Counter
 chars='0123456789abcdefX'+''.join(c for c,n in Counter(t.src.replace(D,'')).most_common() if c not in '0123456789abcdefX')
 alphabet='0123456789abcdefXghijklmnopqrstuvwxyzKLMNOPQRSTUVWYZ'
 keys=dict(zip(chars,list(alphabet)+['!'+c for c in alphabet[10:]]+['?'+c for c in alphabet[10:]]))
 def pack(s):return s.translate(str.maketrans(keys))
 a,b=t.src.split(D)
 v="'"+pack(a)+D+pack(b)+"'"
 for k in '0123456789':
  keys[k]=chr(65+int(k))
  v+=".replaceAll('"+k+"','"+keys[k]+"')"
 for k in reversed(chars):v+=".replaceAll('"+keys[k]+"','"+pcode(k)+"')"
 return "'"+pstart+"' + "+v+'\n'
hosts['septima']=septima
wrap['photon60']=photon
labels['photon60']=['Photon','Two-operand arithmetic, ten registers and ASCII I/O output']
refs['photon60']='esolangs.org/w/index.php?oldid=172821'
samples['photon60']=[('[#6,#7>*]\n[:$,:->_]','42'),('[:2,#7>=]\n[:2,#9>+]\n[:$,:2>/]\n[:$,:->_]','2'),('[#8,#8>*]\n[:$,#1>+]\n[:$,:->@]\n[:-,:->~]','A\n'),('[#4,#7>-]\n[:$,:->_]','0')]
bad['photon60']='[:2,:->_]'
def routes(x):
 path={x:''}
 q=[x]
 for i in q:
  for op,j in [('+',i+1),('-',i-1),('*',2*i),('/',i//2)]:
   if op=='/' and i%2:continue
   if j%32 in path:continue
   path[j%32]=path[i]+op
   q.append(j%32)
 return path
paths=[routes(i) for i in range(32)]
def block(ins):
 n=0;result=''
 for j in ins:
  result+=paths[n][j]+'.';n=j
 return result+'>'
cychars='0123456789abcdefXghijklmnopqr'
positions=sorted(range(29),key=lambda i:len(paths[4][i]))
def assign(n,pos):
 nums=[n%31];n//=31
 while n:
  nums.append(n%31);n//=31
 ops=[1,nums.pop(),pos]
 while nums:ops.extend([1,31,30,8,pos,30,pos,1,nums.pop(),30,6,pos,30,pos])
 return block(ops)
initcy=''.join(assign(ord(c),idx) for idx,c in zip(positions,cychars))
def cybyte(c):
 if c in cychars:return block([4,positions[cychars.index(c)]])
 return assign(ord(c),29)+block([4,29])
def cyseq(s):return s.translate({ord(c):cybyte(c) for c in set(s)})
def cyio(s):return frame(initcy+D.join(map(cyseq,s.split(D)))+'!;',s)
def milk(t):
 from collections import Counter
 chars=cychars+''.join(c for c,_ in Counter(t.src.replace(D,'')).most_common() if c not in cychars)
 alpha=cychars+'stuvwxyzABCDEFGHIJKLMNOPQRSTUVWYZ'
 keys=dict(zip(chars,list(alpha)+['?'+c for c in alpha]+['#'+c for c in alpha]))
 def pack(s):return s.translate(str.maketrans(keys))
 a,b=t.src.split(D)
 v='"'+initcy+pack(a)+D+pack(b)+'!;"'
 rules='|'.join(keys[k]+'='+cybyte(k) for k in reversed(chars))
 return 'applyStep x p = join (split x (fst p)) (snd p); foldl applyStep '+v+' (map (\\r -> split r "=") (split "'+rules+'" "|"));\n'
wrap['cyio60']=cyio
hosts['milktea']=milk
labels['cyio60']=['Code your own instructions, lazyass','Five-bit instruction tape and arithmetic variable machine']
refs['cyio60']='esolangs.org/w/index.php?oldid=133040'
samples['cyio60']=[(block([1,17,0,1,3,1,7,0,1,2,5,2])+'!;','14'),(block([1,8,1,8,1,1,1,4,1])+'!;','@'),('+.++.--.++++.----.!;','3'),(block([1,29,1,1,5,0,10,1,0,2,5,2])+'!;','4')]
bad['cyio60']=block([4,9])+'!;'
