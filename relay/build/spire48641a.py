D='__INSERT_TABLE__'
def nine41(s):
 assert s.endswith('\n') and not any(ch in s.replace(D,'') for ch in '_$*')
 return ''.join('>'+x.replace(' ','_')+' ' for x in s[:-1].split('\n'))+'end\n'
def fair41(s):
 assert s.endswith('\n') and '"' not in s
 return ''.join('They said: "'+x+'".\n' for x in s[:-1].split('\n'))
def takeover41(s):
 assert s.endswith('\n')
 return '['+s.translate(str.maketrans({'[':']-[[',']':']-][','"':'],![','\n':'],\t['}))[:-4]+'\n'
def battle41(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'think\nprint("'+s[:-1]+'")\n'
def beef41(s):
 assert s.endswith('\n')
 return ''.join("DON'T CALL ME NEEDY\nCOOL STORY BRO\n"+x+"\nYOYLECAKE\n" for x in s[:-1].split('\n'))
def ml41(s):
 assert s.endswith('\n') and ' ' not in s and '\n' not in s[:-1]
 return 'print '+s
wrap={f.__name__:f for f in (nine41,fair41,takeover41,battle41,beef41,ml41)}
meta={
 'battle41':('Battlethought','110092','Two-command thought windows, assignment and output'),
 'takeover41':('Takeover','54975','Byte snapshot definitions and program stack'),
 'fair41':('Fairytale','126041','Poetic arithmetic declarations and dialogue'),
 'nine41':('Nine','70932','Line predicates and iterative variable interpreter'),
 'beef41':('Beefydie','153962','Stack, memory and nested action evaluator'),
 'ml41':('MLang (Mihai Popa)','136110','Single instruction integer and text evaluator')}
labels={k:[n,desc+' / CPython WASI'] for k,(n,r,desc) in meta.items()}
controls={
 'battle41':[('think\nx = 73\nprint(x)','73\n'),('think\nprint("go")\nTERMINATE','go\n'),('think\nx = 1\nx = 2\nprint(x)','Your friend is going to get struck by lightning\n')],
 'takeover41':[('[[abc]]>XX','abc'),('[[old]]>X[X]>Y[[new]]>XYX','oldnew'),(',-,A',' .B'[1:]),('[z[a]b]-]','z[a]b]')],
 'fair41':[('The king was tall boy.\nI said: "The king."','43.\n'),('Kate was 9.\nDan was Kate times 4.\nThey said: "Dan".','36\n'),('The book read "magic".\nI said: "The book!"','magic!\n')],
 'nine41':[('~#n.1 >$n$* ($n$|3) end\n#n+1','123'),('#a.7 #a+8 ($a$%3) >$a$ end','15\n'),('#x.Blue_sky >$x$ end','Blue sky\n')],
 'beef41':[("DON'T CALL ME NEEDY\nYOU PLAYED FOUR\nNO AND THAT'S IT\nNOOO\nYOYLECAKE\nYOYLECAKE","7\n"),("NOOO\nI WANT REVENGE\nNOT MY CHEESECAKE\nDON'T CALL ME NEEDY\nYEAH YEAH WE KNOW\nOMIGOSH\nYOYLECAKE","4\n"),("DON'T CALL ME NEEDY\nCOOL STORY BRO\ncar\nI ONLY COUNT ONE\nYOYLECAKE","3\n")],
 'ml41':[('mul 7 8','56\n'),('mod -17 5','-2\n'),('div 11 4','2\n'),('print Hello','Hello\n')]}
def register(reg):
 for k,(name,rev,_) in meta.items():
  reg(k,'python',['-B','/tools/spire48641a/guest.py',k],controls[k],'esolangs.org/w/index.php?title='+name.replace(' ','_')+'&oldid='+rev)
