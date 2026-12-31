import arc49713a as nine, arc49716a as seventeen,arc49726a as eleven
import string
D='__INSERT_TABLE__'
abc=eleven.alphabet
def auo(s):
 assert not set("'$\n")&set(s)
 return "i.o:['"+s+"']"
def enc(s):return s.translate({i:'!'+str(i) for i in range(128)})
def one(s):return D.join(map(enc,s.split(D)))+'\n'
start="And now it's time to pack everything up"
say="Oh. And don't forget the. "
stop="I'm quit"
def post(s):
 assert s.endswith('\n') and s.upper()==s
 return start+'\n'+say+s[:-1]+'\n'+stop
def cf(s):
 p,q=s.split(D)
 lut=','.join('[%d]="%s"'%(ord(x),dyn(x,'postrado')) for x in abc)
 def say(t):return ' printf("%c",10); '.join('printf("%s","'+a+'");' for a in t.split('\n'))
 return 'int main() { char *s="'+D+'"; char *tab[128]={'+lut+'}; '+say(p)+' for (i; strlen(s)) { printf("%s",tab[s[i]]); } '+say(q)+' }\n'
def strenc(s):
 return ''.join(('\\' if c in '0123456789><^$?!_@/,`+-{}[];\\' else '')+c+'>' for c in s)
def strml(s):
 assert s.endswith('.Ȣ')
 return D.join(map(strenc,s.split(D)))[:-1]+';'
def trans(s):
 a,b=s.split(D)
 assert '\n' not in s and '|' not in s and ':' not in s
 program=(' -> |'+D+'~\n'+''.join(c+' -> '+m+'\n' for c,m in zip(abc,eleven.tmp))+''.join(m+' -> '+dyn(c,'strml')+'\n' for c,m in zip(abc,eleven.tmp))+'~ -> '+b+'\n| -> '+a)
 marker=next(c for c in '[]{}^!?#%' if c not in program)
 return program.replace('>Ȣ>',':').replace(chr(92),marker)+'\n: -> >Ȣ>\n'+marker+' -> '+chr(92)
letters=dict(zip('0123456789ABCDEF',string.ascii_lowercase))
def char(c):return letters.get(c,'v'+str(ord(c)))
def p29(s):return ''.join('p '+char(c)+' ' for c in s)
def twenty(s):
 init=''.join('strat '+str(ord(c))+' ned Estr '+char(c)+' ' for c in sorted(set(s.replace(D,'')+'0123456789ABCDEF')))
 return 'start '+init+D.join(map(p29,s.split(D)))+'end\n'
def gauss(s):
 a,b=s[:-1].split(D);cmd='x="'+D+'";'
 for c,m in zip(abc,eleven.tmp):cmd+='x=strreplace(x,"'+c+'","'+m+'");'
 for c,m in zip(abc,eleven.tmp):cmd+='x=strreplace(x,"'+m+'","'+dyn(c,'twentynine61')+'");'
 # Materialize common static output sequences with the guest's string operations.
 keys='FGHIJKLMNOPQRSTU'
 assert not set(keys)&set(a+b)
 for c,m in zip(letters,keys):
  a=a.replace(p29(c),m);b=b.replace(p29(c),m)
 cmd+='z="'+a+'";y="'+b+'";'
 for c,m in zip(letters,keys):
  for v in ('z','y'):cmd+=v+'=strreplace('+v+',"'+m+'","'+p29(c)+'");'
 return cmd+'print z;;print x;;print y;'
def dyn(d,k):
 if k=='bison61':return d
 if k=='strml':return strenc(nine.table(d,'pab'))
 if k=='twentynine61':return p29(eleven.table(d,'ixux26'))
 v=seventeen.enc(d,'usera')
 return v if k=='auo' else enc(v)
wrap={'postrado':post,'onezero61':one,'auo':auo,'strml':strml,'twentynine61':twenty}
chains={9:'trans13 strml pab',17:'cforall postrado onezero61 auo usera',11:'gauss26 twentynine61 ixux26'}
prior={'trans13':trans,'cforall':cf,'gauss26':gauss}
info={'postrado':('Postrado',198019,'Variable bindings, title case and print'),'onezero61':('1=0',63916,'Mutable numerals with arithmetic and output'),'auo':('Auo',76459,'Typed expressions, variables and stack operations'),'strml':('StrML',179266,'Base-string edits and index operations'),'twentynine61':('29',157558,'Decimal variables, focus and ASCII printing')}
labels={k:[n,s+' subset / CPython WASI'] for k,(n,r,s) in info.items()}
def pr(x):return start+'\n'+x+'\n'+stop
tests={'onezero61':[('1 = 8\n1 *= 5\n:1','40'),('!65\n!66','AB'),('45=19\n45+=6\n:45','25')],
'auo':[("6 > $x\ni.o:[m.m:$x,7]",'42'),("4>@\n*@\ni.o:[m.a:<@,<@]",'8'),("'name' > $x\ni.o:['Hello $x']", 'Hello name')],
'postrado':[(pr(say+'HELLO WORLD'),'Hello World\n'),(pr('[a,42]\n'+say+'a'),'42\n'),(pr('[_x,7]\n'+say+'"_x"'),'7\n')],
'strml':[('B->C-;','AB'),('a>b^z;','zb'),('A<B$C;','BC')],
'twentynine61':[('start strat 64 ned Estr d {d} 1 p d end','A'),('start strat 33 ned Estr a {a} A p a end','B'),('start 29 29 end','2929')]}
bad=dict(postrado=pr(say+'missing'),onezero61='!x',auo='i.o:[<@]',strml='\\',twentynine61='start p a end')
def register(reg):
 reg('bison61','python',['-B','/tools/ivy50661a.py','bison61'],tests['bison61'],'github.com/akimd/bison/blob/v3.8.2/doc/bison.texi')
 from urllib.parse import quote
 for k,(n,r,_) in info.items():reg(k,'python',['-B','/tools/ivy50661a.py',k],tests[k],'esolangs.org/w/index.php?title='+quote(n.replace(' ','_'))+'&oldid='+str(r))
import json
def grammar(t,strings=False):
 return ('%define api.value.type {const char *}\n' if strings else '')+'%%\n'+t+'\n%%\n'
def bison(s):
 return grammar('start: first last { printf("%s%s", $1, $2); };\nfirst: %empty { $$ = '+json.dumps(s[:1])+'; };\nlast: %empty { $$ = '+json.dumps(s[1:])+'; };',True)
wrap['bison61']=bison
chains[4]='csub bison61 arrowprint'
labels['bison61']=['Bison','Grammar reductions and typed end actions on empty input / CPython WASI']
tests['bison61']=[(grammar('s: a b { printf("%d", $1*$2); }; a: %empty { $$=6; }; b: %empty { $$=7; };'),'42'),(grammar('s: a a { printf("%d", $1+$2); }; a: %empty { $$=9; };'),'18'),(bison('Lime!'),'Lime!')]
bad['bison61']=grammar('s: missing { printf("%d",$1); };')
