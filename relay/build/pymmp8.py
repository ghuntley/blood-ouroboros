import json
def ceasy(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False).replace('  ',r'\x20\x20')+');\n'
wrap={'ceasy':ceasy}
labels={'ceasy':['Ceasy','sillyjoshua/ceasy']}
def register(reg):
 reg('ceasy','python',['-B','/tools/pymmp8/run.py'],[('let n = 7;\nif (n > 2) {\nprint(n * 6);\n} else {\nprint(0);\n}\n','42\n'),('print(3 + 4);\n','7\n'),(ceasy('a"b\n'),'a"b\n')],'github.com/sillyjoshua/ceasy')
