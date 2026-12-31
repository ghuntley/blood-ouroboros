def rexs08(s):
    assert all(c in '=>0123456789_INSERTABL' for c in s)
    return 'match("'+s+'");'
wrap={'rexs08':rexs08}
labels={'rexs08':['REXS','Regex compiler, pattern body / CPython WASI']}
negative={'rexs08':('repeat(2) { match("x");','unclosed block')}
def register(reg):
    reg('rexs08','python',['-B','/tools/arc49708b/main.py'],[
      ('assert(START);group(){repeat(0,inf,nongreedy){match(ANY);}}match("!");assert(END);','^(.*?)!$'),
      ('group(){match(DIGIT);}backref(1);',r'(\d)\1'),
      ('or(){orpart(){match("a");}orpart(){match("b");}}','(?:a|b)'),
      ('repeat(3){match("x");}','x{3}')
    ],'esolangs.org/w/index.php?title=REXS&oldid=85599')
