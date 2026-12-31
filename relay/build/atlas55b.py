def mages(s):
 assert s.endswith('\n')
 return 'as("String", @"'+s[:-1].replace('"','""')+'")\n'
wrap={'mages':mages}
labels={'mages':['mages','MAGES scalar expression subset on QuickJS']}
def register(reg):
 reg('mages','qjs',['--std','--script','/tools/atlas55b.js'],[
 ('x=3; x^2 + 4!', '33\n'),
 ('length(@"it""s")*sqrt(81)','36\n'),
 ('as("String", 6*7)','42\n')],'github.com/FlorianRappl/Mages')
