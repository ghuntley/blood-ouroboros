def tamsin(s):
 assert s.endswith('\n')
 return "main = '"+s[:-1].replace('\\','\\x5c').replace('"','\\x22').replace("'","\\'").replace('\n','\\n')+"'.\n"
wrap={'tamsin':tamsin}
labels={'tamsin':['Tamsin','Chris Pressey / catseye/Tamsin']}
def register(reg):
 t="ab'\\\ncd\n"
 reg('tamsin','python',['-B','/tools/pyqtworlda/tamsinrun.py'],[("main = 'Hello, world!'.\n",'Hello, world!\n'),("main = X <- '4' & Y <- X + '2' & Y.\n",'42\n'),(tamsin(t),t)],'github.com/catseye/Tamsin')
