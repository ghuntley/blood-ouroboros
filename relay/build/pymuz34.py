from goteaml import line
def yeepsharp(s):
 t=line(s)
 assert '\r' not in t and '\x08' not in t
 parts=t.replace(chr(92),chr(92)*2).replace('\n',r'\n').split('"')
 return 'print! "'+'"\nprint! """\nprint! "'.join(parts)+'"\nprint ""\n'
wrap={'yeepsharp':yeepsharp}
labels={'yeepsharp':['Yeep-Sharp','jjoregan2005-bEEP/Yeep-Sharp']}
def register(reg):
 reg('yeepsharp','python',['-B','/tools/pymuz34/start.py'],[('var x 6\nmul x 7\nprint x\n','42.0\n'),('print! "abc"\nprint "def"\n','abcdef\n'),(yeepsharp('x"y\\Z\nA\n'),'x"y\\Z\nA\n')],'github.com/jjoregan2005-bEEP/Yeep-Sharp')
