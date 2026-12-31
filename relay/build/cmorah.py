def cscript(s):
 assert s.endswith('\n')
 t=s[:-1].replace('\\','\\\\').replace('"','\\"').replace('\n','\\n')
 return 'print("'+t+'");\n'
wrap={'cscript':cscript}
labels={'cscript':['cscript (RZ781)','RZ781/cscript']}
def register(reg):
 reg('cscript','cmorahcscript',[],[('print(-10);\n','-10\n'),('let x=5; if(x) print(x);\n','5\n'),('let x=1; while (x) { print(x); x=0; }\n','1\n'),(cscript('a"b\nc\\d\n'),'a"b\nc\\d\n')],'github.com/RZ781/cscript')
