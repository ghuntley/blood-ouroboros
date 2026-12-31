# SPDX-License-Identifier: 0BSD
import json
D='__INSERT_TABLE__'
abc='0123456789abcdefX'
vchars=abc+' ()tpsrim'
def varlit(i):
 a,b=('%02X'%i)
 return '!!%'+a+'4%'+a+'4!'+b+b
def vpart(s):
 return ''.join('P'+(chr(97+vchars.index(c)) if c in vchars else varlit(ord(c))) for c in s)
def varnand(s):
 assert s.isascii()
 return ''.join('='+chr(97+i)+varlit(ord(c)) for i,c in enumerate(vchars))+D.join(map(vpart,s.split(D)))
def wet(s):return ''.join(';'+c+'\n%###\n' for c in s)
def water21(s):
 assert '\n' not in s
 return D.join(map(wet,s.split(D)))
def pcode(s):return ''.join(str(100+ord(c))+'I' for c in s)
def plack(s):
 # Each redirect defines a callable instruction sequence.
 chars=sorted(set(s.replace(D,'')+wet(vpart(abc))))
 defs=''.join(str(100+ord(c))+' h\na'+'c'*ord(c)+'bA\n' for c in chars)
 defs+=''.join(str(ord(c)-32)+' h\n'+pcode(wet(vpart(c)))+'\n' for i,c in enumerate(abc))
 lut={v: str(i+300)+'I' for i,v in enumerate(sorted(set(s.replace(D,'')[1::8])))}
 defs+=''.join(j+'h\n'+pcode(wet(v))+'\n' for v,j in lut.items())
 def block(t):
  assert wet(t[1::8])==t
  return ''.join(lut[v] for v in t[1::8])
 return defs+D.join(map(block,s.split(D)))
def epart(s):return ''.join('__' if c=='\n' else '.'+c for c in s)
def elang21(s):return '""'+D.join(map(epart,s.split(D)))+'()'
def ppart(s):return ''.join(str(ord(c)-32)+'I' for c in s)
def encode(d,k):
 f={'varnand':vpart,'water21':lambda s:wet(vpart(s)),'plack':ppart,'elang21':lambda s:epart(ppart(s))}[k]
 return d.translate({ord(c):f(c) for c in abc})
def nanoquery(s):
 a,b=s.split(D)
 return 'print '+json.dumps(a)+'\nfor item in "'+D+'"\n print chr(46)+chr(48+int((ord(item)-32)/10))+chr(46)+chr(48+(ord(item)-32)%10)+chr(46)+chr(73)\nend\nprint '+json.dumps(b)+'\n'
def arrow21(s):return '-output <= ('+json.dumps(s)+')&'
wrap={f.__name__:f for f in (arrow21,nanoquery,elang21,plack,water21,varnand)}
cases={
'arrow21':[('_a <= (6)&_a <= ($*7)&-output <= (_a)&','42'),('-output <= ((4+2)>5)&','1'),(arrow21('ok\n"'),'ok\n"')],
'nanoquery':[('a = 6\nprintln a*7','42\n'),('for c in "AD"\n print ord(c)\nend','6568'),('x = array(128)\nx[65] = "hi"\nfor c in "AA"\n print x[ord(c)]\nend','hihi'),('print chr(72) + chr(105)','Hi')],
'elang21':[('""P8G5=0()','13'),('""HAC1P5g0,1()','F'),('""[H[i[X]]++__()','Hi\n')],
'plack':[('acccdaccADC A'.replace(' ',''),'22'),('5 h\nccccc\na5I5IA','10'),('acaccfAA','12'),('a'+'c'*65+'bA','A')],
'water21':[(';A\n)1##\n%#)1','A'),(';A\n;B\n"B\n%###','A'),(';Z\n%%##','90')],
'varnand':[('O!FF','240'),('=a%14Oa','16'),('P!!%44%44!11','A')]}
negative={'arrow21':'-output <= (_missing)&','nanoquery':'print bad','elang21':'""P3','plack':'af','water21':'%###','varnand':'P!F'}
details=[('ToArrowScript','Arrow assignments, current value and arithmetic','153636'),('Nanoquery','Arrays, arithmetic and for-in string iteration','rosettacode.org/w/index.php?title=Loops/Foreach&oldid=423505'),('ELANG','Single-row byte register and string interpreter','94828'),('Plack','Dual stacks and numbered redirect calls','194223'),('Water','Character stack, conditional pop and variable interpreter','182443'),('Varnand','Prefix NAND, byte rotation and variable interpreter','137980')]
labels={k:[name,desc+' subset / '+('CPython WASI' if i<2 else 'C WASI')] for i,(k,(name,desc,r)) in enumerate(zip(wrap,details))}
def register(reg):
 for i,(k,(name,desc,r)) in enumerate(zip(wrap,details)):
  vm,args=('python',['-B','/tools/ivy50621a/run.py',k]) if i<2 else ('ivy50621a',[k])
  reg(k,vm,args,cases[k],r if not r.isdigit() else 'esolangs.org/w/index.php?oldid='+r)
