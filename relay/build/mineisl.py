def isllim(s):
 assert s.endswith('\n') and '#' not in s
 return ''.join('dp!("'+x+'")\n' for x in s[:-1].split('\n'))
wrap={'isllim':isllim}
labels={'isllim':['Intelligence Script Language','lim1n4lious/isl-lang']}
def register(reg):
 reg('isllim','python',['-B','/tools/mineisl/run.py'],[('func f: Bonjour\ncall(f)\ncall(f)\n','Bonjour\nBonjour\n'),('func a: pi\nfunc a: π\ncall(a)\n','π\n'),(isllim('a"b\\q\nπ\n'),'a"b\\q\nπ\n')],'github.com/lim1n4lious/isl-lang/tree/1449acd7ca7acc9d1608091db14155c573ac16b6')
