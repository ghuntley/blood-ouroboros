from goteaml import line
def veda(s):
 t=line(s)
 assert '"""' not in t and not t.endswith('"')
 return 'show """'+t.replace(chr(92),chr(92)*2).replace('{','{{').replace('}','}}')+'"""\n'
def vyra(s):
 t=line(s)
 assert '\n' not in t and ' followed by ' not in t
 return "Display '"+t+"'.\n"
wrap={'veda':veda,'vyra':vyra}
labels={'veda':['Veda','ahansardar/Veda'],'vyra':['Vyra','poojapathak0/vyra']}
def register(reg):
 reg('veda','python',['-B','/tools/pymuz32/ve.py'],[('make n = 6\nshow n * 7\n','42\n'),('show "ab" + "cd"\n','abcd\n'),(veda('x"y\\z\n'),'x"y\\z\n')],'github.com/ahansardar/Veda')
 reg('vyra','python',['-B','/tools/pymuz32/vy.py'],[('Set x to 6.\nSet y to 7.\nAdd x and y and store the result in sum.\nDisplay the value of sum.\n','13\n'),('Display "hi" followed by "!".\n','hi!\n'),(vyra('x"y\\z\n'),'x"y\\z\n')],'github.com/poojapathak0/vyra')
