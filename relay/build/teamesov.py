import json
def aurakira(s):
 assert s.endswith('\n')
 literal=json.dumps(s[:-1],ensure_ascii=False).replace('{',r'\{').replace('}',r'\}')
 return 'cook('+literal+')\n'
wrap={'aurakira':aurakira}
labels={'aurakira':['Aura (iam-kira)','iam-kira/what-did-i-do']}
def register(reg):
 reg('aurakira','python',['-B','/tools/teamesov/main.py'],[('cook(6*7)','42\n'),('stash n = 7\ncook("value {n}")','value 7\n'),(aurakira('A{}"\\\n'),'A{}"\\\n')],'github.com/iam-kira/what-did-i-do/tree/fe7e8c9369de7f16002cf15d520000228e7a42e8')
