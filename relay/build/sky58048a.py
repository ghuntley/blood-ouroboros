import json
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
glyph='-‐‑‒–—―−'
def code(*ops):
 t=''.join(glyph[i//8]+glyph[i%8] for i in ops)
 return ''.join(t[i:i+32]+'\n' for i in range(0,len(t),32))
def make(n):
 if n<8:return [n]
 if n<15:return [7,n-7,16]
 if n==15:return [5,3,18]
 if n==16:return [4,8,18]
 a,b=divmod(n,7)
 return make(a)+[7,18]+([b,16] if b else [])
def render(c):
 if c in A:return code(*make(A.index(c)),24,41,8,41)
 return ''.join(code(*make(n),41) for n in c.encode())
def enc(d):return d.translate({ord(c):render(c) for c in A})
def lex(t):
 import re
 return re.findall(r'v[0-9]+,|p[0-9]+,|[0-9A-Za-z],|.',t,re.S)
def encode(token):
 if token in [c+',' for c in A]:return render(token[0])
 return ''.join(code(*make(n),41) for n in token.encode())
def emit(s):
 header=''.join(code(*make(ord(c)),*make(i),25) for i,c in enumerate(A))
 # The base of the stack holds comma, which follows every table byte in CKR-Lang.
 header+=code(*make(44))
 left,right=s.split(D)
 def static(t):return ''.join(map(encode,lex(t)))
 result=Program(header+static(left)+D+static(right)+code(35))
 result.raw=(header,left,right)
 return result
def producer(s):
 import re
 header,left,right=s.raw
 # Encode each comma-delimited CKR atom as one token. Individual symbols cover the remaining grammar.
 tokens=lex(left)+[c+',' for c in A]+lex(right)
 mapping={c+',':c for c in A}
 import collections
 alphabet=iter('ghijklmnopqrstuvwyz!+-=,:;?.*#&@$^ _|'+''.join(map(chr,range(0xe000,0xe200))))
 frequent={v for v,n in collections.Counter(tokens).most_common() if n>=75}
 def small(t):
  for token in lex(t):
   if token in frequent or token in mapping:yield token
   else:yield from token
 tokens=list(small(left))+list(small(right))
 for token,count in collections.Counter(tokens).most_common():
  if token not in mapping:mapping[token]=next(alphabet)
 def compact(t):return ''.join(mapping[x] for x in small(t))
 def fold(name,source,items):
  clauses=''.join('if d[i]=='+json.dumps(c)+'{'+name+'='+name+'&'+json.dumps(v)+';}' for c,v in items.items())
  return 'd='+source+';i=1;'+name+'="";repeat length d{'+clauses+'i=i+1;}'
 digits=dict(zip(glyph+'\n','012345678'))
 def ascii(t):return t.translate(str.maketrans(digits))
 tbl={key:ascii(encode(token)) for token,key in mapping.items()}
 return ('onflag{'+fold('b',json.dumps(compact(left)+D+compact(right)),tbl)
   +fold('a',json.dumps(ascii(header))+'&b&"43"',{v:k for k,v in digits.items()})+'say a;}\n')
wrap={'emd48':emit}
labels={'emd48':['Emd','Eight-dash bytecode, 64-bit stack and memory / C WASI']}
tests=[('-−‐-‑‑-‑‑‑-―‑-—‐–‒','h'),(code(6,5,18,2,18,6,16,2,25,2,24,41,35),'B'),(code(5,4,49,51,41,35),'\x01'),(code(7,2,19,41,35),'\x03')]
negative=code(2,0,19,35)
def register(reg):
 import sun56048c
 def keep(k,g,a,t,r):
  if k=='goboscript':reg(k,g,['-B','/tools/gobo58048.py'],t+[('onflag { d = "aab"; t = ""; i = 1; repeat length d { if d[i] == "a" { t = t & "!"; } i = i + 1; } say t; }','!!\n')],r)
 sun56048c.register(keep)
 reg('emd48','sky58048a',['emd48'],tests,'esolangs.org/w/index.php?title=Emd&oldid=202262')

def compact_bst(s):
 from nova04b import program
 import re
 assert s.endswith('\n')
 symbols={'"':'q','[':'l',']':'r','/':'f',chr(92):'b'}
 defs=''.join('FUNCTION {'+n+'} { '+('quote$' if c=='"' else '#%d int.to.chr$'%ord(c))+' write$ } ' for c,n in symbols.items())
 words=[]
 for item in re.split(r'([\[\]"/\\\n])',s):
  if not item:continue
  if item=='\n':words.append('newline$')
  elif item in symbols:words.append(symbols[item])
  else:words.append('"'+item+'" write$')
 return program(' '.join(words),defs).replace('\n',' ').rstrip()
