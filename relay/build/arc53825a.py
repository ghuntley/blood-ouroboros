D='__INSERT_TABLE__'
alpha='0123456789abcdefX'
def swap(i):return (i&243)|((i&4)<<1)|((i&8)>>1)
def bits(s):return s.translate({i:swap(i) for i in range(128)})
def sh(s,n):return s.translate({i:i+n for i in range(1,128)})
def rows(s):return s.translate({i:chr(i-1)+'\n' for i in range(1,128)})
def encode(s,k):
 b=bits(s)
 if k in ['digfill25','ios25','ekey25']:return b
 if k=='mmx25':return sh(b,-1)
 if k=='heebo25':return rows(b)
 if k=='mendel25':return sh(b,1)
 return s
def payload(s,fn):return D.join(fn(t) for t in s.split(D))
def dig(s):
 assert s.isascii()
 prog='@n$n'*7+'@e$e(*)n$w('+'^e$s'*7+'^e$e%n~n$w%n'+'&e$s'*4+'$s&e$n&e$s$s&e$s&e%n~w)w~w'
 return prog+'\n\n'+payload(s,bits)
tok='ios::sync_with_stdio(false);'
def stmt(c):return tok+''.join(t+tok for t in c)+'\n'
io=stmt(['']);arith=stmt([' '])
read=io+stmt([' ',''])
write=io+stmt([' ',' '])
def lit(v):
 digits=[]
 while v:digits.insert(0,['',' ','\t'][v%3]);v//=3
 return arith+stmt([' ']+digits)
def ios(s):
 p,body=s.split('\n\n',1)
 assert '\n' not in body and '\x0b' not in body
 return read+write+lit(10)+io+stmt(['','\t'])+io+stmt(['',' '])+read+write+'\n'+p+'\n'+body
header='=:(;;-=:)\n'
def heebo(s):
 return header+payload(s,rows)+'\1\n'
def mendel(s):
 assert s.startswith(header) and s.endswith('\1\n')
 body=s[len(header):-2]
 def pack(t):
  assert t[1::2]=='\n'*(len(t)//2)
  return sh(t[::2],2)
 commands=['Share the discovery of H%d'%ord(c) for c in header]+[
 'Procrastinate until the synthesis of H12',
 'Formulate H',
 'Research about X',
 'Procrastinate until the synthesis of H18',
 'Share the discovery of XH-2',
 'Share the discovery of H10',
 'Procrastinate until the synthesis of H12',
 'Procrastinate until the synthesis of H20',
 'Procrastinate until the synthesis of H21',
 'Continue synthesizing (X->X)H',
 'Share the discovery of H',
 'Share the discovery of H10']
 assert len(header)==10
 return ''.join('H%d: %s.\n'%(i+1,c) for i,c in enumerate(commands))+'\n'+payload(body,pack)
def estate(a):
 return ''.join('E'*op+'e'*jump for op,jump in a)
def ekey(s):
 return estate([(5,2),(2,3),(3,6),(2,5),(6,1),(9,1)])+'\n\n'+payload(s,lambda t:sh(t,-1))
def mat(*r):return '\n'.join(r)+'\n;\n'
push=lambda n:mat('1,'+str(n))
inputch=mat('1,0,0,0','0,1,0,0','0,0,1,0','0,0,0,1')
out=mat('2,0,0,0','0,1,0,0','0,0,1,0','0,0,0,1')
copy=mat('1,0,0','1,0,0')
add=mat('0,0','0,0')
repeat=mat('5,0,0','0,6,0','0,0,5')
def mm(s):
 return inputch+copy+push(0)+repeat+push(1)+add+out+inputch+copy+push(0)+';;\n\n'+payload(s,lambda t:sh(t,-1))
def varphi(s):
 chars=set(s.replace(D,'')+encode(alpha,'mmx25'))
 keys=dict(zip(encode(alpha,'mmx25'),alpha))
 allowed=[chr(i) for i in range(1,127) if chr(i) not in alpha+'\\\n\r\t"']
 for c in sorted(chars,key=lambda c:(-s.count(c),c)):
  if c not in keys:keys[c]=allowed.pop()
 return ''.join('r (0x%02X) r (0x%02X) (RIGHT)\n'%(ord(k),ord(c)) for c,k in keys.items())+'r (0x0A) h (BLANK) (STAY)\n\n'+payload(s,lambda t:t.translate(str.maketrans(keys)))+'\n'
wrap={'varphi25':varphi,'mmx25':mm,'ekey25':ekey,'mendel25':mendel,'heebo25':heebo,'ios25':ios,'digfill25':dig}
labels={
 'varphi25':['Varphi','Single-tape Varphi v2 state machine / CPython WASI'],
 'mmx25':['Math&Matrix','Matrix classification, determinant arithmetic and comparison loops / CPython WASI'],
 'ekey25':['MY E KEY BROKE','Two-stack state machine and byte console / CPython WASI'],
 'mendel25':['Mendeleev','Chemical expressions, named subroutines, ASCII and integer output / CPython WASI'],
 'heebo25':['Heebolang','Keyboard, tape and loop interpreter / CPython WASI'],
 'ios25':['Ios sync with stdio(false);','Ternary stack arithmetic and typed stream I/O / CPython WASI'],
 'digfill25':['DigFill','Two-dimensional bit memory, movement and executable inscriptions / CPython WASI']}
refs={'varphi25':'Varphi&oldid=194794','mmx25':'Math%26Matrix&oldid=87304','ekey25':'MY_E_KEY_BROKE&oldid=194311','mendel25':'Mendeleev&oldid=137256','heebo25':'Heebolang&oldid=73512','ios25':'Ios_sync_with_stdio(false);&oldid=105871','digfill25':'DigFill&oldid=86567'}
def register(reg):
 for k in labels:
  reg(k,'python',['-B','/tools/arc53825a/runner.py',k],tests[k],'esolangs.org/w/index.php?title='+refs[k])
number=io+stmt(['\t',' '])
tests={
 'varphi25':[('a (0) a (1) (RIGHT)\na (1) a (0) (RIGHT)\na (BLANK) h (BLANK) (STAY)\n\n101','010'),('x (a) y (X) (RIGHT)\ny (b) h (Y) (STAY)\n\nab','XY'),('x ($v) x ($v) (RIGHT)\nx (BLANK) h (!) (STAY)\n\ncat','cat!')],
 'mmx25':[(push(6)+push(7)+mat('2,0','0,1')+out+';;','*'),(push(32)+push(33)+add+out+';;','A'),(push(42)+copy+out+out+';;','**')],
 'ekey25':[(estate([(5,2),(2,3),(6,4),(9,1)])+'\n\nA','B'),(estate([(5,2),(7,3),(6,4),(6,5),(9,1)])+'\n\nz','zz'),(estate([(5,2),(10,3),(11,4),(3,6),(6,6),(9,1)])+'\n\nC','B')],
 'mendel25':[('H: Publish data concerning He3C6.','42'),('H: Discover X to be H64.\nB: Share the discovery of XH.','A'),('H: Publish data concerning Be->He->He.','4')],
 'heebo25':[(';;;(,;;.:),'+chr(96),'6\n'),('=;-\nB\n','C'),(';;'+chr(96)+'(:'+chr(96)+')','2\n1\n0\n')],
 'ios25':[(lit(6)+lit(7)+arith+stmt(['',' ','\t'])+number,'42'),(lit(70)+lit(5)+arith+stmt(['','\t',' '])+io+stmt(['',' ']),'A'),(lit(39)+lit(3)+arith+stmt(['',' ',' '])+number,'42')],
 'digfill25':[('@n&s&n&s&s&s&s&s&n*','A'),('@n(&s&n&s&s)e~e~e*','D'),('@e$e&w&w#s&s&s&s&s&s&s*'.replace('&w&w','&s&w'),'@')]}
bad={'varphi25':'a (0) h (1) (BAD)','mmx25':out+';;','ekey25':'E?','mendel25':'H: Publish data concerning X.','heebo25':'(;;','ios25':number,'digfill25':'@x'}
