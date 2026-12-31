import collections,functools,json,string,math,urllib.parse
A='0123456789abcdefX'
D='__INSERT_TABLE__'
class Program(str):pass
@functools.cache
def digits(n):
 if n<5:return 'i'*n
 r=math.isqrt(n)
 return min((digits(k)+'s'+'i'*(n-k*k)+'d'*(k*k-n) for k in [r,r+1]),key=len)
def ccrc(c):return 'e'+digits(ord(c))+'O'
def finger(c):
 assert ord(c)<128
 def val(x):return x+'+'*(ord(c)-ord(x))+'-'*(ord(x)-ord(c))+'.'
 return min(map(val,'!?AQZaqz'),key=len)
def nib(n):return format(n,'04b')
def sseg(c):
 n=ord(c);assert n<128
 return '1011'+nib(n%16)+'0111'*(n//16)+'11110011110001011111'
def loc(n):return chr(97+n//8)+str(n%8+1)
def chess(c):return loc(A.index(c))+'\n'
def strike(c):return 'x^-1×'+str(ord(c))+'×-1\n'
def program(k,s):
 counts=collections.Counter(s.replace(D,''))
 chars=list(A)+[c for c,_ in counts.most_common() if c not in A]
 if k=='xstrike57':
    names=list(map(chr,range(128)))+[c for c in chars if ord(c)>=128]
    start=''.join('X!×'+str(ord(c))+'\n' for c in names)
    end='\n'
    enc={c:'x^-1×'+str(names.index(c))+'×-1\n' for c in chars}
 elif k=='board57':
    assert s.isascii()
    start='O-O\n'
    for i,c in enumerate(chars[:62]):start+=(loc(i)+'+\n')*ord(c)
    end='\n'
    enc={c:(loc(i)+'\n' if i<62 else 'h8xh7\n'+'h8+\n'*ord(c)+'h8\n') for i,c in enumerate(chars)}
 else:
    start,end=frames[k]
    enc={c:coders[k](c) for c in chars}
 return start,end,enc
frames=dict(ccrc57=(' ',']\n'),finger57=('~','\n'),sseg57=('101000001011111100110110','\n'))
coders=dict(ccrc57=ccrc,finger57=finger,sseg57=sseg,xstrike57=strike,board57=chess)
def render(k,s):return s.translate({ord(c):coders[k](c) for c in set(s)})
def maker(k):
 def emit(s):
    a,b,enc=program(k,s)
    v=Program(a+D.join(t.translate(str.maketrans(enc)) for t in s.split(D))+b)
    v.raw=s;v.kind=k;v.prefix=a;v.end=b;v.enc=enc
    return v
 return emit
wrap={k:maker(k) for k in coders}
def pack(x):
 chars=sorted(x.enc,key=lambda c:(-x.raw.count(c),c))
 pool=''.join(c for c in string.ascii_letters if c not in A+''.join(x.enc.values()))
 keys=list(pool[:-6])+[a+b for a in pool[-6:] for b in pool[:-6]]
 assert len(keys)>=len(chars)
 names=dict(zip(chars,keys))
 t=D.join(p.translate(str.maketrans({c:names[c] for c in chars if c not in A})) for p in x.raw.split(D))
 return t,[(c,names[c]) for c in A]+[(names[c],x.enc[c]) for c in reversed(chars)]
def source(x):
 k=x.kind;t,rules=pack(x);q=json.dumps
 if k=='finger57':
    return 'Set x to "'+t+'".\n'+''.join('Call replace with x and "'+a+'" and "'+b+'" and store the result in x.\n' for a,b in rules)+'Display "~" followed by the value of x.\n'
 if k=='ccrc57':
    pairs=''.join(a+b for a,b in rules)
    stmts=[];i=0
    for a,b in rules:
        stmts.append('s=s.replace(t.substring(%d,%d),t.substring(%d,%d));'%(i,len(a),i+len(a),len(b)))
        i+=len(a)+len(b)
    return 'Int main(){String t='+q(pairs)+';String s='+q(t)+';'+''.join(stmts)+'print(" "+s+"]");return 0;}\n'
 if k=='xstrike57':
    def literal(s):return "'"+s.replace('×','~').replace('\n','|')+"'"
    return 'print(('+literal(x.prefix)+'+'+literal(t)+''.join('.replace('+literal(a)+','+literal(b)+')' for a,b in rules)+").replace('~',chr(215)).replace('|',chr(10)))\n"
 if k=='board57':
    return '.include <zenout> x = '+q(t)+';'+''.join('x=replace(x,'+q(a)+','+q(b)+');' for a,b in rules)+'zenout.console('+q(x.prefix)+' + x);\n'
 if k=='sseg57':
    return 'let s = '+q(t)+'\n'+''.join('s = replace(s,'+q(a)+','+q(b)+')\n' for a,b in rules)+'say '+q(x.prefix)+' + s\n'
info={
 'finger57':('Fingerfuck',168398,'Two-cell finger tape, queue transfer, arithmetic and loops',[
    ('~A++.','C'),('~A;B;\\&.&.','BA'),('+++[-].','0'),('~Z;)~$.','90')],'&'),
 'ccrc57':('Cyclic Clockwise Rotating Contraption',194022,'Program and data rings, accumulator, acceleration and zero loops',[
    ('iiiiiiiisO]','@'),('iiiZ(dZ)iiiiiiisO]','1'),('iiiiiiiisZiiiOeiO]','CA')],'('),
 'board57':('Chess Code',101783,'Board coordinates, piece variables, addition, output modes and labels',[
    ('a1+\na1+\na2xa1\na2xa1+\na2','4'),
    ('a1+\nRa1\n1/2 1/2\nb1+\nb1=R+\nb1','1'),
    ('O-O\na1+\n'+'a1xa1+\n'*6+'a1+\na1','A')],'z0+'),
 'xstrike57':('X strike',197289,'Signed tape moves, conditional transfers and character writes',[
    ('X!×72\nx^-1×0×-1','H'),('X!×67\nx!×0\nX×5×67\nX!×0\nx^-1×0×0','C'),
    ('X!×65\nX!×66\nx^-1×1×2\nx^-1×0×1','A')],'X×0×0'),
 'sseg57':('SSEG',192247,'Binary instruction words, stack mode, registers, branches and output',[
    ('10100110111100101101','6'),('101011110010111100101101','16'),
    ('101000111011010011110010001101101101','7')],'11111100')}
labels={k:[title,what+' / CPython WASI'] for k,(title,rev,what,cases,bad) in info.items()}
def register(reg):
 for k,(title,rev,what,cases,bad) in info.items():
    ref='esolangs.org/w/index.php?title='+urllib.parse.quote(title.replace(' ','_'))+'&oldid='+str(rev)
    reg(k,'python',['-B','/tools/sky58057a.py',k],cases,ref)
