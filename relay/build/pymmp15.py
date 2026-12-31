def pylet(s):
 assert s.endswith('\n')
 return "print('"+s[:-1].replace("'", """' + "'" + '""")+"');\n"
wrap={'pylet':pylet}
labels={'pylet':['Pylet','williamlawrenceroberts-coder/Pylet']}
def register(reg):
 reg('pylet','python',['-B','/tools/pymmp15/run.py'],[('let n = 7; print(n * 6);\n','42\n'),('mut n = 2; n = n + 3; print(n);\n','5\n'),(pylet('a"b\'c\n'),'a"b\'c\n')],'github.com/williamlawrenceroberts-coder/Pylet')
