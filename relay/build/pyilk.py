from json import dumps
def kraftplus(s):
 assert s.endswith('\n')
 return 'print('+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'kraftplus':kraftplus}
labels={'kraftplus':['Kraft+','ILOVEOGURI/KPlus_Scripts']}
def register(reg):
 reg('kraftplus','python',['-B','/tools/pyilk/run.py'],[('let x: Int = 6\nprint(x*7)\n','42\n'),(kraftplus('a"b\nc\n'),'a"b\nc\n')],'github.com/ILOVEOGURI/KPlus_Scripts')
