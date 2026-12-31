import json
def bifrost(s):
 assert s.endswith('\n')
 return 'pipeline main:\n  max('+json.dumps(s[:-1],ensure_ascii=False)+')\n  -> print()\n'
wrap={'bifrost':bifrost}
labels={'bifrost':['Bifrost','rolphs/bifrost']}
def register(reg):
 reg('bifrost','python',['-B','/tools/pymmp9/run.py'],[('pipeline main:\n  len()\n  -> max(6*7)\n  -> print()\n','42\n'),('pipeline main:\n  max("hello")\n  -> len()\n  -> print()\n','5\n'),(bifrost('a"b\n'),'a"b\n')],'github.com/rolphs/bifrost')
