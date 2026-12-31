def wrap_nabd(s):
 assert s.isascii()
 return "$std$main=args>print('"+s.translate({92:'\\\\',39:"\\'",10:'\\n',13:'\\r',9:'\\t'})+"').\n"
wrap={'nabd':wrap_nabd}
labels={'nabd':['Nabd','Nabd functional core with std / CPython WASI']}
def register(reg):
 reg('nabd','python',['-B','/tools/comet31a/nabd.py'],[
 ("$std$ inc2=x>inc(inc(x)).main=a>print(inc2(0x28#)).","42"),
 ("$std$main=a>print(len(['z','y','x'])).","3"),
 ("$std$f=x>!gt({x,0d0#})?f(dec(x)):print('done').main=a>f(0d7#).","done"),
 ("$std$main=a>print(fst(snd({0d4#,{'OK',0d5#}}))).","OK"),
 (wrap_nabd("one'2\t\\\n"),"one'2\t\\\n")],
 'esolangs.org/wiki/Nabd')
