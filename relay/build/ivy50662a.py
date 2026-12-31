D='__INSERT_TABLE__'
def fack(s):return s.translate({i:str(i)+' ' for i in range(128)})
def fackward(s):
 assert s.isascii()
 return D.join(map(fack,s.split(D)))+'H'
def afth(s):
 # Emit a fixed sequence of decimal words followed by a computed stream.
 left,right=s.removesuffix('H').split(D)
 def unpack(x):return ''.join(chr(int(v)) for v in x.split())
 l,r=unpack(left),unpack(right)
 header=l[:l.index(':')+1+int(l.split(':',1)[0])]
 def decode(t):
  text=t[1::4]
  assert anti(text)==t
  return text
 text=decode(l[len(header):])+D+decode(r)
 def push(t):return '\n{_AG}\n'.join('|'+v for v in reversed(t.split('\n')))
 return '|'+fack(header)+'\n{OU_2S}\n{_1L_2S}\n{H._1L_2-S}\n'+push(text)+'\n{OU_2S}\n{_1L_2S}\n{_23]_20.HG]_20.H]_20._24]_20._1L_2-S}\n{_48._Q}'
def double(s):
 import re
 return ' '.join('SV %02X PC'%ord(t) if t in ('"','\n') else '."'+t+'"' for t in re.split('(["\n])',s) if t)
def ll(s):
 def val(c):
  if c.isdigit():return c+'.'
  if c.isalpha():return c+'"'
  if c==' ':return '48*"'
  x=str(ord(c))
  return x[0]+''.join('91+*'+n+'+' for n in x[1:])+'"'
 return ''.join(map(val,s))
def listing(s):
 assert s.isascii()
 return D.join(map(ll,s.split(D)))
def sq(s):
 assert chr(96) not in s
 return ''.join(c+chr(96) for c in s)
def ascii2(s):return D.join(map(sq,s.split(D)))
def half(s):
 from spire48606d import number,alpha
 def out(x):return ''.join(('C' if c==chr(96) else number(ord(c)))+'1F' for c in x)
 # Generate a dictionary for recurring instruction groups.
 import re
 match=re.compile(r'(?:[0-9](?:91[+][*][0-9][+])*|[a-zA-Z]|48[*])[".]')
 def decode(t):
  v=t[::2];assert sq(v)==t
  a=match.findall(v);assert ''.join(a)==v
  return a
 left,right=map(decode,s.split(D))
 words={ll(c):i for i,c in enumerate(alpha,4)}
 for t in left+right:
  if t not in words:words[t]=len(words)+4
 init=''.join(number(n)+'E'+out(sq(t))+'E' for t,n in words.items())
 def code(ts):return ''.join(number(words[t])+'F' for t in ts)
 return init+number(96)+code(left)+D+code(right)
def anti(s):
 return s.translate({i:'#'+chr(i)*2+'$' for i in range(128)})
def antigram(s):
 assert '#' not in s and '$' not in s and s.isascii()
 prod='#'+''.join(chr(i) for i in range(9,127) if i not in (35,36) and (i==10 or i>=32))+'$'
 return str(len(prod))+':'+prod+D.join(map(anti,s.split(D)))
def table(d,k):
 if k=='antigram':return anti(d)
 if k=='fackward':return d.translate({ord(c):fack(anti(c)) for c in '0123456789abcdefX'})
 if k=='listlang62':return ll(d)
 if k=='ascii262':return sq(ll(d))
 return d
wrap={'antigram':antigram,'fackward':fackward,'afth64':afth,'double62':double,'listlang62':listing,'ascii262':ascii2}
labels={'antigram':['Antigram','Pair-elimination interpreter with optional symbol output / CPython WASI'],'fackward':['Fackward','Alternating stacks with arithmetic / QuickJS'],'afth64':['Afth64','Two integer stacks and line-local registers / QuickJS'],'double62':['Double','Two-character instruction and cell subset / CPython WASI'],'listlang62':['ListLang','Postfix stack, loops and characters / QuickJS'],'ascii262':['Ascii²','Single-bank variable pair arithmetic / QuickJS']}
refs={'antigram':'Antigram&oldid=79986','fackward':'Fackward&oldid=33726','afth64':'Afth64&oldid=177503','double62':'Double&oldid=159823','listlang62':'ListLang&oldid=73788','ascii262':'Ascii%C2%B2&oldid=96943'}
tests={
'antigram':[('3:abcabbc','b'),('4:abcdabbdaccd','bc'),('3:abcabcabc','')],
'fackward':[('+65 1','B'),('*11 6','B'),(':65','AA')],
'afth64':[('{_7L_6*]}','42'),('|Hi\n{H.H.}','Hi'),('{_41M}\n{N.^.}','AB')],
'double62':[('SV 41 PC IV PC','AB'),('SV 07 PH IX PL DV PV','6'),('."ab" SX 01 XV PV','ab1')],
'listlang62':[('67*.','42'),('A"B"','AB'),('3[_.1-]','321')],
'ascii262':[('A1A`','B'),('a0aAa`','A'),('122`1`','23')]}
bad={'antigram':'2:abaccc','fackward':'*A','afth64':'{H.}','double62':'ZQ','listlang62':'+','ascii262':'x'}
def register(reg):
 for key,examples in tests.items():
  js=key not in ('double62','antigram')
  path='/tools/ivy50662a/run.'
  args=['--std','--script',path+'js',key] if js else ['-B',path+'py',key]
  reg(key,'qjs' if js else 'python',args,examples,'esolangs.org/w/index.php?title='+refs[key])
