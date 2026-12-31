def physica(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"',r'\x22').replace("'",r'\x27').replace('\n',r'\n')
 return "Print['"+t+"']\n"
wrap={'physica':physica}
labels={'physica':['Physica','Mr-Xcoder/Physica']}
def register(reg):
 reg('physica','python',['-B','/tools/pymmp58/run.py'],[('Print[6*7]\n','42\n'),('f => n:n^2 |> Print[f[5]]\n','25\n'),(physica('a"b\\n\n'),'a"b\\n\n')],'github.com/Mr-Xcoder/Physica')
