import json
def pradpy(s):
 assert s.endswith('\n')
 return 'show('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
def morphlang(s):
 assert s.endswith('\n')
 return "print '"+s[:-1].replace("'", """' + "'" + '""")+"'\n"
wrap={'pradpy':pradpy,'morphlang':morphlang}
labels={'pradpy':['PradPyLang','Pradiptahaldar/pradpylang'],'morphlang':['MorphLang','Plananas/MorphLang']}
def register(reg):
 reg('pradpy','python',['-B','/tools/pymmp13/prad/run.py'],[('show(6 * 7)\n','42\n'),('keep n = 2\nshow(n + 3)\n','5\n'),(pradpy('a"b\n'),'a"b\n')],'github.com/Pradiptahaldar/pradpylang')
 reg('morphlang','python',['-B','/tools/pymmp13/morph/run.py'],[('print 6 * 7\n','42\n'),('x = 2\nprint x + 3\n','5\n'),(morphlang('a"b\'c\n'),'a"b\'c\n')],'github.com/Plananas/MorphLang')
