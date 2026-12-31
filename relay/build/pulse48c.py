def kentarg(s):
 assert s.endswith('\n') and not set('[];\n')&set(s[:-1]) and '^(' not in s
 return 'put x ['+s[:-1]+'];print ^(x);\n'
wrap={'kentarg':kentarg}
labels={'kentarg':['Kentarg','Kentarg variables and commands / QuickJS']}
def register(reg):
 reg('kentarg','qjs',['--std','--script','/tools/pulse48c.js'],[
 ('put x [one two];put y ^(x);put x three;print ^(y);','one two\n'),
 ('put x red;put x blue;print ^(x);break x;','blue\n'),
 ('put a hi;put b ^(a);print ^(b);print ^(a);','hi\nhi\n')],'esolangs.org/wiki/Kentarg')
negative='put x seven;break x;print ^(x);'
