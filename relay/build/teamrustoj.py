import re
def gojju(s):
 assert s.endswith('\n') and not re.search(r'[#\$]\{\w+\}',s)
 return 'puts("'+s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n').replace('\t','\\t').replace('\r','\\r')+'")\n'
wrap={'gojju':gojju}
labels={'gojju':['Gojju','hemanth/gojju 0.1.4 / Python']}
def register(reg):
 reg('gojju','python',['-B','/tools/teamrustoj/run.py'],[('print(6*7)','42\n'),('puts(41+1)','42\n'),('let k = 5\nputs("v=#{k}")','v=5\n'),('puts("hi" + "!")','hi!\n')],'github.com/hemanth/gojju/tree/e0a01affff8fddc62a5763c3e7c04071d82d912e')
