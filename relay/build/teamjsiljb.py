from json import dumps
def kiniro(s):
 assert s.endswith('\n')
 return '(log '+dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'kiniro':kiniro}
labels={'kiniro':['Kiniro','@kiniro/lang 2.0.3 / QuickJS']}
def register(reg):
 reg('kiniro','qjs',['--std','--script','/tools/teamjsiljb-kiniro.js'],[('(log (* 6 7))','42\n'),('(log (if 1 2 3))','2\n')],'gitlab.com/kiniro/lang/-/tree/1c6aa14bb80ac89f1379f50bc8fc9ea3d5c2dd46')
