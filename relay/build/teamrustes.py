import re

def stacc(s):
 assert s.endswith('\n')
 def atom(x):
  if len(x)>8 and x.startswith(chr(92)):return "ascii92 * "+str(len(x))
  if x=='"':return 'ascii34'
  if x.endswith('\\') and len(x)%2:return '"'+x[:-1]+'" + ascii92'
  return '"'+x+'"'
 return 'print '+' + '.join(atom(x) for x in re.split(r'("|\\+)',s[:-1]) if x)+'\n'
wrap={'stacc':stacc}
labels={'stacc':['Stacc','jawadcode/stacc']}
def register(reg):
 reg('stacc',"teamrustes",[],[('print 6*7\n', '42\n'), ('print "Hi"\n', 'Hi\n'), ('print "a" + ascii10 + "b"\n', 'a\nb\n')],'github.com/jawadcode/stacc')
