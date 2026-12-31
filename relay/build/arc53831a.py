import string,json,re
import spr52031a as prior
D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
names=string.ascii_lowercase+string.ascii_uppercase
alpha0=alpha
alpha+=' .()QVAHGIBCDJEFKLMNOPRSTUWYZgtij'
sym=dict(zip(alpha,names.replace("N","").replace("U","")))
def value(n):
 if n<2:return '.'+'-'*(2-n)
 if n==2:return '.'
 return '('+value((n+1)//2)+'*.)'+'-'*(n%2)
def tcode(c):
 return 'U('+sym[c]+')\n' if c in sym else 'U(N('+value(ord(c))+'))\n'
def row(c):return '%X0 A5 %X2\n'%divmod(ord(c),10)
def convert(s,f):return s.translate({ord(c):f(c) for c in set(s)})
def matrix(s):return convert(s,row)
def table(d,k):
 if k=="fiif31":return prior.table(d,"bdict31")
 return d.translate({ord(c):matrix(tcode(c)) if k=='trmat31' else tcode(c) for c in alpha0})
def preserve(s,f):return D.join(convert(x,f) for x in s.split(D))
class Code(str):pass
def ts(s):
 assert s.isascii()
 header=''.join('B('+sym[c]+',N('+value(ord(c))+'))\n' for c in alpha)
 y=Code(header+preserve(s,tcode));y.orig=s;y.header=header
 return y
def tr(s):
 y=Code(preserve(s,row));y.raw=s
 return y
def krc(s):
 q=json.dumps
 a=s.raw.header;b=s.raw.orig
 # Tokenize frequently repeated digraphs before building KRC's equation table.
 occupied=set(b+alpha)
 space=iter(c for c in map(chr,range(33,127)) if c not in occupied and c not in '[]"\\')
 pairs={}
 for x in ' 0123456789ABCDEF':
  token=next(space,None)
  if token is None:break
  pair='.'+x
  if b.count(pair)>16:
   pairs[token]=pair;b=b.replace(pair,token)
 def mapping(name,seq,fn):
  return ''.join(name+' '+q(c)+' = '+q(fn(c))+'\n' for c in seq)
 def clause(name,x):return 'map '+name+' (explode '+q(x)+')'
 return mapping('emit',sorted(set(b.replace(D,'')+alpha)),lambda c:matrix(convert(pairs.get(c,c),tcode)))+mapping('put',sorted(set(a)),row)+'['+','.join([clause('put',a),clause('emit',b)])+']!\n'
wrap=dict(krc31=krc,trmat31=tr,tessen31=ts)
drivers={}
dynamic={'trmat31','tessen31'}
meta={
'krc31':('Kent Recursive Calculator','Pattern equations, lists, arithmetic, flat printing and map','codeberg.org/DATurner/krc/src/commit/1876815cc4850405f38dd521b3f02e8f4d35ad55/doc/krc.1'),
'trmat31':('Transposed','Rectangular hexadecimal arithmetic matrix and transposed output',156057),
'tessen31':('Tessenbly','Numeric expressions, D notation, bindings, conditional jumps and Unicode output',164645)}
labels={k:[n,desc+' subset / CPython WASI'] for k,(n,desc,r) in meta.items()}
tests={
'krc31':[('twice x = x*2\nmap twice [2,4,6]!','4812'),('f "A" = "aj"\nf c = c\nmap f (explode "ABBA")!','ajBBaj'),('[1,[2,3],"z",7*6]!','123z42')],
'trmat31':[('10 90 85\nA0 A5 12','He'),('10 20\n30 40','\x01\x03\n\x02\x04'),('80 85 02\n90 75 22','@A'),('50 D5 0E\n0F 12 02','AB')],
'tessen31':[('U(N(.^((.^.)-)*((.^.)-)^.))','H'),('B(n,65)\nU(n)\nB(n,n+1)\nT(2,n<68)','ABC'),('U(7*10)\nU(72-1)','FG'),('@','🍋')]}
negative={'krc31':'map bad [3]!','trmat31':'10 45\n22','tessen31':'U(N(.?))'}
def register(reg):
 for k,(name,_,r) in meta.items():
  ref='esolangs.org/w/index.php?title='+name+'&oldid='+str(r) if isinstance(r,int) else r
  reg(k,'python',['-B','/tools/arc53831a/main.py',k],tests[k],ref)
suffix='] -> ;\n[;] -> '
def finite(s):
 assert s.startswith(',010,') and s.endswith(';')
 return prior.code(s,'['+s[:-1]+suffix)
def cheese(s):
 a,b=s.original.split(D)
 assert prior.bring(finite(prior.bd(s.original)))==s
 units=dict(prior.units,Q=prior.pushes('[,010,'),V=prior.pushes(suffix))
 start=''.join(c+'('+prior.word(body)+') ' for c,body in units.items())
 return prior.code(s,start+'Q '+prior.hexd(a)+D+prior.hexd(b)+'V')
drivers['cheese31']=cheese
dynamic.add('fiif31')
wrap['fiif31']=finite
meta['fiif31']=('Fiifinite','Printable states, simultaneous split and halt',145865)
labels['fiif31']=['Fiifinite','Multiple instruction pointer state graph / CPython WASI']
tests['fiif31']=[('i *-> A *-> B\n[A] -> x\n[B] -> x\n[x] -> ','ABxx'),('[1] -> 0\n[0] -> ','10'),('i -> a\n[a] *-> b *-> b\n[b] -> ','abb'),('[OK] -> ','OK')]
negative['fiif31']='x -> missing'
def manuscript(s):
 assert s.isascii()
 marks=iter(c for c in string.ascii_letters+string.punctuation if c not in s+alpha0 and c not in '[]"\\')
 statements=''
 for c in ('"','\\','\n'):
  token=next(marks);s=s.replace(c,token)
  statements+='z = utils.Replace(z,"'+token+'",Chr('+str(ord(c))+'),True);'
 return 'z = "'+s+'";'+statements+'Sibelius.MessageBox(z);'
wrap['manu31']=manuscript
meta['manu31']=('ManuScript','Sibelius Run statements, coercion, loops, character functions and dialog text','www.sibelius.com/download/software/win/ManuScriptLanguage.pdf')
labels['manu31']=['ManuScript','Sibelius Run subset, MessageBox text / CPython WASI']
tests['manu31']=[('x=1; x=x+1; Sibelius.MessageBox("Result " & x);','Result 2'),('x = 4; while(x>0){Sibelius.MessageBox(x); x=x-1;}','4321'),('Sibelius.MessageBox(Chr(65) & Chr(66));','AB'),('Sibelius.MessageBox(1+"fred");','1')]
tests['manu31'].append(('Sibelius.MessageBox(utils.Replace("foo","o","a",False));','fao'))
negative['manu31']='x+=1;'
