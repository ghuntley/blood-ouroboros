def kiml(s):
 assert s.isascii()
 return 'io.out "'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\r','\\r').replace('\t','\\t')+'"\n'
wrap={'kiml':kiml}
labels={'kiml':['KimL','Scheme pseudo-object interpreter']}
def register(reg):
 reg('kiml','qjs',['--std','--script','/tools/schemefortytwo/kiml.js'],[
 ('var.decl int n = 3\nloop:\nio.out n\nvar.set n = n - 1\nctrl.goto loop if n > 0','321'),
 ('stack.push 5\nctrl.call fact\nio.out _tape(0)\nctrl.end\nfact:\nctrl.goto base if _peek() <= 1\nstack.push _peek() - 1\nctrl.call fact\ntape.write _pop() * _tape(0) at 0\nctrl.return\nbase:\nstack.pop\ntape.write 1 at 0\nctrl.return','120'),
 ('io.out chr(65) & 1 + 2 * 3','A7'),
 (kiml('hi"there\\\n'),'hi"there\\\n')],
 'esolangs.org/w/index.php?title=KimL&oldid=40962')
