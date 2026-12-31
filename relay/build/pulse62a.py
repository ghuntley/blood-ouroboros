import re
def extension(s):
    assert s and not any(c.isspace() for c in set(s)) and not (s.startswith('#') and len(s)==2)
    return 'print '+s+'\nset a\nprint #a\n'
def indicode(s):
    assert s.endswith('\n') and '\r' not in s
    return ''.join('eval print '+re.sub(r'["@{}#]',lambda m:'{decode '+str(ord(m[0]))+'}',line)+'\n' for line in s[:-1].split('\n'))
def gential(s):
    assert s.endswith('\n') and '"' not in s and '\r' not in s
    return ''.join('Throw up "'+line+'"\nPrint\n' for line in s[:-1].split('\n'))
def m204(s):
    assert s.endswith('\n') and '\r' not in s
    return "BEGIN\n"+''.join("PRINT '"+line.replace("'","''")+"'\n" for line in s[:-1].split('\n'))+"END\n"
wrap={'m204':m204,'gential':gential,'indicode':indicode,'extension':extension}
labels={
 'm204':['Model 204','Model 204 SOUL reporting and numeric request subset / CPython WASI'],
 'gential':['Gential','Gential one-register machine / CPython WASI'],
 'indicode':['Indicode','PostThing single-post interpreter / CPython WASI'],
 'extension':['Extension','Extension v1 string and loop interpreter / CPython WASI']}
refs={'m204':'m204wiki.rocketsoftware.com/index.php?title=Report_generation',
      'extension':'esolangs.org/w/index.php?title=Extension&oldid=133060',
      'gential':'esolangs.org/w/index.php?title=Gential&oldid=208747',
      'indicode':'esolangs.org/w/index.php?title=Indicode&oldid=157505'}
tests={
'm204':[("BEGIN\n%N = (3 + 4) * 6\nPRINT 'answer' AND %N WITH '!'\nEND\n","answer 42!\n"),
        ("BEGIN\n%X = 'Eve'\nPRINT %X WITH 'ok' AT COLUMN 6\nEND\n","Eve  ok\n"),
        (m204("a'b\nsecond\n"),"a'b\nsecond\n")],
'gential':[('Throw up 7\nPrint\nPrint\n','7\n7\n'),
           ('Throw up 4\nThrow up "new"\nPrint\n','new\n'),
           ('Go fish\nThrow up 42\nPrint\n','42\n')],
'indicode':[('sets x multiply echo 6 : echo 7\neval print {get x}\n','42\n'),
            ('set word x\nif equal get word : echo x then print yes!\n','yes!\n'),
            ('eval print {decode 65 66}\neval print {multiply echo hi : echo 3}\n','AB\nhihihi\n'),
            (indicode('a{b}"@x#\n'),'a{b}"@x#\n')],
'extension':[('print abc\nset a\nfor #a\nprint .\nend','a.b.c.'),
             ('print ab\nset a\nprint #a\nprint #a\nset b\nif #b abab\nprint yes\nendif','yes'),
             ('for xy\nset c\nif #c x\nprint X\nset d\nendif\nend\nprint #d\nprint #c','Xy'),
             (extension('A"b%\\'),'A"b%\\')]}
neg={'m204':'BEGIN\nPRINT %UNKNOWN\nEND','gential':'Throw up 1\nPint','indicode':'eval print {decode oops}','extension':'if x y\nprint z'}
def register(reg):
    for n in wrap:reg(n,'python',['-B','/tools/pulse62a/'+n+'.py'],tests[n],refs[n])
