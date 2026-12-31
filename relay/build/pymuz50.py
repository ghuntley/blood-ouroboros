from goteaml import line
def pyke(s):
 t=line(s)
 assert t.isascii() and '\n' not in t and '\\' + '"' not in t
 def literal(x):return '"'+x.replace('"',r'\"')+'"'
 return literal(t[:4])+literal(t[4:])+'+'
def kotlin_print(s):
 from pymuz49 import kotlin
 return kotlin(s+'\n').replace(';println(message)}\n',';print(message)}\n')
wrap={'pyke':pyke}
labels={'pyke':['Pyke','muddyfish/PYKE (core nodes)']}
def register(reg):
 reg('pyke','python',['-B','/tools/pymuz50/start.py'],[('6 7*','42\n'),('"abc"3*','abcabcabc\n'),('2 3+4*','20\n'),(pyke('log("test")\n'),'log("test")\n')],'github.com/muddyfish/PYKE/tree/f1bb0f5d7af5663129bd37ca58a0246e5a3699c7')
