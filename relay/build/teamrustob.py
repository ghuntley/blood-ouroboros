def proc(s):
 assert s.endswith('\n') and s.isascii() and '"' not in s and '\n' not in s[:-1]
 return 'print! "'+s[:-1]+'"\n'
wrap={'proc_sty':proc}
labels={'proc_sty':['Proc','sty00a4/proc']}
def register(reg):
 reg('proc_sty','teamrustob',[],[('print! 6 * 7','42\n'),('print! "Hi"','Hi\n'),('print! "A" + "B"','AB\n'),('print! 9 - 3','6\n')],'github.com/sty00a4/proc')
def momscript(s):
 import json
 assert s.endswith('\n')
 t=json.dumps(s[:-1])[1:-1].replace('\\"',r'\x22').replace("'",r'\x27')
 return "print '"+t+"'\n"
