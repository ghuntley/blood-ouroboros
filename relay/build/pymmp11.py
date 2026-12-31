import json
def numen(s):
 assert s.endswith('\n')
 return 'run print('+json.dumps(s[:-1],ensure_ascii=False)+');\n'
wrap={'numen':numen}
labels={'numen':['Numen','supernavyl/numen']}
def register(reg):
 reg('numen','python',['-B','/tools/pymmp11/run.py'],[('run print(40 + 2);\n','42\n'),('run print(concat("hel","lo"));\n','hello\n'),(numen('a"b\n'),'a"b\n')],'github.com/supernavyl/numen')
