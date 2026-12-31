def langur(s):
 assert s.endswith('\n')
 esc={c:'\\x%02x'%c for c in [*range(32),127,*map(ord,'[];^{}"\\')]}
 return 'writeln "'+s[:-1].translate(esc)+'"\n'
wrap={'langur':langur}
labels={'langur':['Langur','Langur immutable bindings, strings and integer arithmetic / QuickJS']}
def register(reg):
 reg('langur','qjs',['--std','--script','/tools/pulse48d.js'],[
 ('val a = 6\nwriteln a * 7','42\n'),
 ('val b = "ab"\nwriteln (b * 3) & "!"','ababab!\n'),
 ('writeln 2x1010 + 3','13\n')],'langurlang.org/features/strings/')
negative='val a = 1\nval a = 2\nwriteln a'
