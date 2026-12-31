def stacker(s):
 assert s.endswith('\n')
 body=s[:-1].encode('unicode_escape').decode().replace('"',r'\x22').replace("'",r'\x27')
 return "'"+body+"' echo\n"
wrap={'stacker':stacker}
labels={'stacker':['Stacker','remokasu/stacker']}
def register(reg):
 reg('stacker','python',['-B','/tools/goteampyqtw/stackerrun.py'],[('6 7 * echo','42\n'),('8 dup + echo','16\n'),(stacker('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/remokasu/stacker')
