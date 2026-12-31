from json import dumps
def inter(s):
 assert s.endswith('\n')
 m=next(c for c in '@~%^|' if c not in s)
 expr=dumps(s[:-1].replace('\\',m),ensure_ascii=False)
 return 'print(join(split('+expr+','+dumps(m)+'),'+dumps('\\')+'))\n'
wrap={'inter':inter}
labels={'inter':['Inter','jwat1461/interInterpreter']}
def register(reg):
 reg('inter','python',['-B','/tools/pyilam/run.py'],[('let n = 6; print(f"{n * 7}")','42\n'),(inter('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/jwat1461/interInterpreter')
