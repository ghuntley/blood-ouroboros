import json,string
D='__INSERT_TABLE__'
A='0123456789abcdefX'
class Program(str):pass
def made(s,t):
 x=Program(t);x.raw=s
 return x
sets={'a':'(!@#$%^&*)abcdefghijklmnopqrstuvwxyz','A':'0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ','!':' .,:;?=_/|\\~©[]{}"\'+-<>Ññ×÷®√™π`¶≤≥≠'}
best={0:''}
for _ in range(15):
 for k,v in list(best.items()):
  for r,w in [(k+1,v+'+'),(k*5,v+'5'),(k*7,v+'7')]:
   if r%36 not in best:best[r%36]=w
codes={ord(c):'0'+best[i]+z for z,a in sets.items() for i,c in enumerate(a[:36])}
def base36(s):
 assert set(map(ord,s))<=set(codes)
 return s.translate(codes)
def b36(s):
 assert not s.endswith('\n')
 return made(s,D.join(map(base36,s.split(D)))+'\n')
def todo(s):
 from ivy50606f import emit
 return emit(s)[:-1]
def azkal(p):
 import ivy50606f as old
 # Compress repeated Todo instructions, then expand their character sequences.
 s=p.raw
 q=json.dumps
 l,r=s.split(D)
 t=q(D)
 marks='BCDEFGHIJKLMNOPQR'
 for c,a in zip(A,marks):t+='.replace('+q(c)+','+q(a)+')'
 for c,a in zip(A,marks):t+='.replace('+q(a)+','+q(base36(old.encode(c)))+')'
 import collections,re
 choices=collections.Counter(re.findall(r'print[(][0-9]+[)]',l+r)).most_common(22)
 expand=''
 for k,(phrase,n) in zip([x for x in string.ascii_letters if x not in 'printAa'],choices):
  l=l.replace(phrase,k);r=r.replace(phrase,k)
  expand+='.replace('+q(k)+','+q(base36(phrase))+')'
 markers='0123456789print()'
 tokens=[x for x in string.ascii_letters if x not in 'printAa'][22:]
 for a,b in zip(markers,tokens):
  l=l.replace(a,b);r=r.replace(a,b)
  expand+='.replace('+q(b)+','+q(base36(a))+')'
 return 'print(('+q(l)+'+'+t+'+'+q(r)+')'+expand+')\n'
def cos(s):
 assert '/' not in s
 return '/'+s+'/'
def rp(s):
 return s.translate({ord(c):str(ord(c))+' putchar ' for c in set(s)})
def rpn(s):return made(s,'(# include io #)\n'+D.join(map(rp,s.split(D)))+'\n')
wrap=dict(cosa35=cos,rpna35=rpn,b36a35=b36)
def dyn(d,k):
 if k in extra:return d.translate({ord(c):extra[k](ord(c)) for c in set(d)})
 if k=='cosa35':return d
 if k=='b36a35':
  import ivy50606f
  return base36(ivy50606f.encode(d))
 if k=='rpna35':return rp(d)
 raise KeyError(k)
import collections
digits='⓪①②③④⑤⑥⑦⑧⑨⑩'
def boli(n):
 if n<=10:return digits[n]
 k,r=divmod(n,10)
 return '⑩ × '+digits[min(k,10)]+(' ＋ '+boli(n-min(k,10)*10) if r or k>10 else '')
def bolcode(i):return '✍ '+boli(i)+' '
# Direct addresses for the most frequent table symbols, with cell 6 reserved for output.
sym=A+'\\" abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ'
order=''.join(dict.fromkeys(sym+''.join(map(chr,range(128)))))
index={ord(c):i for i,c in enumerate(order[:5]+'•'+order[5:],1)}
def mines(i):
 return '-'+('1'*index[i])+'>111111' if index[i]<i else '-111111<'+'1'*i
def msetup():
 return ''.join('-'+'1'*k+'='+'1'*i for i,k in index.items() if i<128 and k<i)
def pack(s,fn):
 assert s.isascii()
 alpha=collections.Counter(s.replace(D,'')+A)
 z=set(''.join(fn(ord(c)) for c in alpha))
 free=[c for c in string.ascii_letters+string.digits+'#%^!().,:;=|/?@' if c not in z and c not in A]
 prefix=free.pop()
 pats=free+[prefix+c for c in free]
 if len(alpha)>len(pats):
  prefixes=[prefix,free.pop(),free.pop()]
  pats=free+[k+c for k in prefixes for c in free]
 table=dict(zip((c for c,n in alpha.most_common()),pats))
 assert len(table)==len(alpha)
 t=D.join(a.translate(str.maketrans(table)) for a in s.split(D))
 # Dynamic digits become tokens before the tokens expand to commands.
 rules=[(c,table[c]) for c in A]
 rules += [(v,fn(ord(c))) for c,v in sorted(table.items(),key=lambda pair:-len(pair[1]))]
 return t,rules
def mk(s,fn,head='',tail=''):
 mapped={ord(c):fn(ord(c)) for c in set(s)}
 return made(s,head+D.join(x.translate(mapped) for x in s.split(D))+tail)
def zi(p):
 s=p.raw
 assert s.isascii()
 # 字 supports a literal directly inside 替. Each pass replaces one symbol.
 body,rules=pack(s,bolcode)
 return '言'+'替'*len(rules)+'『'+body+'』'+''.join('『'+a+'』『'+b+'』' for a,b in rules)
def objc(p):
 import tinysix
 old=tinysix.wrap['objc']
 body,rules=pack(p.raw,mines)
 s=old(body)
 join=';fwrite('
 return s.replace(join,''.join(';s=[s stringByReplacingOccurrencesOfString:@"'+a+'" withString:@"'+b+'"]' for a,b in rules)+';s=[@"'+msetup()+'" stringByAppendingString:s]'+join)
extra={'bolica35':bolcode,'minesoa35':mines}
wrap.update(bolica35=lambda s:mk(s,bolcode),minesoa35=lambda s:mk(s,mines,msetup()))
def swift(p):
 body,rules=pack(p.raw,lambda i:str(i)+' putchar ')
 q=json.dumps
 return ('import Foundation\nvar s = '+q(body)+'\n'+''.join('s = s.replacingOccurrences(of: '+q(a)+', with: '+q(b)+')\n' for a,b in rules)+'print("(# include io #)\\n" + s)\n')
labels={
 'b36a35':('36','Modulo 36 arithmetic, tape motion, loops and three output alphabets'),
 'cosa35':('COSbasic','Boolean storage, tests and both literal modes'),
 'minesoa35':('Mineso','Memory-mapped arithmetic, comparisons and output'),
 'bolica35':('Bolic','Expressions, variables, conditional expressions, loops and output'),
 'rpna35':('RPNCalc','RPNCC integer and mutable reference stack subset'),
}
tests={
 'b36a35':[('++5A','A'),('+75+a','('),('++[>+<57+57]>A','2'),('0+!','.')],
 'cosa35':[('1^A0^B0[AB]1.^C@C','1'),('1^A\\ok @A\\','ok 1'),('0^A0[A]1.^B@B','0'),('/ok/','ok')],
 'minesoa35':[('-1<111<11>11111111111','5'),('-111=11<111>11111111111','6'),('-11=11111<11>11111111111','3'),('-111111<'+'1'*65,'A')],
 'bolica35':[('♪ ⑥ × ⑦','42'),('✪ ☜ ③ ♺ ✪ ☞ ♪ ✪ ✪ ☜ ✪ － ① ♘','321'),('✍ ⑩ × ⑥ ＋ ⑤','A'),('♪ ✈ ⓪ ☺ ① ☹ ⑨ ☻','9')],
 'rpna35':[('(# include arith #)\n(# include io #)\n6 7 * putint','42'),('(# include io #)\n65 putchar 66 putbyte','AB'),('(# include mutref #)\n(# include io #)\n5 <> 9 << >> putint','9')],
}
bad=dict(b36a35='[',cosa35='/unfinished',minesoa35='1',bolica35='✍ ✩',rpna35='putchar')
pins=dict(b36a35='36&oldid=201725',cosa35='COSbasic&oldid=192687',minesoa35='Mineso&oldid=120938',bolica35='Bolic&oldid=94069',rpna35='RPNCalc&oldid=81011')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/arc53835a/'+k[:-3]+'.py'],tests[k],'esolangs.org/w/index.php?title='+pins[k])
