def program(body):return 'module Relay\nimport IO;\nvoid main() {\n'+body+'\n}\n'
def rascal(s):
 assert s.endswith('\n')
 escape={ord(c):'\\'+c for c in '\\"<>'}
 escape.update({10:'\\n',9:'\\t',13:'\\r'})
 return program('println("'+s[:-1].translate(escape)+'");')
wrap={'rascalmpl':rascal}
labels={'rascalmpl':['RascalMPL','Rascal ranges and interpolation subset / CPython WASI']}
controls=[
 (program('for (x <- [1..5]) {\nprintln("<x>: <x*x>");\n}'),'1: 1\n2: 4\n3: 9\n4: 16\n'),
 (program('for (x <- [7,5..0]) {\nprintln(x);\n}'),'7\n5\n3\n1\n'),
 (program('str label = "answer";\nint value = 3 * (9 + 5);\nprintln("<label>=<value>");'),'answer=42\n'),
 (program('for (x <- [1..3]) {\nfor (y <- [0..2]) {\nprintln(x*10+y);\n}\n}'),'10\n11\n20\n21\n'),
 (rascal('x<y>\\z"\nq\n'),'x<y>\\z"\nq\n')]
def register(reg):reg('rascalmpl','python',['-B','/tools/atlas21c/rascal.py'],controls,'www.rascal-mpl.org/docs/Rascal/')
