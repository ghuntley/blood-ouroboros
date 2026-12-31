import json
def fcomp(s):
    assert s.endswith('\n') and '\r' not in s and all(x.rstrip()==x for x in s[:-1].split('\n'))
    return '!'+s[:-1].replace('\n','\n!')+'\n'
def cards(s):
    assert s.endswith('\n') and '\r' not in s
    return 'A write in rows\n'+''.join('A write annotation '+x+'\n' for x in s[:-1].split('\n'))
def filesys(s):
    assert s.isascii() and s.endswith('\n') and '\n' not in s[:-1]
    return 'mkdir /tmp\nout "'+s[:-1].replace('"','""')+'" > /tmp/code.a\necho /tmp/code.a\n'
def boron(s):
    assert s.endswith('\n') and '\r' not in s
    return 'print "'+s[:-1].replace('^','^^').replace('"','^"').replace('\n','^/').replace('\t','^-')+'"\n'
def nip(s):
    assert s.isascii()
    return ';\nprintf("%s",'+json.dumps(s)+');\n0;\n'
def obj(s):
    assert s.isascii()
    return 'printf '+json.dumps(s.replace('%','%%'))+'\n'
wrap={'fcomp09':fcomp,'aecards09':cards,'filesys09':filesys,'boron09':boron,'nip09':nip,'uaf09':obj}
labels={
'fcomp09':['FCompiler','Constants and recursive macro expansion / Python WASI'],
'aecards09':['Analytical Engine Programming Cards','50-digit store, mill, branches and annotation cards / Python WASI'],
'filesys09':['FileSys','Virtual directories and typed string and decimal files / Python WASI'],
'boron09':['Boron','Prefix expressions, variables, block selection and loops / Python WASI'],
'nip09':['NIP','Four-clause expression loop and printf / Python WASI'],
'uaf09':['Use-after-free','Virtual byte objects, peek, poke and printf / Python WASI']}
tests={
'fcomp09':[('funct greet\n!hi %1%\nend\nconst person Sam\ngreet person\n','hi Sam\n'),('funct m\n!label%u%\nend\nm\nm\n','label2\nlabel3\n'),('funct a\n!%1%:%1%\nend\nfunct b\na %1%\nend\nb big\n','big:big\n')],
'aecards09':[('N1 6\nN2 7\n*\nL1\nL2\nP\n','42\n'),('N1 9\nN2 4\n-\nL1\nL2\nS3\n+\nL3\nL1\nP\n','14\n'),('CF+1\nA write annotation bad\nA write annotation good\n','good\n')],
'filesys09':[('mkdir /d\nout "one" > /d/f.a\nout "two" > /d/f.a\necho /d/f.a\n','two\n'),('mkdir /d\nmkdir /d/t\nout 2.50 > /d/t/n.n\necho /d/t/n.n\n','2.50\n'),('out "a" > /a.a\nout "b" > /b.a\necho /b.a\necho /a.a\n','b\na\n')],
'boron09':[('a: 4 loop 3 [a: mul a 2] print a','32\n'),('either equal? 2 3 [print 0] [print add 6 1]','7\n'),('print size? "abc"','3\n')],
'nip09':[('i; i=2; i<=4; printf("%d",i),++i','234'),('a; a=6; a>2; printf("%d ",a*a),a-=2','36 16 '),(';printf("%d",2+3*4);0;','14')],
'uaf09':[('?! ptr\nptr : malloc sizeof(char)\npoke ptr 65\nprintf "%c" ` peek ptr\n','A'),('?! name\nname : "Test"\nprintf "%d" ` peek name\n','84'),('?! n\nn : malloc 1\npoke n -9\nprintf "%d" ` peekuc n\n','247')]}
bad={'fcomp09':'funct x','aecards09':'N1001 4','filesys09':'echo /a.a','nip09':'x; y=3;0;','boron09':'print unknown','uaf09':'peek unknown'}
def register(reg):
    for k,tool,rev in zip(wrap,['fcompiler','cards','filesys','boron','nip','objects'],[157384,82079,37356,0,62206,192306]):
        ref='esolangs.org/w/index.php?title='+labels[k][0].replace(' ','_')+'&oldid='+str(rev) if rev else 'urlan.sourceforge.net/boron/doc/UserManual.html'
        reg(k,'python',['-B','/tools/spire48609a/'+tool+'.py'],tests[k],ref)
