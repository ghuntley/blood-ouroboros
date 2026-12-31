def microscriptii(s):
 assert s.isascii()
 return '"'+s.replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')+'"ph'
wrap={'microscriptii':microscriptii}
labels={'microscriptii':['Microscript II','Scheme continuation and code interpreter']}
def register(reg):
 reg('microscriptii','qjs',['--std','--script','/tools/schemefortyone/microscriptii.js'],[
 ('6s7*ph','42'),
 ('5sC>9sLoph','5'),
 ('{"ab"p}~h','ab'),
 ('"b"s"a"+ph','ab'),
 ('"q"qh','"q"'),
 (microscriptii('hi"there\\\n'),'hi"there\\\n')],
 'github.com/SuperJedi224/Microscript-II')
