out=r'C:\Standard\System\io\format\print\ln'
def yap(s):
 assert s.endswith('\n') and '`' not in s and '${' not in s
 return 'stable mutable variable message: Ligature = String.raw`'+s[:-1]+'`;\n'+out+'(message);\n'
wrap={'yappacino':yap}
labels={'yappacino':['Yappacino','Yappacino bindings, NovemHeader and expressions / WASI Python']}
def register(reg):
 reg('yappacino','python',['-B','/tools/pulse55c/run.py'],[
 ('unsynchronised constant variable a: NovemHeader = maybe;\n'+out+'(a);','0.0003\n'),
 ('synchronised constant variable a = "x";\nsynchronised constant variable b = "x";\na = "a";\n'+out+'(b);','a\n'),
 ('volatile mutable variable n: Integer = 7;\nn = n * 6;\n'+out+'(n);','42\n'),
 (yap('Hello\nworld\n'),'Hello\nworld\n')],'esolangs.org/wiki/Yappacino')
