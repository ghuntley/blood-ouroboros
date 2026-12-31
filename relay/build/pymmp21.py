import json
def purrhaps(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'purrhaps':purrhaps}
labels={'purrhaps':['Purrhaps','wolframs/purrhaps']}
def register(reg):
 reg('purrhaps','python',['-B','/tools/pymmp21/run.py'],[('val n = 6\nprint(n * 7)\n','42\n'),('if (3 > 2) print("yes")\n','yes\n'),(purrhaps('a"b\n'),'a"b\n')],'github.com/wolframs/purrhaps')
