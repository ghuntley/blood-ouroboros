def mythjeremy(s):
 assert s.endswith('\n') and len(s.splitlines())==1
 return 'print "'+s[:-1]+'"\n'
wrap={'mythjeremy':mythjeremy}
labels={'mythjeremy':['MYTH Lang (Stevens)','jeremystevens/myth-lang']}
def register(reg):
 reg('mythjeremy','python',['-B','/tools/pymmp30/run.py'],[('x = 35\nprint x + 7\n','42\n'),('print upper "go"\n','GO\n'),(mythjeremy("a'b\\n\n"),"a'b\\n\n")],'github.com/jeremystevens/myth-lang')
