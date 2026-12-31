def gotoscript(s):
    assert s.endswith('\n') and "'" not in s
    return "".join(f"{i} PRINT '{line}'\n" for i,line in enumerate(s[:-1].split("\n"),1))
wrap={'gotoscript':gotoscript}
labels={'gotoscript':['GotoScript','Quito0567 / GotoScript core under CPython WASI']}
def register(reg):
    reg('gotoscript','python',['-B','/tools/atlas16d/gotoscript.py'],[
        ('1 PRINT 4 + 4, a - 2, a * b, c ^ 2','2304\n'),
        ("1 X := 6\n'loop' X *= 2\n3 GOTO 'loop' IF X < 42\n4 PRINT X\n5 PRINT GOTOS",'48\n2\n'),
        ('1 PRINT GOTOS\n2 GOTO 1 ONCE 1','0\n1\n'),
        ("1 PRINT 'banana' - 'na'","ba\n"),
        (gotoscript('Hello world!\n'),'Hello world!\n')], 'esolangs.org/w/index.php?title=GotoScript&oldid=149969')
import teamrustuzumpl
def umpl_quote(s):
    return teamrustuzumpl.umpl(s).replace("'",r"\x27")
wrap['umpl']=umpl_quote
