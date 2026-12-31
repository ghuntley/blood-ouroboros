def lines(s):
    assert s.endswith('\n') and '\r' not in s
    return s[:-1].split('\n')
def csigapuszi(s):
    assert '\n' not in s
    return 'prt('+s+'):\n'
def turinglang(s):
    # Include all printable symbols, even if some first appear during table expansion.
    alphabet=''.join(map(chr,range(32,127)))+''.join(sorted({c for c in s if ord(c)>126}))
    return 'ALPHABET ['+alphabet+']\n'+''.join('TAPE ['+x+']\nREAD\n' for x in lines(s))
def messages(s,myname):
    return ''.join(myname+'("'+x.replace('"','""')+'")'+(';' if myname=='ShowMessage' else '')+'\n' for x in lines(s))
def ppl(body):return 'proc main\n'+body+'\nend;\n'
def sal(body):return 'PROC Main()\n'+body+'\nEND\n'
def pocketppl(s):return ppl(messages(s,'ShowMessage').rstrip('\n'))
def tsesal(s):return sal(messages(s,'Message').rstrip('\n'))
def aa(body):return 'Using #HASH-OFF, OPTION OICC ="^" , CICC ="^"\n'+body+'\n'
def acurity(s):
    return aa('VAR z: STRING\nSET z = "^"\n'+'\n'.join('>>'+x.replace('^','^z^') for x in lines(s)))
def dream(body):return 'BFB 1: From afar\nScene 1:\n'+body+'\nLeafy: Announcer, let me buy Dream Island!\n'
def dreamisland(s):
    return dream('\n'.join('Tennis Ball: Coiny, tell me your message!\nCoiny: I have to say '+x+'!' for x in lines(s)))
wrap={f.__name__:f for f in (dreamisland,acurity,tsesal,pocketppl,turinglang,csigapuszi)}
labels={
'dreamisland':['Dream Island','Episode scenes, comparisons, increments, divisibility and dialogue / CPython WASI'],
'acurity':['Acurity Architect','Template generation, interpolation, typed locals, functions and counted loops / CPython WASI'],
'tsesal':['TSE SAL','Editor macro variables, strings, formatting and counted loops / CPython WASI'],
'pocketppl':['PPL','ArianeSoft Pocket Programming Language procedure, arrays and updates / CPython WASI'],
'turinglang':['TuringLang','Custom alphabet, tape manipulation and finite state machine / CPython WASI'],
'csigapuszi':['Csigapuszi','Unencrypted byte tape, counted loops and tests / CPython WASI']}
ask='Tennis Ball: Coiny, tell me your message!\nCoiny: I have to say myself!'
inc="Coiny: Gah, not true! I'm better than that!"
tests={
'acurity':[(aa('VAR n: SHORT\nDO n = 1 TO 3\n>>^STR(n * n)^\nENDDO'),'1\n4\n9\n'),(aa('VAR t: STRING\nSET t = REPEAT("ox", 2)\n>>^t^!'),'oxox!\n'),(aa('>>^STR(2 + LENGTH("cat"))^'),'5\n')],
'tsesal':[(sal('INTEGER n = 3\nMessage(n * 4)'),'12\n'),(sal('STRING x[10] = "04"\nMessage(Format(Length(x),":",Val(x)+1))'),'2:5\n'),(sal('INTEGER i\nFOR i = 1 TO 3\nMessage(i)\nENDFOR'),'1\n2\n3\n')],
'pocketppl':[(ppl('Dim(a$, 4);\na$[3] = 8;\na$[3] += 9;\nShowMessage(a$[3]);'),'17\n'),(ppl('x$ = 6;\nShowMessage(x$++);\nShowMessage(x$);'),'6\n7\n'),(ppl('s$ = "ring";\nDim(x$, 2);\nx$[0] = s$;\nShowMessage(x$[0]);'),'ring\n')],
'dreamisland':[(dream("Leafy: Coiny, you're as useful as Three!\n"+inc+'\n'+ask),'4\n'),(dream("Leafy: Coiny, you're as useful as Zero!\nScene 2:\n"+inc+'\n'+ask+'\nBlocky: If Coiny is not as useful as Three, then we must continue to Scene 2!'),'1\n2\n3\n'),(dream("Leafy: Coiny, you're as useful as Five!\nGelatin: If you're so divisible by Three, tell me your message!\nCoiny: I have to say no!\nGelatin: And what else?\nCoiny: I have to say myself!"),'5\n')],
'turinglang':[('TAPE [001]\nA 01RA 10XH INIT\nRUN\nREAD','110\n'),('TAPE [101101]\nCUT 1 3\nREAD','101\n'),('ALPHABET [xy]\nTAPE [yy]\nELONGATE L x 2\nHEAD 1\nA xyXH yyXH INIT\nRUN\nREAD','xyyy\n')],
'csigapuszi':[('s(0,255):\n++:\nprt(v(0)):','1'),('!{3}(\n>++<:\n);\nprt(v(1)):','6'),('g(4):\n-:\n?{v(4)=255}(\nprt(ok):\n);','ok')]}
bad={'tsesal':sal('Message(missing)'),'pocketppl':ppl('Dim(b$, 2);\nShowMessage(b$[2]);'),'acurity':aa('>>^unknown^'),'dreamisland':dream('Four: Then we must continue to Scene 8!'),'csigapuszi':'g(123):\n*:', 'turinglang':'TAPE [102]\nREAD'}
refs={'tsesal':'rosettacode.org/wiki/A%2BB#TSE_SAL','pocketppl':'rosettacode.org/wiki/Category:PPL','acurity':'rosettacode.org/wiki/100_doors#Acurity_Architect','dreamisland':'esolangs.org/wiki/Dream_Island','csigapuszi':'esolangs.org/wiki/Csigapuszi','turinglang':'github.com/AGO061/TuringLang'}
def register(reg):
    for k in wrap:
        sample='OK "a" ^\\ x'+('' if k=='csigapuszi' else '\n')
        reg(k,'python',['-B','/tools/arc49745a/main.py',k],tests[k]+[(wrap[k](sample),sample)],refs[k])
