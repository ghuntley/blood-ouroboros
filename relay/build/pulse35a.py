import json
def tutor(s):
 assert s.isascii() and not any(c in s for c in '\r\n\t')
 return 'unit    main\nwrite   '+s+'\n'
klhead=':- module main. main :- '
io='unix:unix([stdio(normal(S))]), '
def kl1(s):
 assert s.isascii()
 return klhead+io+'S = [fwrite('+json.dumps(s)+')].'
def citrine(s):
 assert s.isascii()
 body=s.replace('\\','\\\\').replace("'","\\'").replace('\n','\\n').replace('\t','\\t')
 return "Out write: ['"+body+"'].\n"
def oasys(s):
 assert s.isascii()
 return 'class player {}\nmethod init {\n player = create player\n print '+json.dumps(s)+'\n}\n'
wrap={'tutor':tutor,'kl1':kl1,'citrine':citrine,'oasys':oasys}
labels={'tutor':['TUTOR','PLATO TUTOR text display and calculations / CPython WASI'],'kl1':['KL1','KL1 integer goals and output streams / CPython WASI'],'citrine':['Citrine','English Citrine string messages / CPython WASI'],'oasys':['OASYS','OASYS C init and control flow / CPython WASI']}
refs={'tutor':'en.wikipedia.org/wiki/TUTOR_(programming_language)','kl1':'rosettacode.org/wiki/Category:KL1','citrine':'github.com/gabordemooij/citrine','oasys':'rosettacode.org/wiki/Category:OASYS'}
def tbranch(x):return 'unit    test\ncalc    n1⇐'+x+'\nif      n1=42\n.       write   yes\nelse\n.       write   no\nendif\n'
def oc(x):return 'class player {}\nint count\nmethod init {\n player = create player\n '+x+'\n}\n'
controls={
 'tutor':[(tbranch('6×7'),'yes'),(tbranch('3+4'),'no'),('unit    ok\ncalc    n2⇐9\nif      n2>7\n.       write   high\nendif\n','high')],
 'kl1':[(klhead+'A = 6, B := A * 7, io:outstream([print(B),nl]).','42\n'),(klhead+'X := 11 mod 4, Y := X + 2, io:outstream([print(X),print(Y),nl]).','35\n'),(klhead+io+'S = [fwrite("one"),fwrite(" two\\n")].','one two\n')],
 'citrine':[(">> s := ['hello']. Out write: (s upper).",'HELLO'),(">> a := ['abc']. Out write: (a character: 2).",'b'),(">> x := ['1..2']. x replace: ['..'] with: [',']. Out write: x.",'1,2')],
 'oasys':[(oc('count = 3\n while count {\n print count\n count = count - 1\n }'),'321'),(oc('count = 6 * 7\n print count'),'42'),(oc('count = 0\n if count {\n print "bad"\n }\n print "yes"'),'yes')]}
bad={'tutor':'unit    x\nif      n8=4\n.       write   oops\n','kl1':klhead+'X = 3, X = 4, io:outstream([print(X)]).','citrine':"Out write: ['oops].",'oasys':oc('unknown = 4')}
def register(reg):
 for n in wrap:reg(n,'python',['-B','/tools/pulse35a/'+n+'.py'],controls[n],refs[n])
