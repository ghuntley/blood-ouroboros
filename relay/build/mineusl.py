def usljt(s):
 assert s.endswith('\n')
 return 'print("'+s[:-1].encode('unicode_escape').decode('ascii').replace('"',r'\x22')+'");\n'
wrap={'usljt':usljt}
labels={'usljt':['Universal Scripting Language','Jordan-Townsend/usl']}
def register(reg):
 reg('usljt','python',['-B','/tools/mineusl/run.py'],[('x = 6; print(x * 7);\n','42.0\n'),('print(len("abc"));\n','3\n'),(usljt('a"b\\q\nπ\n'),'a"b\\q\nπ\n')],'github.com/Jordan-Townsend/usl/tree/264b93569f77882cc4eb12b92bcf6c276805dcd9')
