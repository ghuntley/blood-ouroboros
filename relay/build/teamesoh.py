import json
def iwd(s):
 assert s.endswith('\n')
 return 'print '+json.dumps(s[:-1],ensure_ascii=False)+'\ndie\n'
def regards(s):
 assert s.endswith('\n') and '\n' not in s[:-1]
 return 'Hi Alex,\nCircling back on "'+s[:-1]+'".\nBest,\nPat\n'
wrap={'iwd':iwd,'regards':regards}
labels={'iwd':['IWANNADIE','AntikoreDev/IWANNADIE'],'regards':['Regards,','KvashaIhor/regards']}
def register(reg):
 for name,tests,pin in [('iwd',[('print "Hello, World!"\ndie','Hello, World!\n'), ('set #x, 6\nmul #x, 7\nprint [int #x]\ndie','42\n')],'ff47fa5486bd5e2121856a5151d4cae2b8106317'),
 ('regards',[(regards('Hello\n'),'Hello\n'),('Hi Priya,\nJust to level-set, we have 5 open reqs.\nPer my last email, while we still have open reqs:\n> Circling back on open reqs.\n> Quick flag: one req is now closed.\nBest,\nIhor','5\n4\n3\n2\n1\n')],'286c2165ae9a98725e8927bdf22dd273086763ec')]:
  reg(name,'python',['-B','/tools/teamesoh/main.py',name],tests,'github.com/'+labels[name][1]+'/tree/'+pin)
