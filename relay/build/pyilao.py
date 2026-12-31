def lambdora(s):
 assert s.endswith('\n') and '"' not in s
 return '(print "'+s[:-1]+'")\n'
wrap={'lambdora':lambdora}
labels={'lambdora':['Lambdora','ferecci/Lambdora']}
def register(reg):
 reg('lambdora','python',['-B','/tools/pyilao/run.py'],[('(print (* 6 7))','42\n'),(lambdora('MiX Ed\nTest\n'),'MiX Ed\nTest\n')],'github.com/ferecci/Lambdora')
