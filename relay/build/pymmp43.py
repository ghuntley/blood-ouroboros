import json
def noxdev(s):
 assert s.endswith('\n')
 return 'display('+json.dumps(s[:-1],ensure_ascii=False)+')\n'
wrap={'noxdev':noxdev}
labels={'noxdev':['Nox','DevNexe/Nox']}
def register(reg):
 reg('noxdev','python',['-B','/tools/pymmp43/run.py'],[('x = 6\ndisplay(x * 7)\n','42\n'),('repeat times 2:\n    display("go")\n','go\ngo\n'),(noxdev('a"b\\n\n'),'a"b\\n\n')],'github.com/DevNexe/Nox')
