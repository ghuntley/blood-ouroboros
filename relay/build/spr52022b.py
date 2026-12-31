D='__INSERT_TABLE__'
class Frame(str):pass
def tape(c):return '+'*(ord(c)%10)+'!'*(ord(c)//10)+'.>'
def encode(s):return s.translate({i:tape(chr(i)) for i in range(128)})
def tape22(s):
 assert s.isascii() and chr(0) not in s
 t=Frame(D.join(encode(a) for a in s.split(D)));t.origin=s
 return t
def numbers(t):return t[::-1].translate({i:' '+str(i) for i in range(128)})
def frost22(s):
 t=Frame(' 0'+D.join(numbers(a) for a in s.split(D)[::-1])+' _l , x ? :l')
 t.origin=s.origin
 return t
def poptwo22(s):
 assert chr(92)*2 not in s.origin
 return 'vars i s n; //'+s.origin+chr(92)*2+' -> s;pr(0);datalength(s)->i;z: if i>0 then subscrc(i,s)->n;pr(62);pr(46);a: if n>9 then pr(33);n-10->n;goto a close;b: if n>0 then pr(43);n-1->n;goto b close;i-1->i;goto z close;prstring(// _l , x ? :l'+chr(92)*2+');'
def table(d,k):return numbers(encode(d)) if k=='frost22' else encode(d)
wrap={f.__name__:f for f in (poptwo22,frost22,tape22)}
labels={'poptwo22':['POP-2','Compiled assignment, conditional goto, arithmetic and character strips / WASI SDK 35'],'frost22':['FAsm','FrostAssembly arithmetic, stack, labels and jumps / WASI SDK 35'],'tape22':['TapeBased-FUCK!','Five byte-cell commands / WASI SDK 35']}
tests={
'poptwo22':[('pr(6*7);',' 42'),('vars i;3->i;l:pr(i);i-1->i;if i>0 then goto l close;',' 3 2 1'),('pr(subscrc(2,//ABC'+chr(92)*2+'));',' 66')],
'frost22':[('6 7 * .','42'),('65 p a a + 64 - ,','B'),('0 66 65 _z , x ? :z','AB')],
'tape22':[('!!!!!!!-----.','A'),('!!!!!!+++++.>!!!!!!!.','AF'),('!!!!!!!.+.!-.','FGP')]}
bad={'poptwo22':'goto q;','frost22':'1 + .','tape22':'++++,.'}
refs={'poptwo22':'www.sabi.co.uk/xtmp/Programming_in_Pop2-1971.pdf','frost22':'miko1112.github.io/fasm/docs','tape22':'esolangs.org/wiki/TapeBased-FUCK!'}
def register(reg):
 for k in wrap:reg(k,'spr52022b',[k],tests[k],refs[k])
