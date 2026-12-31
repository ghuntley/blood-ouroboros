def pisw(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'Fun:\nStr:\n   '+s
wrap={'pisw':pisw}
labels={'pisw':['PISW','PISW numeric term rewriting subset / QuickJS']}
def register(reg):
 reg('pisw','qjs',['--std','--script','/tools/pulse48a.js'],[
 ('Fun:\n   x + y = x- + y+\n   0 + x = x\nStr:\n   6 + 36\n','42\n'),
 ('Fun:\n   x next = x+\nStr:\n   8 next\n','9\n'),
 ('Fun:\n   a = b\n   b = hello\nStr:\n   a\n','hello\n')],'esolangs.org/w/index.php?title=PISW&oldid=58710')
negative='Fun:\n   x + y\nStr:\n   1 + 2\n'
