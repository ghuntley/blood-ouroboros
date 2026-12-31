# SPDX-License-Identifier: 0BSD
from collections import Counter
import string
D='__INSERT_TABLE__'
AB='0123456789abcdefX'
place={
 'tsk':('nanoscript','aqx39',"__external_var('console').log('~');\n"),
 'kscript':('muffin','zalgox39',"< '~';> console.log \n"),
 'japansyc':('jizzlang','caretx39',"見せる('~');\n"),
 'genzmridha':('primitivepl','alphax39','yap "~"\n'),
 'tokir':('tyrone','islx39', '>"~"\n'),
 'barkscript':('zz','dicex39 aleflx39','woof "~"\n')}
modes=[string.ascii_lowercase,string.ascii_uppercase,'0123456789:;<=>?'+''.join(map(chr,range(26,32)))+' '+chr(127),'!"#$%&\'()*+,-./@[\\]^_`{|}~',''.join(map(chr,range(26)))]
def zhex(n):
 return '\u0310'+''.join(chr(768+int(c,16)) for c in hex(n)[2:][::-1])
def spell(n,k):
 if k=='caretx39':return '^!'+''.join(':+'+'!'*int(b) for b in bin(n)[3:])+'.' if n else '^.'
 if k=='aqx39':return ''.join('AB'[int(b)]+'.\n' for b in f'{n:08b}')
 if k=='islx39':
  ins=''
  while n:n,r=divmod(n,3);ins='*'+'!'*r+ins
  return '///////_'+ins+'$'
 if k=='alphax39':
  j,i=next((j,m.index(chr(n))) for j,m in enumerate(modes) if chr(n) in m)
  l='kb' if i==11 else chr(97+i)
  return l+'p'+chr(97+j)+'ls'+('a' if i==11 else '')+'pl'
 if k=='zalgox39':return 'x'+zhex(n)+'\u031d'
 if k=='aleflx39':return ',('+str(n)+');'
 if k=='dicex39':return ''.join('^'+str(ord(c)) for c in spell(n,'aleflx39'))
 raise KeyError(k)
prefix={'aqx39':'B!\n','islx39':'!'}
def code(t,k):return t.translate({ord(c):spell(ord(c),k) for c in set(t)})
class Enc(str):pass
def emit(t,k):
 if k=='dicex39':t=t.raw
 if k in ("aqx39","caretx39"):t=t.encode().decode("latin1")
 if k in ("islx39","alphax39"):assert t.isascii()
 u=Enc(prefix.get(k,'')+D.join(code(x,k) for x in t.split(D))+('' if k in ('aleflx39',) else '\n'))
 u.raw=t;u.key=k
 return u
def host(t,h):
 _,_,fmt=place[h];k=t.key
 s=t.raw
 alphabet=Counter(s.replace(D,'')+AB)
 excludes=set(AB+''.join(spell(ord(c),k) for c in alphabet))
 safe=''.join(c for c in (string.ascii_letters+',-./:;=?@_|') if c not in excludes)
 single=safe[:-6]
 slots=list(single)+[a+b for a in safe[-6:] for b in single]
 mp=dict(zip((c for c,_ in alphabet.most_common()),slots))
 assert len(mp)==len(alphabet),(h,len(slots),len(alphabet))
 rules=[(x,mp[x]) for x in AB]
 rules.extend((mp[x],spell(ord(x),k)) for x in sorted(mp,key=lambda x:-len(mp[x])))
 body=D.join(x.translate(str.maketrans(mp)) for x in s.split(D))
 q=fmt[fmt.index('~')-1]
 def literal(x):return q+x.encode('unicode_escape').decode()+q
 txt=literal(prefix.get(k,'')+body)+''.join('.replaceAll('+literal(a)+','+literal(b)+')' for a,b in rules)
 return fmt.replace(q+'~'+q,txt)
wrap={k:lambda t,k=k:emit(t,k) for _,ls,_ in place.values() for k in ls.split()}
hosts={h:lambda t,h=h:host(t,h) for h in place}
labels={
'caretx39':['^!','Two byte stacks, comments, wrapping arithmetic and nested loops / C WASI'],
'islx39':['!/*','Deterministic arithmetic, floor and output subset / C WASI'],
'aqx39':['A?!','Boolean variables, relative jumps, skips and big-endian byte output / C WASI'],
'alphax39':['AlphaStack','Register and value stack subset with literal mode, addition, reversal and print modes / C WASI'],
'zalgox39':['Zalgo','Unicode cluster stack, hexadecimal literals and arithmetic subset / C WASI'],
'aleflx39':['ALEFL','Integer expression and exception subset with output function 0 / CPython WASI'],
'dicex39':['Dice Roll','Constant, one-sided dice, arithmetic and value or ASCII output subset / C WASI']}
def bits(s):return ''.join(x+'.\n' for x in s)
def number(n):return 'q'+zhex(n)
cases={
 'caretx39':[('^!!!!!!!!:+:+:+!.','A'),('^!!!!!!!>^!!!!!!!:+:+:+<+.','?'),('^!!:[^!-:]*^!!!!!!!!!!:+:+:+.','P'),('^!'+'!'*255+'!'+':+'*6+'.','@')],
 'islx39':[('***!!!/*_$','-'),('!***!!!&','30\n'),('**!/_*&','15\n'),('!******////_&','45\n')],
 'aqx39':[('B!\n'+bits('ABAAAABB'),'C'),('A?\nA!\nB!\n'+bits('ABAAAABA'),'B'),('A!\n>\nA!\n'+bits('BABBBBBA'),'A')],
 'alphax39':[('tnirplppppp','print'),('kb lap','l'),('abcdel fpppp','abcd'),('cdlap','f'),('tnirppblsppppp','PRINT')],
 'zalgox39':[(number(66)+'\u031d','B'),(number(60)+number(5)+'\u031f\u031d','A'),(number(11)+number(6)+'\u0353\u031d','B'),(number(85)+number(15)+'\u0320\u031d','F')],
 'aleflx39':[(',(72);,(105);','Hi'),('_=8*8;0(_+1);','A'),('@{!66;}#(10){,(33);}#(...){,(?);}','B'),('@{!6*7;}#(42){,(42);}','*')],
 'dicex39':[('^65^66','AB'),('d1d1>+','2'),('>42^33','42!'),('d1d1>-','0')]}
negative=dict(caretx39='^![',islx39='!/$',aqx39='A!\nA.\n',alphax39='lp',zalgox39='a\u031d',aleflx39='@{!42;}#(...){,(1//0);}',dicex39='^+')
refs=dict(caretx39=('%5E!',117887),islx39=('!/*',158915),aqx39=('A%3F!',163634),alphax39=('AlphaStack',187388),zalgox39=('Zalgo',121606),aleflx39=('ALEFL',168585),dicex39=('Dice_Roll',153887))
def register(reg):
 for k in labels:
  vm,args=('python',['-B','/tools/arc53839a/alefl.py']) if k=='aleflx39' else ('arc53839a',[k])
  reg(k,vm,args,cases[k],'esolangs.org/w/index.php?title=%s&oldid=%s'%refs[k])
