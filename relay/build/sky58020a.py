D='__INSERT_TABLE__'
def bridge(s):
 a,b=s.split(D)
 assert '}' not in s
 return ',o{'+a+'},O{'+D+'}o{'+b+'}'
def tr(x,m,n):return x.translate({i:i*m+n for i in range(128) if 0<=i*m+n<=127})
def program(p,s,m,n):return p+'\n\n'+D.join(tr(x,m,n) for x in s.split(D))
def ffmsky20(s):
 assert set(s.replace(D,''))<=set('0123456789 <>,/')
 keys=sorted(127-ord(c) for c in '0123456789 <>,/')
 lines=['I;INP;0;H:R','H;HLT;0;H:H','D0;OUT;0;I:I']
 for i in range(1,2*max(keys)-126):lines.append(f'D{i};DEC;0;D{i-1}:D{i-1}')
 def branch(a,node):
  if len(a)==1:return 'D'+str(2*a[0]-127)
  h=len(a)//2
  left=branch(a[:h],node+'0')
  right=branch(a[h:],node+'1')
  lines.append(f'{node};NOP;{a[h]};{left}:{right}')
  return node
 branch(keys,'R')
 return program('\n'.join(lines),s,-1,127)
def uppersky20(s):
 return program('lbl r\ninp 1\ndec 1 2 e\ninc 1 3\nout 1\ndec 2 1 r\nlbl e',s,1,-1)+'\1'
def tpsky20(s):
 read='USE TP\n'*128+'ASK TP\n'
 return program(read+'YES TP\nDIS TP\nGET TP\nNEW TP\n'+read+'END TP',s,-1,127)+'\x7f'
def emojisky20(s):return program('✌😭🥀🗣️✌😭😔',s,1,-1)
def dn(x):return '도'+'오'*(x-1)+'옹'
def dh(p):return '나는 동현이냐?\n'+p+'\n동현이구나'
def dongsky20(s):
 def section(dest,src,op):
  return '동현아 꽥꽥\n신중동 동현? 신중동역 '+dn(dest)+'\n'+op+'\n신중동역 '+dn(src)+'\n'
 char='뿡뿡뿡 동현도옹'
 body=section(6,2,char)+section(11,6,'뿡뿡 동현\n뿡뿡뿡 '+dn(4)+' '+dn(8))+section(15,11,char)
 def ints(z):
  assert all(ord(x)>1 for x in z)
  return ' '.join(str(ord(x)-1) for x in z)
 a,b=s.split(D)
 assert b.startswith(' ')
 return dh(body.rstrip())+'\n\n'+ints(a)+' 0 '+D+' 0 '+ints(b[1:])+' 0'
def expand(d,k):
 x=' '.join(map(str,map(ord,d)))
 if k=='tpsky20':return tr(x,1,1)
 if k=='uppersky20':return tr(x,-1,126)
 if k=='ffmsky20':return tr(x,-1,127)
 return x
wrap={f.__name__:f for f in (dongsky20,emojisky20,tpsky20,uppersky20,ffmsky20)}
labels={
 'dongsky20':['Donghyun-lang','Hangul integer expressions, conditions, jumps and character output / WASI'],
 'emojisky20':['😭🙏🥀','Accumulator, stack and nested loops / WASI'],
 'tpsky20':['TP','Paper rolls, subtraction and conditional loops / WASI'],
 'uppersky20':['Uppercase=Lowercase','Register arithmetic, indirection and conditional jumps / WASI'],
 'ffmsky20':['FFM/FFB','Textual finite-state map, tape and threshold branches / WASI']}
tests={
 'dongsky20':[(dh('뿡뿡 '+dn(2)+' '+dn(3)),'6'),(dh('동현아 ㅠ\n뭉치 동현? 뿡뿡 동현ㅠ'),'-2'),(dh('뿡뿡뿡 꽥꽥도옹')+'\n\n64','A')],
 'emojisky20':[('✌💀😭🗣️🙏🗣️\n\nA','BA'),('✌🥹🗣️\n\nQ','P'),('😭😭🥀🥹😔😭🗣️','\1')],
 'tpsky20':[('ASK TP\nASK TP\nDIS TP\n\nzz','\x0b'),('GET TP\nNEW TP\n'+'USE TP\n'*190+'DIS TP','A'),('USE TP\n'*255+'NUL TP\nGET TP\nNEW TP\nEND TP\nOLD TP\nDIS TP','\0')],
 'uppersky20':[('inc 1 97\nout 1','A'),('inc 1 2\ninc *1 70\ndec 2 3 z\nout 2\nlbl z','C'),('inp 1\ndec 1 90 s\nout 1\nlbl s\nout 1\n\nq','Q')],
 'ffmsky20':[('a;inc;0;x:x\nx;dec;0;b:b\nb;out;0;c:c\nc;hlt;0;c:c','\u0000'),('a;inp;66;b:c\nb;inc;0;c:c\nc;out;0;d:d\nd;hlt;0;d:d\n\nA','B'),('a;inc;0;b:b\nb;rgt;0;c:c\nc;lft;0;d:d\nd;out;0;e:e\ne;hlt;0;e:e','\1')]}
bad=dict(dongsky20=dh('뿡뿡 ?'),emojisky20='🙏',tpsky20='END TP',uppersky20='out 0',ffmsky20='x;inc;0;y:y')
def register(reg):
 from urllib.parse import quote
 for k,rev in zip(labels,[207247,182113,79681,163700,79495]):
  reg(k,'sky58020a',[k],tests[k],'esolangs.org/w/index.php?title='+quote(labels[k][0],safe='')+'&oldid='+str(rev))
