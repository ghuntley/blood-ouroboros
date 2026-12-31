import re,json
def hixgred(s):
    return ''.join(str(ord(t))+'Pritn' if t=='"' or t.isspace() else '"'+t+'"' for t in re.split(r'(["\s])',s) if t)+'Escape\n'
def klon(s):
    assert s.endswith('\n') and all(c not in s[:-1] for c in ' \t\r\n')
    return 'in '+s[:-1]+'\nout\n'
def english201571(s):
    assert s.endswith('\n')
    return ''.join('the message is '+json.dumps(t)+'\nprint message\n' for t in s[:-1].split('\n'))
def jezik(s):
    assert s.isascii()
    rows=[]
    for t in re.split(r'([\t\r\n]| {2,})',s):
        if not t:continue
        begin=len(t)-len(t.lstrip(' '))
        body=t.strip(' ')
        if t.isspace():begin=len(t);body=''
        def output(c):
            rows.append('DODAJ BROJ '+str(ord(c)))
            rows.append('ISPRINTAJ BROJ KAO ASCII ZNAK')
        for c in t[:begin]:output(c)
        if body:rows.append('ISPRINTAJ RECENICU '+body)
        for c in t[begin+len(body):]:output(c)
    return '\n'.join(rows)+'\nPRESTANI SE DERATI\n'
wrap={k:globals()[k] for k in ('jezik','english201571','klon','hixgred')}
labels={
'jezik':['Jezik','Jezik stack and label interpreter / CPython WASI'],
'english201571':['Language','English declarations and conditionals / CPython WASI'],
'klon':['Klon','Klon bounded cell and clipboard machine / CPython WASI'],
'hixgred':['Hixgred','Hixgred cell operations and line control / CPython WASI']}
def register(reg):
    def add(n,path,tests,rev):
        reg(n,'python',['-B','/tools/pulse09a/'+path+'.py'],tests,'esolangs.org/w/index.php?title='+labels[n][0]+'&oldid='+str(rev))
    add('jezik','jezik',[
      ('DODAJ BROJ 6\nDODAJ BROJ 7\nUZMI DVA BROJA I POMNOŽI IH\nISPRINTAJ BROJ','42'),
      ('DODAJ BROJ 3\nDEFINISI LINIJU loop\nDUPLICIRAJ BROJ\nISPRINTAJ BROJ\nDODAJ BROJ 1\nUZMI DVA BROJA I ODUZMI IH\nDUPLICIRAJ BROJ\nAKO JE BROJ ISTINIT SKOCI NA LINIJI loop','321'),
      ('DODAJ BROJ 97\nDODAJ BROJ 0\nIZABERI BROJ KOJI JE NA POZICIJI BROJA\nISPRINTAJ BROJ KAO ASCII ZNAK','a'),
      (jezik('A  bc\n Q\t'),'A  bc\n Q\t')],188111)
    add('english201571','english',[
      ('the tree and leaves are "growing"\nprint tree and leaves','growing growing\n'),
      ('life is 44 - 2\nif life isnt 42 then print life else print true ok','true\n'),
      ('life is 6 * 7\nif life is 42 then print life ok','42\n'),
      (english201571('in "abc"\nout\n'),'in "abc"\nout\n')],201571)
    add('klon','klon',[
      ('in 6\n* 7\nout\n','42\n'),
      ('in abc\ncopy\nright\nin xyz\npaste\nout\nleft\nout\n','xyzabc\nabc\n'),
      ('in 19\n- 2\n/ 3\nout\nexit\nmissing','5\n'),
      (klon('Hello_world\n'),'Hello_world\n')],73294)
    add('hixgred','hixgred',[
      ('60 5+Pritn>33Pritn<Pritn','A!A'),
      ('3 22*Pritn 1-Pritn','BA'),
      ('"Hello, World!" Escape','Hello, World!'),
      (hixgred('A" b\n'),'A" b\n')],156506)
