def emit(s):
 assert "'" not in s
 return 'κ(x) <- "(x)\n\t> κ(\''+s+"')\n"
wrap={'mocktheta':emit}
labels={'mocktheta':['Mock theta','Recursive string functions, index and branching / CPython WASI']}
negative="κ(x) <- +(x)\n > κ('a')"
def register(reg):
 reg('mocktheta','python',['-B','/tools/spire48655d/main.py'],[
 ("""κ(x) <- "(+(x,x))
 > κ('hi')""",'hihi'),
 ("""κ(x) <- "(?( [ (0,x),'a',-(x,'b'),x))
 > κ('abc')""".replace('[ (','[('),'ac'),
 ("""κ(x) <- ζ(x)
ζ(x) <- "([(1,x))
 > κ('ABC')""",'B'),
 (emit('hello\n'),'hello\n')],'esolangs.org/wiki/Mock_theta')
