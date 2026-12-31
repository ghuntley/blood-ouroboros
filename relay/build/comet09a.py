def wcda(s):
    assert s.endswith('\n')
    return 'S"“'+s[:-1].replace('”','”p”‘“')+'”O'
def quakescript(s):
    assert s.endswith('\n')
    rows=s[:-1].split('\n')
    assert not any(x.endswith('\\') or x=='theta' for x in rows)
    return ''.join('echo "'+x.replace('"','\\"')+'"\n' for x in rows)
def lock(s):
    assert s[0] not in '{}><?+-*/%=^:$#&' and not s[0].isspace()
    return '{main\n'+s.replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t')+'\n<main\n}\n'
def wtfzomfg(s):
    b=s.replace('\\','\\\\').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')
    return '."'.join("'"+x+'"' if x else '' for x in b.split('"'))+'\n'
wrap={n:globals()[n] for n in ('wcda','quakescript','lock','wtfzomfg')}
labels={
'wcda':['WCDA','WCDA stack, jumps and string machine / CPython WASI'],
'lock':['LOCK','LOCK key-controlled virtual machine / CPython WASI'],
'quakescript':['QuakeScript','WoodyFan3412 console machine / CPython WASI'],
'wtfzomfg':['WTFZOMFG','Jay Songdahl tape and branch interpreter / CPython WASI']}
def register(reg):
    def add(n,file,tests,page):
        reg(n,'python',['-B','/tools/comet09a/'+file+'.py'],tests,'esolangs.org/w/index.php?title='+page)
    add('wcda','wcda',[
      ('S"28-\'O','6\n'),
      ('S"pA‘“BC”O','ABC\n'),
      ('S"8j“NO”“YES”O','YES\n'),
      (wcda('ABC”D\n'),'ABC”D\n')],'WCDA&oldid=117523')
    add('lock','lock',[
      ('{main\n#6\n=x\n#7\n*x\n=y\n$y\n<main\n}\n','42'),
      ('{next,ok\nRun\\n\n<ok\n}\n{main\n#1\n?ok\n>next\n<main\n}\n','Run\n'),
      ('{main\n#1\n=x\n#3\n<main\n>count\n}\n{count\n=n\n$n\n-x\n<count\n?count\n}\n','321'),
      (lock('a\\b\nc\t'),'a\\b\nc\t')],'LOCK&oldid=96984')
    add('quakescript','quake',[
      ('set "15";add 30;add 45;echo "theta"','90\n'),
      ('set 3\n#loop\necho theta;dec;jnz #loop','3\n2\n1\n'),
      ('set "Hi";write 1;set 0;jze #g;exit\n#g\nread 1;join "!";echo theta','Hi!\n'),
      (quakescript('a"b; c\n'),'a"b; c\n')],'QuakeScript&oldid=163420')
    add('wtfzomfg','wtf',[
      ('=6>=7<m\\','42'),
      ('=3(\\-)','321'),
      ('=65 & > + v < v','BA'),
      ('=2 ;loop \\ - ?loop','21'),
      (wtfzomfg('Hello "World"!\n'),'Hello "World"!\n')],'WTFZOMFG&oldid=45115')
