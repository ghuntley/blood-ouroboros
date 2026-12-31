import json,re
q=json.dumps
def macro11(s):
 assert s.isascii()
 data=''.join('/'+p+'/' if p not in {'/','\n','"','\\','$'} else '<'+str(ord(p))+'>' for p in re.findall(r'[^/"\n\\$]+|[/"\n\\$]',s))
 return '.MCALL .PRINT .EXIT\n.RADIX 10\nM: .ASCII '+data+'<128>\n.EVEN\nSTART: .PRINT #M\n.EXIT\n.END START\n'
def telcomp(s):
 assert '"' not in s and s.endswith('\n')
 return ''.join('1.%08d PRINT "%s"\n'%(i,x) for i,x in enumerate(s[:-1].split('\n'),1))
def newtonscript(s):return 'Print('+q(s)+');\n'
def imhexpl(s):
 assert s.endswith('\n')
 return 'std::print("{}", '+q(s[:-1])+');\n'
def gora(s):
 assert s.endswith('\n')
 return 'ex '+q(s[:-1])+'\n'
def speedie(s):
 assert s.endswith('\n') and '$' not in s
 return 'main\n    printline '+q(s[:-1])+'\n'
spec={
'macro11':('MACRO-11','PDP-11 assembly and RT-11 monitor subset','rosettacode.org/w/index.php?title=Hello_world/Text&oldid=423581#MACRO-11',[
('.MCALL .PRINT .EXIT\nT: .ASCII /Hi/<200>\n.PRINT #T\n.EXIT','Hi'),
('MOV #76,R0\nADD #3,R0\n.TTYOUT\n.EXIT','A'),
('MOV #3,R1\nMOV #101,R0\nL: .TTYOUT\nINC R0\nSOB R1,L\n.EXIT','ABC')]),
'telcomp':('TELCOMP','Numbered TELCOMP steps, FOR, IF and SET','en.wikipedia.org/w/index.php?title=TELCOMP&oldid=1341006228',[
('1.01 SET X=6*7\n1.02 PRINT X','42\n'),
('1.01 PRINT X^2 FOR X=1:1:3','1\n4\n9\n'),
('1.01 DO PART 2\n1.02 DONE\n2.01 PRINT "yes" IF 4>3\n2.02 PRINT 1 IF 0>1','yes\n')]),
'newtonscript':('NewtonScript','NewtonScript frames and slot lookup','github.com/gnue/NEWT0/blob/cb7482c4908f2e0ce86c93faf6a5b3997d958143/sample/test_all.newt',[
('local t := {x: 6, y: 7}; Print(t.x*t.y);','42'),
('local x := 9; x := x + 1; Print(x);','10'),
('local f := {name: "Mac"}; Print(paramStr("Hi ^0", [f.name]));','Hi Mac')]),
'imhexpl':('ImHex Pattern Language','ImHex scalar declarations, widths and std formatting','github.com/WerWolv/ImHex-Patterns/blob/196695e37b2b4df8d231d924bf09de4c6cbb2058/includes/std/io.pat',[
('u16 x = 6; std::print("{}",x * 7);','42\n'),
('u8 n = 65; std::print("{:04X}",n);','0041\n'),
('auto s = std::format("{}:{}",3,7); std::print("{}",s);','3:7\n')]),
'gora':('Gora','Mitŝ Ex conditions and branching','esolangs.org/w/index.php?oldid=184510',[
('i←0\nvof̂ i==0:ex 42','42\n'),
('i←1\nvof̂ i==0:ex 0\notheffe:ex "one"','one\n'),
('sax 3\nex 10\nex 20','20\n')]),
'speedie':('Speedie','Speedie main, expressions and iterators','pldb.io/concepts/speedie.html',[
('main\n    printline 3 + 4','7\n'),
('main\n    || items = [5,6,7]\n    for i in items\n        printline i','5\n6\n7\n'),
('main\n    printline ["a","b"][1]','b\n')])}
labels={k:[name,desc+' / CPython WASI'] for k,(name,desc,ref,tests) in spec.items()}
wrap={k:globals()[k] for k in spec}
def register(reg):
 for k,(_,_,ref,tests) in spec.items():reg(k,'python',['-B','/tools/arc49712a/main.py',k],tests,ref)
