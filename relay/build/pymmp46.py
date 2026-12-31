def myplzero(s):
 assert '"' not in s
 if not s.endswith("\n"):return 'print("'+s+'");\n'
 return 'println("'+s[:-1]+'");\n'
wrap={'myplzero':myplzero}
labels={'myplzero':['MyPL','ZeroHat1/MyPL']}
def register(reg):
 reg('myplzero','python',['-B','/tools/pymmp46/run.py'],[('let x = 6; println(x * 7);\n','42\n'),('print("ok"); println(3);\n','ok3\n'),(myplzero("a\'b\\n\n"),"a'b\\n\n")],'github.com/ZeroHat1/MyPL')
def velice(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n')
 return "print('"+t+"')\n"
