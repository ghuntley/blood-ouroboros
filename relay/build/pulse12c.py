def scriptparen(s):
    assert s.endswith('\n')
    return ''.join("throw '"+line.replace('\\','\\\\').replace("'","\\'")+"'\ncatch\n" for line in s[:-1].split('\n'))
wrap={'scriptparen':scriptparen}
labels={'scriptparen':['(script())','(script()) typed variables and stack / CPython WASI']}
def register(reg):
 reg('scriptparen','python',['-B','/tools/pulse12c/main.py'],[
 ("throw 'Hello World'\ncatch","Hello World\n"),
 ("throw 'one'\nthrow 'two'\ncatch\ncatch","two\none\n"),
 ("let int i {2}\ncase if {i=0}(throw 'zero'|catch)\ncase isn't (throw i|catch)","2\n")
 ],'esolangs.org/w/index.php?oldid=148052')
