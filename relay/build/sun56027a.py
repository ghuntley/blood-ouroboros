import json
D='__INSERT_TABLE__'
alphabet='0123456789abcdefX'
class Source(str):pass
def source(t,s):
 r=Source(t);r.target=s;return r
def expand(t,f):
 return D.join(x.translate({ord(c):f(c) for c in set(x)}) for x in t.split(D))
def charset(t):return sorted(set(t.replace(D,'')+alphabet))
def key(c):return '%04x'%(ord(c)+256)
def call(c):return 'call '+key(c)+'\n'
def defs(c):
 return 'func '+key(c)+'\nint aaaa\n'+'inc aaaa\n'*ord(c)+'sbfr\ndel aaaa\nendf\n'
def jajl(s):
 return source(''.join(map(defs,charset(s)))+expand(s,call)+'prnt\n',s)
def remap(t,allowed):
 chars=charset(t)
 livres=iter(sorted(set(allowed)-set(chars),key=lambda c:(ord(c)<32,ord(c))))
 d={c:next(livres) if c not in allowed else c for c in chars}
 return expand(t,d.__getitem__),d
def write(t):return 'writeline(outfile, "'+t+'");\n'
def sl5(s):
 text=s.target
 t,d=remap(text,''.join(chr(i) for i in range(32,127) if i not in [34,92]))
 buf=''
 for c in charset(text):
  buf+=write('func '+key(c))+write('int aaaa')+'for i from 1 to '+str(ord(c))+' do '+write('inc aaaa')
  buf+=write('sbfr')+write('del aaaa')+write('endf')
 buf+='s := "'+t+'";\nfor i from 0 to length(s) - 1 do {\n'
 for c,a in d.items():
  buf+='if section(s, i, 1) == "'+a+'" then '+write(call(c).strip())
 return source(buf+'};\n'+write('prnt'),s)
deck='[h1][h13][j1][c13][s1][h6]\n\n[s13][d1][s13][d1][s13][h1][s13]\n\n0 0\n\n'
def decimal(c):return str(ord(c))+' '
def shuffle(s):
 assert '\0' not in s
 return source(deck+expand(s,decimal)+'\n',s)
def marks(t):return ''.join(c+chr(4) for c in t)
def codes(t):return ','.join(str(ord(x)) for x in t)
def mutt(s):
 t=s.target
 allowed=''.join(chr(i) for i in range(11,127) if chr(i) not in '"\\~|$')
 body,d=remap(t,allowed)
 # Keep frequent whitespace and quotes out of upstream literal escapes.
 a=" '()";b="!*&+"
 exchange=str.maketrans(a+b,b+a)
 body=body.translate(exchange)
 d={k:v.translate(exchange) for k,v in d.items()}
 # The tape is given in left-to-right order, so the seed pushes
 # its initial data symbols to the left, one by one.
 rules=['1 APPEND-TEXT '+chr(2)+body+chr(3)]
 rules+=['2 APPEND '+codes(marks(deck)),'3 APPEND '+codes(marks('\n'))]
 rules.extend(codes(v)+' APPEND '+codes(marks(decimal(c))) for c,v in d.items())
 rules+=['4 DROP']+[codes(c+chr(4))+' PRINT' for c in sorted(set(deck+'0123456789'))]
 # Reserve control symbols for the seed, header, footer and lookahead.
 assert '|' not in body
 return 'init_tape 1|'+('|'.join(rules))+'\n'
def free(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1])+';\n'
def table(d,k):
 if k=='jajl27':return expand(d,call)
 if k=='shuffle27':return expand(d,decimal)
 return d
wrap=dict(freelang27=free,mutt27=mutt,shuffle27=shuffle,sl527=sl5,jajl27=jajl)
labels={k:[n,d+' / CPython WASI'] for k,n,d in [
 ('freelang27','Freelang','DOSAYGO local bindings, branches, loops and print'),
 ('mutt27','Mutt Machine','Cyclic rules with tape lookahead, append, halt and print'),
 ('shuffle27','Shuffle','Card comparison, War and two-dimensional memory'),
 ('sl527','SL5','Expressions, loops, section, conditions and writeline'),
 ('jajl27','JAJL','Allocated addresses, additive stack, string buffer and functions')]}
refs=dict(freelang27='freelang.dev/machine-code-of-a-100kb-http-server/',sl527='drh.github.io/documents/bigd.pdf#page=14')
for k,pin in [('mutt27',170604),('shuffle27',94185),('jajl27',128436)]:refs[k]='esolangs.org/w/index.php?oldid='+str(pin)
tests={
 'freelang27':[('let i = 1; while (i < 4) ( print "hi"; i = i + 1; )','hi\n'*3),('let n = 7; if (n * 6 == 42) ( print "yes"; )','yes\n'),('let a = 3; a = a - 2; if (a != 0) ( print "on"; )','on\n')],
 'mutt27':[('init_tape 65|65 APPEND 66,67|66 PRINT|67 PRINT','BC'),('init_tape 65,66|66,65 PRINT|65 APPEND 67|67 PRINT','BC'),('init_tape 67,66,65|65 PRINT|66 HALT|NEXT|66 PRINT|67 HALT','AB')],
 'shuffle27':[('[d7][c9]\n\n[c1][h1]','7'),('[d65][c9]\n\n[c1][d1]','A'),('[d1][c6]\n\n[d2][h8]','255'),(deck+'65 67 86\n','ACV')],
 'sl527':[('n := 6 * 7; writeline(outfile, n || " lines");','42 lines\n'),('s := "abc"; writeline(outfile, section(s, 1, 2));','bc\n'),('for i from 1 to 3 do writeline(outfile, i);','1\n2\n3\n')],
 'jajl27':[('int aaaa\n'+'inc aaaa\n'*65+'sbfr\nprnt','A'),('int aaaa\n'+'inc aaaa\n'*33+'push aaaa\npop aaaa\nsbfr\nprnt','B'),('func 0021\ninc aaaa\nsbfr\nendf\nint aaaa\n'+'inc aaaa\n'*66+'call 0021\ncall 0021\nprnt','CD')]}
bad=dict(freelang27='if (missing == 1) ( print "oops"; )',mutt27='init_tape 33|33 INVALID',shuffle27='[d1]\n\n[s0]',sl527='writeline(outfile, unknown);',jajl27='pop 0000')
def register(reg):
 for k in labels:reg(k,'python',['-B','/tools/sun56027a/main.py',k],tests[k],refs[k])
