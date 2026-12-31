import json,re
def orano(s):
 assert s.endswith('\n')
 parts=re.split(r'(?<=\\)(?=[tnabrv])',s[:-1])
 return 'print('+'+'.join(json.dumps(p,ensure_ascii=False) for p in parts)+');\n'
wrap={'orano':orano}
labels={'orano':['O (Simhony)','oransimhony/o']}
def register(reg):
 reg('orano','python',['-B','/tools/mineolang/run.py'],[('print(6*7);\n','42\n'),('print(pow(3,2));\n','9\n'),(orano('π " \\r \\n\n'),'π " \\r \\n\n')],'github.com/oransimhony/o/tree/22a3ed66c13fcfca4a64cb3193b2cfe3d0b4eedf')
