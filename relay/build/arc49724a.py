import json
def pearlprog(body):
 return 'MODULE (RELAY); SYSTEM; TERMINAL:DIS<->SDVLS(2); PROBLEM; SPC TERMINAL DATION INOUT ALPHIC DIM(,) TFU MAX FORWARD CONTROL (ALL); MAIN:TASK; OPEN TERMINAL; '+body+' CLOSE TERMINAL; END; MODEND;\n'
def pearl(s):
 assert '\n' not in s.rstrip('\n')
 return pearlprog("PUT '"+s.rstrip('\n').replace("'","''")+"' TO TERMINAL BY A"+(', SKIP' if s.endswith('\n') else '')+';')
def lml(s):return json.dumps(s)+'\n'
def fire(commands,one='A',two=' '):
 return '.memField\n++++\n+12+\n++++\n1: '+json.dumps(one)+'\n2: '+json.dumps(two)+'\n.cannonCommands\n'+commands+'\n.end\n'
def ballistic(s):return fire('fire(1,0,15)',s)
wrap=dict(pearl24=pearl,lml24=lml,ballistic24=ballistic)
labels={
 'lml24':['LML','Lazy ML expression subset with deferred bindings / CPython WASI'],
 'ballistic24':['BallisticScript','Projectile grid and register VM / CPython WASI'],
 'pearl24':['PEARL','Single-task fixed and terminal DATION subset / CPython WASI']}
refs={'lml24':'vps.seomastering.com/wiki/Lazy_ML','ballistic24':'esolangs.org/w/index.php?title=BallisticScript&oldid=133405','pearl24':'en.wikipedia.org/w/index.php?title=PEARL_(programming_language)&oldid=1205384472'}
def fixed(body):return pearlprog(body).replace('OPEN TERMINAL;', 'DCL X FIXED INIT(6); OPEN TERMINAL;')
tests={
 'lml24':[('let x = 6 in if x*7 = 42 then "yes" else "no"','yes'),('let x = 4 in let x = x-1 in if x<2 then "A" else "B"','B'),(lml('abc\n'),'abc\n')],
 'ballistic24':[(fire('fire(1,0,45)\nmove(1,0)\nfire(1,0,35)\nfire(1,0,15)'),'a'),(fire('fire(1,0,25)\nfire(1,0,25)\nmove(1,0)\nfire(1,0,5)\nfire(1,0,15)','!'),'B'),(fire('fire(4,0,15)','Y','Z'),'Z')],
 'pearl24':[(fixed('X := X*7; PUT X TO TERMINAL BY F(2);'),'42'),(fixed('X := X-2; PUT X TO TERMINAL BY F(3), SKIP;'),'  4\n'),(pearl("I've\n"),"I've\n")]}
bad={'pearl24':pearlprog('PUT X TO TERMINAL BY F(2);'),'lml24':'let x = 1 in missing','ballistic24':fire('fire(12,0,15)')}
def register(reg):
 for k,v in tests.items():reg(k,'python',['-B','/tools/arc49724a.py',k],v,refs[k])
def singmain(body):return 'requires "sio"; public fn singmain(argv [*]string) i32 { '+body+' return(0); }\n'
def sing(s):return singmain('sio.print('+json.dumps(s)+');')
def haczyk(s):
 assert s.endswith('\n') and '//' not in s and '<' not in s
 return '?1()\n'+s+')\n'
def lexp(s):
 assert s.isascii()
 enc={i:'Z%02X'%i for i in range(128) if not chr(i).isalnum() or chr(i) in 'ZQ'}
 enc[36]='Q'
 return 'main(): emit(T'+('__INSERT_TABLE__'.join(k.translate(enc) for k in s.split('__INSERT_TABLE__')))+')\nemit(Text x): Join(Empty,x)\n'
wrap.update(sing24=sing,haczyk24=haczyk,lexp24=lexp)
refs.update(sing24='github.com/mdegirolami/sing/blob/a77e88c51a3f333b7b533dea104a031c0a636070/singmake/sing/singmake.sing',haczyk24='esolangs.org/w/index.php?title=Haczyk&oldid=179082',lexp24='esolangs.org/w/index.php?title=Lazy_expander&oldid=204960')
labels.update(sing24=['Sing','Sing immutable locals and typed expression subset / CPython WASI'],haczyk24=['Haczyk','Bartering dictionaries and counted loops / CPython WASI'],lexp24=['Lazy expander','Lazy constructor and overload evaluator, Text I/O / CPython WASI'])
tests.update(sing24=[(singmain('let x = 7; sio.print(string(x * 6));'),'42'),(singmain('let x = 2; let y = x+3; sio.print("demo " + string(y));'),'demo 5'),(sing("hello"),"hello")],haczyk24=[('a +<2 b\nb +<3 a\na[a]\nb[a]','a[a]: 2\nb[a]: 1\n'),('x +<2 abc\n?3()\nx -<1 a\n)\nx[a]','x[a]: -1\n'),('?2()\nhello//comment\n)','hello\nhello\n')],lexp24=[('main(): dbl(Ta)\ndbl(Text x): Join(x,x)','aa'),('A: ()\nB: ()\nmain(): Join(f(B),f(A))\nf(A): T1\nf(B): T0','01'),('main(): first(Join(Tfoo,loop()))\nloop(): loop()\nfirst(Join x): Tbar','bar'),(lexp('hello $\n'),'hello $\n')])
bad.update(sing24=singmain('sio.print(2);'),haczyk24='?4()\nx +<1 a',lexp24='main(): f(Empty)\nf(Join): Tbad')
