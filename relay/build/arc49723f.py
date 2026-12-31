import json
def encode(s):
 assert s.endswith('\n')
 return 'm({ps'+json.dumps(s[:-1])+'\n'
controls=[('m({p"Hello, world!','Hello, world!\n'),('ma(){pc(8*8+1);}','A'),('m{ps"one";pc(90);p"two"','one\nZtwo\n'),('main(){putchar((20+2)*3);}','B'),(encode('a"b\n'),'a"b\n')]
bad='m({wrong("bad")'
# registered
wrap={'autocorrect':encode}
labels={'autocorrect':['AutoCorrect','AutoCorrect C-like entry point, function name correction and syntax completion subset / CPython WASI']}
def register(reg):reg('autocorrect',"python",["-B","/tools/arc49723f.py"],controls,'esolangs.org/w/index.php?title=AutoCorrect&oldid=123518')
