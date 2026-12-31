import json
D='__INSERT_TABLE__'
class Compiled(str):pass
def line(s):
 assert s.isascii() and s.endswith('\n') and '\n' not in s[:-1]
 return s[:-1]
def two(s):
 body=line(s)
 assert '"' in body
 key=next(chr(i) for i in range(33,127) if chr(i) not in body+'0123456789abcdefX')
 return key+' -> "\nCELLS\n'+body.replace('"',key)+'\n'
def code(s,k):
 if k=='sprhspr':f=lambda c:'='+c+' Pc '
 elif k=='wheelspr':f=lambda c:'C61C'+str(ord(c))+'C32C80C99C32'
 elif k=='forgetspr':f=lambda c:'PUSH '+str(ord(c))+'\nCHAR\nPOP\nNOTE\n'
 else:raise ValueError(k)
 return s.translate({i:f(chr(i)) for i in range(128)})
def make(s,k):
 x=Compiled(D.join(code(t,k) for t in s.split(D))+("\n" if k=="wheelspr" else ""))
 x.original=s
 return x
def sprh(s):return make(s,'sprhspr')
def wheel(s):
 if not isinstance(s,Compiled):
  return ''.join('C'+str(ord(c)) for c in s)
 return make(s.original,'wheelspr')
def wml(s):
 if not isinstance(s,Compiled):return '<: print '+json.dumps(s)+'; :>'
 raw=s.original
 # Interpolate a split of the data using ePerl's default argument for ord.
 lit=raw.replace('\\','\\\\').replace("'","\\'").replace('\n',"' . \"\\n\" . '")
 assert ':>' not in lit and '<:' not in lit
 return """<: for (split //, '"""+lit+"""') { print "C61C", ord, "C32C80C99C32"; } :>\n"""
def buddy(s):return '+ =AnythingPerfect\n  - '+line(s)+'\n'
def forget(s):return make(s,'forgetspr')
def ctalk(s):
 if not isinstance(s,Compiled):return 'print('+json.dumps(s)+');\n'
 alphabet=''.join(map(chr,range(1,128)))
 assert s.original.isascii()
 def q(t):
  return json.dumps(t).replace('$',r'\u0024')
 return 's='+q(s.original)+';\na='+q(alphabet)+';\nfor(i=0;i<length(s);i=i+1){print("PUSH ",1+indexOf(a,substring(s,i,i+1)),"\\nCHAR\\nPOP\\nNOTE\\n");}\n'
wrap=dict(ctalkspr=ctalk,forgetspr=forget,buddyspr=buddy,wmlspr=wml,wheelspr=wheel,sprhspr=sprh,twodspr=two)
labels={
 'ctalkspr':['c-talk','Knizhnik C-Talk expressions, string primitives, loops and output / QuickJS'],
 'forgetspr':['Forget Me Not','Timed-comment stack machine with arithmetic and output / QuickJS'],
 'buddyspr':['BuddyScript','Utterance matching and response selection / QuickJS'],
 'wmlspr':['WML','Website Meta Language pass 2 tags and pass 3 ePerl subset / QuickJS'],
 'wheelspr':['Wheel','Rotating byte deque with decimal codons / QuickJS'],
 'sprhspr':['Sprh','Two-dimensional byte grid, immediates and Pc/Pi / QuickJS'],
 'twodspr':['2dLang','Planar diagram rewrite rules to fixed point / QuickJS']}
refs={'ctalkspr':'http://www.garret.ru/ctalk.html','wmlspr':'https://github.com/thewml/website-meta-language/blob/485ff326bdebf2e5bac00bd128c8db7e17ac05e7/src/wml_docs/wml_intro.pod','buddyspr':'https://pldb.io/concepts/buddyscript.html'}
for k,rev in [('forgetspr',96876),('wheelspr',88956),('sprhspr',183184),('twodspr',192901)]:
 refs[k]='https://esolangs.org/w/index.php?title='+labels[k][0].replace(' ','_')+'&oldid='+str(rev)
def register(reg):
 tests={
 'ctalkspr':[('x=6;println(x*7);','42\n'),('s="xyz";for(i=0;i<length(s);i=i+1){print(indexOf(s,substring(s,i,i+1)));}','012')],
 'forgetspr':[('PUSH 9\nADD 4\nVAL\nNOTE\nEND','13'),('PUSH 70\nSUB 5\nCHAR\nNOTE\nDUP\nADD 1\nCHAR\nNOTE\nEND','AB')],
 'buddyspr':[('+ farewell\n  - Bye\n+ hello\n  - Hi\n+ =AnythingPerfect\n  - Other\n','Hi\n'),('+ later\n  - Wait\n+ =AnythingPerfect\n  - Default\n','Default\n')],
 'wmlspr':[('<define-tag who>Kit</define-tag>Hello <who>','Hello Kit'),('<: for (split //, "Az") { print ord, "!"; } :>','65!122!')],
 'wheelspr':[('+65C>+66C<+2C','ABC'),('+7-2V','5')],
 'sprhspr':[('=A +1 Pc R1 =x Pc L1 Pc','BxB'),('-- +7 *6 Pi','42')],
 'twodspr':[('0& -> _N\nN0 -> _0\nCELLS\n0&0\n','__0\n'),('# -> _\n_    #\nCELLS\n#_\n_#\n__\n','__\n__\n##\n')]}
 for k,t in tests.items():
  msg='Test "4"\n'
  t.append((wrap[k](msg),msg))
  reg(k,'qjs',['--std','--script','/tools/spr52002a/guest.js',k],t,refs[k])
