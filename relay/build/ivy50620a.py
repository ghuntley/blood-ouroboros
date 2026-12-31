import json
D='__INSERT_TABLE__'
digits='0123456789abcdefX'
def step(n):
    t='+' if n>0 else '-'
    return '9'+t if abs(n)==9 else ('9'+t)*(abs(n)//9)+(str(abs(n)%9)+t if n%9 else '')
def move(x,y):
    return ('>' if x>=0 else '<')*abs(x)+('v' if y>=0 else '^')*abs(y)
cells=sorted(((x,y) for x in range(-2,3) for y in range(-2,3)),key=lambda z:abs(z[0])+abs(z[1]))
init='5x5y>>vv'
commands={}
for c,(x,y) in zip(digits,cells):
    init+=move(x,y)+step(ord(c))+move(-x,-y)
    commands[c]=move(x,y)+'&'+move(-x,-y)
def expand(s):return s.translate(str.maketrans(commands))
def render(s):
    n=48;out=''
    for c in s:out+=step(ord(c)-n)+'&';n=ord(c)
    return out+step(48-n)
def zudjn(s):
    assert s.isascii()
    return init+D.join(map(render,s.split(D)))
def alkmini(s):
    grammar=commands.copy()
    grammar.update({c:c for c in 'xy+-<>^v&'})
    grammar.update(zip('ABCDEFGHIJ','0123456789'))
    body=D.join(t.translate(str.maketrans('0123456789','ABCDEFGHIJ')) for t in s.split(D))
    return ''.join(c+'::['+val+']' for c,val in grammar.items())+'Z::[]Q[Z$]'+body+'ZQ'
def rev(s):
    assert not set('"!\n')&set(s)
    return '"'+s+'"'
def esolang(s):
    assert not set('()\\')&set(s)
    return 'Underload<(('+s.replace('<',r'\<').replace('>',r'\>')+')S)S> => Underload ->'
def casisp(s):
    assert '%' not in s
    assert '0::' in s
    return 'int x = 1; x--; printf('+json.dumps(s.replace('0::','%d::',1))+',x); END'
def zeno(s):
    assert '1;' in s
    fmt=s.replace('%','%%').replace('1;','%d;',1)
    return 'void main() { hyint x = 0; x++; printf('+json.dumps(fmt)+', x); }\n'
def monti(s):
    assert s.endswith('\n') and '|' not in s and '  ' not in s
    return '|'+s[:-1]+'| PRINT .\n'
wrap=dict(montilang=monti,zeno20=zeno,casisp=casisp,esolangs20=esolang,rev20=rev,alkmini=alkmini,zudjn=zudjn)
names=['MontiLang','Zeno (Archived)','CASISP','Esolangs','Rev','Alkmini','Zudjn']
desc=['imperative stack operations and strings','finite hyint arithmetic and formatted output','integer declarations, Lisp-like assignment and C-style printing','program composition using Underload','postfix arithmetic, storage and output','parallel symbol rewriting and terminal tape','rectangular cells, counted arithmetic and output']
labels={k:[n,x+' / CPython WASI'] for k,n,x in zip(wrap,names,desc)}
refs=['github.com/leowhitehead/MontiLang/tree/47d5bf03a46915e9266155af35e23279333fab35']+['esolangs.org/w/index.php?title='+n.replace(' ','_')+'&oldid='+str(i) for n,i in zip(names[1:],[116347,118091,181760,120513,177395,154405])]
tests={
'montilang':[('6 7 * PRINT .','42\n'),('|b| |a| + PRINT .','ab\n'),('4 DUP + PRINT .','8\n')],
'zeno20':[('void main() { hyint x = 7; x++; printf("%d", x); }','8'),('void main() { hyint y = 12; printf("n=%d", y + 1); }','n=13'),('void main() { int i = 5; i++; i++; printf("%d", i); }','7')],
'casisp':[('int x = 6; (set! x (* x 7)) printf("%d",x); END','42'),('int x = 5; x--; printf("%d",x); END','4'),('int a = 5; int b = 3; (set! b (* b a)) printf("%d\\n",b); END','15\n')],
'esolangs20':[('Underload<(a)(b)~*S> ->','ba'),('Underload<((hi)S)S> => Underload ->','hi'),('Underload<(Z):*S> ->','ZZ')],
'rev20':[('5 a: a.1+!','6'),('4 3+2+!','9'),('2 3 > ["bad"] 3 2 > ["ok"]','ok')],
'alkmini':[('a::[b] b::[a] h[b$a] bh','aa'),('a::[a] b[a$aa] ab','aaa'),('a::[b] b::[a] h[a:h b$] ah','a')],
'zudjn':[('2x2y7+8+@','15'),('3x2y5+>4+v8+@^@<@','845'),('1x1y9+9+9+9+9+9+9+2+&','A')]}
bad=dict(montilang='1 + PRINT .',zeno20='void main() { hyint x = ; }',casisp='int x = ; END',esolangs20='Underload<(x)> => Missing ->',rev20='1+!',alkmini='x[a$] x',zudjn='2x2y<')
def register(reg):
    for k,ref in zip(wrap,refs):reg(k,'python',['-B','/tools/ivy50620a.py',k],tests[k],ref)
