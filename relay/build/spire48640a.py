from itertools import groupby
import re
D='__INSERT_TABLE__'
def catcode(s):
    return ''.join(('~' if c in ':/$ .#%&]@~[+' else '')+c+'.' for c in s)
def cencode(s):
    assert s.isascii()
    return D.join(catcode(v) for v in s.split(D))+'\n'
def wquote(s):
    return '"'+s.replace('"','""').replace('\n','" + Charact(10) + "')+'"'
def wlang(s):
    assert s.endswith('\n') and '\r' not in s
    if D not in s:return 'Trace('+wquote(s[:-1])+')\n'
    left,right=s[:-1].split(D)
    return 's is string = "'+D+'"\n'+''.join('s = Replace(s, "'+c+'", "'+c+'.")\n' for c in '0123456789abcdefX')+'Trace('+wquote(left)+' + s + '+wquote(right)+')\n'
def rtfm(s):
    return '070 '+' 01D '.join(('1%02X'%ord(t) if t in ['"','\n'] else '"'+t+'"') for t in re.findall(r'[^"\n]+|["\n]',s))
def lechei(s):
    assert '\n' not in s and s
    return 'enq a '+s+'\nout a\nend\n'
def baby(s):
    assert s.endswith('\n')
    return 'PROCEDURE DIVISION.\n'+''.join('DISPLAY "'+line.replace('"','""')+'".\n' for line in s[:-1].split('\n'))
def ger(s):
    assert s.endswith('\n') and not any(v=='insert_newline' for v in s.split('\n'))
    return ''.join('ger\n; '+line+'\nger\n; insert_newline\n' for line in s[:-1].split('\n'))
wrap={'ger40':ger,'babycobol40':baby,'lechei40':lechei,'rtfm40':rtfm,'wlang40':wlang,'catplus40':cencode}
details={
'ger40':('Ger','Ger stack operations, literals and branches','Ger&oldid=98879'),
'babycobol40':('BabyCobol','BabyCobol numeric picture storage, arithmetic and display','slebok.github.io/baby/display.html'),
'lechei40':('LECHEI','Queue variables, move, comparison and branches','LECHEI&oldid=101663'),
'rtfm40':('RTFM','RTFM text, string transformations and ASCII library','RTFM&oldid=171155'),
'wlang40':('Wlanguage','WLanguage string variables, Replace, Charact and Trace','pldb.io/concepts/wlanguage.html'),
'catplus40':('C@++','C@++ character stack and depth instructions','C@%2B%2B&oldid=179750')}
labels={k:[name,desc+' subset / CPython WASI'] for k,(name,desc,ref) in details.items()}
tests={
'ger40':[('gEr\n; blue\nG_er\nGer\nGer','blueblue'),('gEr\n; x\nG_er\nge_r\n; 2\nger\n; skip\nger\n; ok','ok'),(ger('line\n\n'),'line\n\n')],
'babycobol40':[('DATA DIVISION.\n01 N PICTURE IS 9(3).\nPROCEDURE DIVISION.\nMOVE 39 TO N.\nADD 3 TO N.\nDISPLAY N.','042\n'),('PROCEDURE DIVISION.\nDISPLAY " hi  " DELIMITED BY SPACE WITH NO ADVANCING.\nDISPLAY "!" .'.replace(' .','.'),'hi!\n'),(baby('x"y\n'),'x"y\n')],
'lechei40':[('enq x abc\nmove x y\nout x\nout y','bca'),('enq x yes\nif x yes 4\nenq x no\nout x','yes'),(lechei('hello world'),'hello world')],
'rtfm40':[('046 name 030 "hello" 070 062[name] 01D 121','Hello!'),('070 060["aBc"] 01D 10A 070 061["HEY"]','ABC\nhey'),(rtfm('x"\nZ'),'x"\nZ')],
'wlang40':[('a is string = "abba"\na = Replace(a, "b", "X")\nTrace(a)','aXXa\n'),('x is string = "a"\nTrace(x + Charact(98) + x)','aba\n'),(wlang('a"quote\nZ\n'),'a"quote\nZ\n')],
'catplus40':[('ab/..','ab'),('pq%...','pqp'),('XYZ[.','3'),('Hi:...','iiH'),(cencode('A!:.\n'),'A!:.\n')]}
bad=dict(ger40='Ger',babycobol40='PROCEDURE DIVISION.\nDISPLAY X.',lechei40='move x y',rtfm40='070 x',wlang40='Trace(z)',catplus40='.')
def register(reg):
    for k,(name,desc,ref) in details.items():
        if '&oldid=' in ref:ref='esolangs.org/w/index.php?title='+ref
        reg(k,'python',['-B','/tools/spire48640a/main.py',k],tests[k],ref)
