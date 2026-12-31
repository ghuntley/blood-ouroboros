import json
def chira(s):
 assert s.endswith('\n') and not set(' \r\n;\t')&set(s[:-1])
 return 'print '+s
def mscript(s):
 assert s.endswith('\n')
 return 'print('+json.dumps(s[:-1],ensure_ascii=False).replace(' ',r'\x20').replace(';',r'\x3b').replace("'",r'\x27').replace('=',r'\x3d').replace('/',r'\x2f')+')\n'
wrap={'chira':chira}
labels={'chira':['ChiraLang','craftablescience/ChiraLang']}
def register(reg):
 reg('chira','python',['-B','/tools/minechira/run.py'],[('int n = 6\nint n *= 7\nprint n\n','42\n'),('str name = Ada\nprint name\n','Ada\n'),(chira('π"\\q\n'),'π"\\q\n')],'github.com/craftablescience/ChiraLang/tree/03f9f8721ae1024c1fc1fa1e1e72af5ee65d0627')
