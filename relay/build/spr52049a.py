import ivy50606b as ce,ivy50606c as wh,ivy50630a as qi
D=ce.D
def yay(t):return t.translate({i:'#%x;p.'%i for i in range(128)})
cells='\n726045: po8931'
def motion(x):return '>'*x if x>=0 else '<'*(-x)
centre=cells.index(' ')
init='>'.join('A;'+('+' if ord(x)>65 else '-')*abs(ord(x)-65) for x in cells)+motion(centre+1-len(cells))
def charcode(c):
 shift=cells.index(c)-centre
 return motion(shift)+'.'+motion(-shift)
def qo(t):
 assert set(t)<=set(cells)
 return t.translate({ord(c):charcode(c) for c in cells})
def wind(s):
 alphabet='0123456789: pop\n'
 marks=dict(zip(dict.fromkeys(alphabet),'BCDEFGHIJKLMNOPQ'))
 fmt=init+D.join(x.translate(str.maketrans(marks)) for x in s.raw.split(D))
 rules=[(c,dynamic(c,'qosplit')) for c in ce.alpha]+[(m,qo(c)) for c,m in marks.items()]
 for i,(_,t) in enumerate(rules):
  assert not set(t).intersection(k for k,v in rules[i+1:])
 return 'println("'+fmt+'"'+''.join('.replaceAll("'+c+'","'+x+'")' for c,x in rules)+');\n'
def sql(s):
 text=s.raw
 code=wh.bridge(text)
 assert code.endswith('SELECT @s;\n')
 code=code[:-len('SELECT @s;\n')]
 def lit(t):return "'"+t.replace("&","'+CHAR(38)+'")+"'"
 for i,c in enumerate('0123456789#&'):
  tag='~'+'?'*(i+1)+'~'
  code+='SET @s=REPLACE(@s,'+lit(c)+','+lit(tag)+');'
 for i,c in enumerate('0123456789#&'):
  tag='~'+'?'*(i+1)+'~'
  code+='SET @s=REPLACE(@s,'+lit(tag)+','+lit(yay(c))+');'
 return code+"SELECT @s+'#a;p.';\n"
def dynamic(d,n):
 if n=='qosplit':return qo(qi.dyn(d,'qiunx30'))
 return yay(wh.encode(d))
class Encoded(str):pass
def emit(f,s,suffix):
 assert s.endswith('\n')
 x=Encoded((init if f is qo else "")+D.join(f(t) for t in s[:-1].split(D))+f('\n')+suffix)
 x.raw=s
 return x
wrap={'qosplit':lambda s:emit(qo,s,'\n'),'yay49':lambda s:emit(yay,s,'\n')}
data={
 'qosplit':('QO','Tape and stack, dual loop tests, stack indexing and arithmetic',72923,[('A;+.+.','BC'),('ABC@# [>;. <-]','ABC'),('N;/.',"'" ),('A;:;.','A')],';'),
 'yay49':('--yay','Stack and register, hex, zero test, absolute jumps and numeric output',117937,[('#29;p+o','42'),('#41;p:..','AA'),('#0;?q#42;p.','B'),('#7;pJxx#43;p.','C')],'#x;')}
labels={k:[v[0],v[1]+' / WASI C'] for k,v in data.items()}
def register(reg):
 for k,(name,_,rev,tests,bad) in data.items():reg(k,'spr52049a',[k],tests,'esolangs.org/w/index.php?title='+name+'&oldid='+str(rev))
