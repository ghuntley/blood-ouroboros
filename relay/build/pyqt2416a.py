import json
def sprigcole(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+';\n'
def tailblue(s):
 assert s.endswith('\n') and len(s.splitlines())==1
 return 'print "'+s[:-1]+'"\n'
wrap={'sprigcole':sprigcole,'tailblue':tailblue}
labels={'sprigcole':['Sprig (Cole Parsons)','ColeParsons1/sprig-lang'],'tailblue':['TailScript','DaRealTrueBlue/TailScript']}
def register(reg):
 for n,a,b in [('sprigcole','print 6 * 7;','fn add(x) { return x + 9; } print add(8);'),('tailblue','print 6 times 7','set n to 8\nprint n plus 9')]:
  t='a"b\\c\n'
  reg(n,'python',['-B','/tools/pyqt2416a/'+n+'.py'],[(a+'\n','42\n'),(b+'\n','17\n'),(wrap[n](t),t)],'github.com/'+labels[n][1])
