def harm(s):
 assert s.endswith('\n') and '"' not in s and '\n' not in s[:-1]
 return 'say "'+s[:-1]+'"\n'
wrap={'harm':harm}
labels={'harm':['Harm','FaridullahQ/harm-lang']}
def register(reg):
 reg('harm','python',['-B','/tools/pymineeh2/harm.py'],[('let x be 6\nsay x plus 36','42.0\n'),('repeat 2 times\nsay "hi"\nend','hi\nhi\n')],'github.com/FaridullahQ/harm-lang')
def glintq(s):
 import json
 assert s.endswith('\n') and '~eq~' not in s
 t=json.dumps(s[:-1].replace('"','~eq~'),ensure_ascii=False)[1:-1].replace("'","\\'")
 return "print(join(split('"+t+"','~eq~'),str([''])[1]))\n"
