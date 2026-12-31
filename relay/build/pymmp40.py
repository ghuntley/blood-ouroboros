import json
def proseeres(s):
 assert s.endswith('\n') and '\r' not in s
 return 'Display '+json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{')+'.\n'
wrap={'proseeres':proseeres}
labels={'proseeres':['Prose (eres45)','eres45/Prose']}
def register(reg):
 reg('proseeres','python',['-B','/tools/pymmp40/run.py'],[('Let x be 6.\nDisplay x * 7.\n','42\n'),('Let t be "go".\nDisplay uppercase of t.\n','GO\n'),(proseeres('a{"b\n'),'a{"b\n')],'github.com/eres45/Prose')
